"""Generates a Power BI Project (PBIP) in ./powerbi:
   LendingFunnel.pbip
   LendingFunnel.SemanticModel/  (model.bim: tables, Power Query, relationships, DAX measures)
   LendingFunnel.Report/         (report.json: 5 pages of visuals)
Open LendingFunnel.pbip in Power BI Desktop (Windows), set the DataFolder parameter, Refresh,
then File > Save As > .pbix."""
import json
import shutil
import uuid
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
RAW = HERE.parent / "03_data" / "raw"
OUT = HERE / "powerbi"
NAME = "LendingFunnel"
DEFAULT_FOLDER = r"C:\digital-lending-ba-project\03_data\raw" + "\\"

# ------------------------------------------------------------------ semantic model
INT_COLS = {"age", "monthly_income", "requested_amount", "last_stage_seq", "stage_seq", "event_id",
            "kyc_attempt_id", "attempt_no", "attempts"}
# nullable numerics are written as "265000.0" in the CSVs, so load them as decimals
DOUBLE_COLS = {"duration_mins", "tat_hours", "credit_score", "approved_amount", "disbursed_amount", "offer_amount"}

# extra M steps per table: list of (step expression using {prev}) -> new columns
EXTRA = {
    "applications": [
        ('Table.AddColumn({prev}, "created_date", each DateTime.Date([created_ts]), type date)', ("created_date", "dateTime")),
    ],
    "kyc_attempts": [
        ('Table.AddColumn({prev}, "time_slot", each if Time.Hour([attempt_ts]) >= 9 and Time.Hour([attempt_ts]) < 19 '
         'and Date.DayOfWeek([attempt_ts], Day.Monday) < 6 then "Business hours" else "Off-hours / Sunday", type text)',
         ("time_slot", "string")),
    ],
    "credit_decisions": [
        ('Table.AddColumn({prev}, "tat_bucket", each if [tat_hours] = null then null else if [tat_hours] < 24 then "< 24h" '
         'else if [tat_hours] < 48 then "24-48h" else if [tat_hours] < 72 then "48-72h" else "72h+", type text)',
         ("tat_bucket", "string")),
        ('Table.AddColumn({prev}, "tat_bucket_sort", each if [tat_hours] = null then null else if [tat_hours] < 24 then 1 '
         'else if [tat_hours] < 48 then 2 else if [tat_hours] < 72 then 3 else 4, Int64.Type)', ("tat_bucket_sort", "int64")),
        ('Table.AddColumn({prev}, "offer_band", each if [offer_amount] = null then null '
         'else if [offer_amount] / [requested_amount] >= 0.9 then ">= 90% of ask" '
         'else if [offer_amount] / [requested_amount] >= 0.7 then "70-89% of ask" else "< 70% of ask", type text)',
         ("offer_band", "string")),
        ('Table.AddColumn({prev}, "offer_band_sort", each if [offer_amount] = null then null '
         'else if [offer_amount] / [requested_amount] >= 0.9 then 1 '
         'else if [offer_amount] / [requested_amount] >= 0.7 then 2 else 3, Int64.Type)', ("offer_band_sort", "int64")),
    ],
}
SORT_BY = {("credit_decisions", "tat_bucket"): "tat_bucket_sort", ("credit_decisions", "offer_band"): "offer_band_sort"}


def col_type(name, dtype):
    if name.endswith("_ts"):
        return "dateTime", "type datetime"
    if name in INT_COLS:
        return "int64", "Int64.Type"
    if name in DOUBLE_COLS:
        return "double", "type number"
    return "string", "type text"


def csv_table(tname):
    df = pd.read_csv(RAW / f"{tname}.csv", nrows=50)
    cols, types = [], []
    for c in df.columns:
        dt, mt = col_type(c, df[c].dtype)
        col = {"name": c, "dataType": dt, "sourceColumn": c, "summarizeBy": "none"}
        if dt == "dateTime":
            col["formatString"] = "yyyy-mm-dd hh:nn"
        if c in DOUBLE_COLS and c != "duration_mins" and c != "tat_hours":
            col["formatString"] = "#,0"
        if dt in ("int64", "double") and c not in ("stage_seq", "last_stage_seq", "attempt_no", "event_id", "kyc_attempt_id"):
            col["summarizeBy"] = "sum" if "amount" in c else "none"
        cols.append(col)
        types.append(f'{{"{c}", {mt}}}')
    steps = [
        f'    Source = Csv.Document(File.Contents(DataFolder & "{tname}.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
        "    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),",
        f'    Typed = Table.TransformColumnTypes(Promoted, {{{", ".join(types)}}}, "en-US")',
    ]
    prev = "Typed"
    for i, (expr, (cname, cdt)) in enumerate(EXTRA.get(tname, []), 1):
        steps[-1] += ","
        steps.append(f"    Step{i} = {expr.format(prev=prev)}")
        prev = f"Step{i}"
        col = {"name": cname, "dataType": cdt, "sourceColumn": cname, "summarizeBy": "none"}
        if cname == "created_date":
            col["formatString"] = "yyyy-mm-dd"
        cols.append(col)
    for c in cols:
        if (tname, c["name"]) in SORT_BY:
            c["sortByColumn"] = SORT_BY[(tname, c["name"])]
    m = ["let", *steps, "in", f"    {prev}"]
    return {"name": tname, "columns": cols,
            "partitions": [{"name": tname, "mode": "import", "source": {"type": "m", "expression": m}}]}


tables = [csv_table(t) for t in ["applications", "customers", "application_stage_events", "kyc_attempts",
                                  "income_verification", "credit_decisions", "emandate_setup"]]

STAGES = ["Application Started", "Mobile OTP Verified", "Profile Completed", "KYC Verified", "Income Verified",
          "Credit Approved", "Offer Accepted", "Agreement & e-Mandate Signed", "Loan Disbursed"]
tables.append({
    "name": "dim_stage",
    "columns": [{"name": "stage_seq", "dataType": "int64", "sourceColumn": "stage_seq", "summarizeBy": "none"},
                {"name": "stage_name", "dataType": "string", "sourceColumn": "stage_name", "summarizeBy": "none",
                 "sortByColumn": "stage_seq"}],
    "partitions": [{"name": "dim_stage", "mode": "import", "source": {"type": "m", "expression": [
        "let",
        "    Source = #table(type table [stage_seq = Int64.Type, stage_name = text], {"
        + ", ".join(f'{{{i}, "{s}"}}' for i, s in enumerate(STAGES, 1)) + "})",
        "in", "    Source"]}}],
})
tables.append({
    "name": "dim_date",
    "dataCategory": "Time",
    "columns": [{"name": "Date", "dataType": "dateTime", "sourceColumn": "Date", "isKey": True, "formatString": "yyyy-mm-dd",
                 "summarizeBy": "none"},
                {"name": "Month", "dataType": "string", "sourceColumn": "Month", "sortByColumn": "MonthSort", "summarizeBy": "none"},
                {"name": "MonthSort", "dataType": "int64", "sourceColumn": "MonthSort", "isHidden": True, "summarizeBy": "none"}],
    "partitions": [{"name": "dim_date", "mode": "import", "source": {"type": "m", "expression": [
        "let",
        "    Dates = List.Dates(#date(2026, 1, 1), 212, #duration(1, 0, 0, 0)),",
        '    AsTable = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),',
        '    Typed = Table.TransformColumnTypes(AsTable, {{"Date", type date}}),',
        '    WithMonth = Table.AddColumn(Typed, "Month", each Date.ToText([Date], [Format = "MMM yyyy", Culture = "en-US"]), type text),',
        '    WithSort = Table.AddColumn(WithMonth, "MonthSort", each Date.Year([Date]) * 100 + Date.Month([Date]), Int64.Type)',
        "in", "    WithSort"]}}],
})

PCT, HRS, NUM, CR = "0.0%;-0.0%;0.0%", "0.0", "#,0", "#,0.0"
MEASURES = [
    # name, expression, format, folder
    ("Apps Started", "COUNTROWS(applications)", NUM, "Volume"),
    ("Apps Completed", "CALCULATE([Apps Started], applications[last_stage_seq] >= 5)", NUM, "Volume"),
    ("Apps Disbursed", 'CALCULATE([Apps Started], applications[final_status] = "Disbursed")', NUM, "Volume"),
    ("Apps Abandoned", 'CALCULATE([Apps Started], applications[final_status] = "Abandoned")', NUM, "Volume"),
    ("Apps Lost", 'CALCULATE([Apps Started], applications[final_status] <> "Disbursed")', NUM, "Volume"),
    ("Application Completion Rate", "DIVIDE([Apps Completed], [Apps Started])", PCT, "KPIs"),
    ("Abandonment Rate", "DIVIDE([Apps Abandoned], [Apps Started])", PCT, "KPIs"),
    ("Start to Disbursal Conversion", "DIVIDE([Apps Disbursed], [Apps Started])", PCT, "KPIs"),
    ("KYC Attempted Apps", "DISTINCTCOUNT(kyc_attempts[application_id])", NUM, "KYC"),
    ("KYC Verified Apps", 'CALCULATE(DISTINCTCOUNT(kyc_attempts[application_id]), kyc_attempts[result] = "Success")', NUM, "KYC"),
    ("KYC Success Rate", "DIVIDE([KYC Verified Apps], [KYC Attempted Apps])", PCT, "KPIs"),
    ("KYC First Attempt Pass Rate",
     'DIVIDE(CALCULATE(COUNTROWS(kyc_attempts), kyc_attempts[attempt_no] = 1, kyc_attempts[result] = "Success"), '
     "CALCULATE(COUNTROWS(kyc_attempts), kyc_attempts[attempt_no] = 1))", PCT, "KYC"),
    ("KYC Attempt Pass Rate", 'DIVIDE(CALCULATE(COUNTROWS(kyc_attempts), kyc_attempts[result] = "Success"), COUNTROWS(kyc_attempts))', PCT, "KYC"),
    ("Video KYC Pass Rate", 'CALCULATE([KYC Attempt Pass Rate], kyc_attempts[kyc_method] = "Video KYC")', PCT, "KYC"),
    ("KYC Failed Attempts", 'CALCULATE(COUNTROWS(kyc_attempts), kyc_attempts[result] = "Failed")', NUM, "KYC"),
    ("Income Verification Success Rate",
     'DIVIDE(CALCULATE(COUNTROWS(income_verification), income_verification[result] = "Success"), COUNTROWS(income_verification))', PCT, "Income"),
    ("Approved", 'CALCULATE(COUNTROWS(credit_decisions), credit_decisions[decision] = "Approved")', NUM, "Credit"),
    ("Rejected", 'CALCULATE(COUNTROWS(credit_decisions), credit_decisions[decision] = "Rejected")', NUM, "Credit"),
    ("Withdrawn", 'CALCULATE(COUNTROWS(credit_decisions), credit_decisions[decision] = "Withdrawn")', NUM, "Credit"),
    ("Loan Approval Rate", "DIVIDE([Approved], [Approved] + [Rejected])", PCT, "KPIs"),
    ("Application Rejection Rate", "DIVIDE([Rejected], [Apps Completed])", PCT, "KPIs"),
    ("Disbursal Rate of Approved", "DIVIDE([Apps Disbursed], [Approved])", PCT, "KPIs"),
    ("Underwriting Walk-away Rate", "DIVIDE([Withdrawn], COUNTROWS(credit_decisions))", PCT, "Credit"),
    ("Avg Underwriting TAT Hours", "AVERAGE(credit_decisions[tat_hours])", HRS, "Credit"),
    ("Offer Acceptance Rate",
     'DIVIDE(COUNTROWS(FILTER(credit_decisions, credit_decisions[decision] = "Approved" && RELATED(applications[last_stage_seq]) >= 7)), [Approved])',
     PCT, "Credit"),
    ("Avg Processing Hours",
     'AVERAGEX(FILTER(applications, applications[final_status] = "Disbursed"), '
     "DATEDIFF(applications[created_ts], applications[disbursed_ts], MINUTE) / 60)", HRS, "KPIs"),
    ("Median Processing Hours",
     'MEDIANX(FILTER(applications, applications[final_status] = "Disbursed"), '
     "DATEDIFF(applications[created_ts], applications[disbursed_ts], MINUTE) / 60)", HRS, "KPIs"),
    ("Disbursed Value Cr", "DIVIDE(SUM(applications[disbursed_amount]), 10000000)", CR, "Volume"),
    ("Apps Reached Stage",
     "VAR s = SELECTEDVALUE(dim_stage[stage_seq])\nRETURN IF(ISBLANK(s), [Apps Started], CALCULATE([Apps Started], applications[last_stage_seq] >= s))",
     NUM, "Funnel"),
    ("Step Conversion",
     "VAR s = SELECTEDVALUE(dim_stage[stage_seq])\nVAR prev = CALCULATE([Apps Started], applications[last_stage_seq] >= s - 1)\n"
     "RETURN IF(s <= 1, BLANK(), DIVIDE([Apps Reached Stage], prev))", PCT, "Funnel"),
    ("Target Completion", "0.68", PCT, "Targets"),
    ("Target Abandonment", "0.48", PCT, "Targets"),
    ("Target Conversion", "0.31", PCT, "Targets"),
    ("KYC Alert", 'IF([KYC First Attempt Pass Rate] < 0.8, "Below threshold", "OK")', None, "Targets"),
]
measure_table = {
    "name": "_Measures",
    "columns": [{"name": "Placeholder", "dataType": "string", "sourceColumn": "Placeholder", "isHidden": True, "summarizeBy": "none"}],
    "partitions": [{"name": "_Measures", "mode": "import", "source": {"type": "m", "expression": [
        "let", '    Source = #table(type table [Placeholder = text], {})', "in", "    Source"]}}],
    "measures": [dict({"name": n, "expression": e, "displayFolder": f}, **({"formatString": fmt} if fmt else {}))
                 for n, e, fmt, f in MEASURES],
}
tables.insert(0, measure_table)

REL = [("applications", "customer_id", "customers", "customer_id"),
       ("applications", "created_date", "dim_date", "Date"),
       ("application_stage_events", "application_id", "applications", "application_id"),
       ("kyc_attempts", "application_id", "applications", "application_id"),
       ("income_verification", "application_id", "applications", "application_id"),
       ("credit_decisions", "application_id", "applications", "application_id"),
       ("emandate_setup", "application_id", "applications", "application_id")]
relationships = [{"name": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{a}.{b}->{c}.{d}")), "fromTable": a, "fromColumn": b,
                  "toTable": c, "toColumn": d} for a, b, c, d in REL]

model = {
    "compatibilityLevel": 1567,
    "model": {
        "culture": "en-US",
        "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
        "defaultPowerBIDataSourceVersion": "powerBI_V3",
        "sourceQueryCulture": "en-US",
        "tables": tables,
        "relationships": relationships,
        "expressions": [{
            "name": "DataFolder", "kind": "m",
            "expression": f'"{DEFAULT_FOLDER}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]',
        }],
        "annotations": [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"},
                        {"name": "PBI_QueryOrder", "value": json.dumps(["DataFolder"] + [t["name"] for t in tables])}],
    },
}

# ------------------------------------------------------------------ report (PBIR-Legacy report.json)
ALIAS = {}


def ref(entity, prop, kind):
    """Returns (From entry alias, Select item, queryRef)."""
    alias = ALIAS.setdefault(entity, "t" + str(len(ALIAS)))
    expr = {"Expression": {"SourceRef": {"Source": alias}}, "Property": prop}
    qref = f"{entity}.{prop}"
    return alias, {kind: expr, "Name": qref, "NativeReferenceName": prop}, qref


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def visual(vtype, x, y, w, h, roles, title=None, sort_desc=None, labels=False, extra_objects=None):
    """roles: {roleName: [(entity, prop, 'Column'|'Measure'), ...]}"""
    ALIAS.clear()
    froms, selects, projections = {}, [], {}
    for role, fields in roles.items():
        projections[role] = []
        for entity, prop, kind in fields:
            alias, sel, qref = ref(entity, prop, kind)
            froms[alias] = {"Name": alias, "Entity": entity, "Type": 0}
            if all(s["Name"] != qref for s in selects):
                selects.append(sel)
            p = {"queryRef": qref}
            if role in ("Category", "Rows") and kind == "Column":
                p["active"] = True
            projections[role].append(p)
    sv = {"visualType": vtype, "projections": projections, "drillFilterOtherVisuals": True}
    if selects:
        sv["prototypeQuery"] = {"Version": 2, "From": list(froms.values()), "Select": selects}
        if sort_desc:
            e, p, k = sort_desc
            a = ALIAS[e]
            sv["prototypeQuery"]["OrderBy"] = [{"Direction": 2, "Expression": {k: {"Expression": {"SourceRef": {"Source": a}}, "Property": p}}}]
    vc = {}
    if title:
        vc["title"] = [{"properties": {"show": lit("true"), "text": lit(f"'{title}'")}}]
    if vc:
        sv["vcObjects"] = vc
    objs = dict(extra_objects or {})
    if labels:
        objs["labels"] = [{"properties": {"show": lit("true")}}]
    if objs:
        sv["objects"] = objs
    name = uuid.uuid4().hex[:20]
    cfg = {"name": name, "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": 0, "width": w, "height": h}}],
           "singleVisual": sv}
    return {"x": x, "y": y, "z": 0, "width": w, "height": h, "config": json.dumps(cfg), "filters": "[]"}


def textbox(text, x, y, w, h, size="20pt", bold=True):
    name = uuid.uuid4().hex[:20]
    style = {"fontSize": size}
    if bold:
        style["fontWeight"] = "bold"
    cfg = {"name": name, "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": 0, "width": w, "height": h}}],
           "singleVisual": {"visualType": "textbox", "drillFilterOtherVisuals": True,
                            "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": text, "textStyle": style}]}]}}]}}}
    return {"x": x, "y": y, "z": 0, "width": w, "height": h, "config": json.dumps(cfg), "filters": "[]"}


M = lambda n: ("_Measures", n, "Measure")
C = lambda t, c: (t, c, "Column")
DROPDOWN = {"data": [{"properties": {"mode": lit("'Dropdown'")}}]}


def slicer(field, x, y, w=200, h=56):
    return visual("slicer", x, y, w, h, {"Values": [field]}, extra_objects=DROPDOWN)


def header(title, subtitle):
    return [textbox(title, 20, 8, 760, 40), textbox(subtitle, 20, 44, 760, 26, size="10pt", bold=False),
            slicer(C("applications", "channel"), 800, 12, 150), slicer(C("applications", "product"), 960, 12, 150),
            slicer(C("dim_date", "Month"), 1120, 12, 140)]


pages = []

# Page 1 - Executive summary
p = header("Digital Lending Onboarding: Executive Summary", "LendFlow Finance (fictional) · 30,000 applications · Jan-Jun 2026")
cards = ["Application Completion Rate", "KYC Success Rate", "Application Rejection Rate", "Avg Processing Hours",
         "Abandonment Rate", "Loan Approval Rate", "Disbursal Rate of Approved", "Start to Disbursal Conversion"]
for i, mname in enumerate(cards):
    p.append(visual("card", 20 + (i % 4) * 310, 84 + (i // 4) * 100, 300, 90, {"Values": [M(mname)]}))
p.append(visual("funnel", 20, 290, 720, 420, {"Category": [C("dim_stage", "stage_name")], "Y": [M("Apps Reached Stage")]},
                title="Application funnel (applications reaching each stage)", labels=True))
p.append(visual("lineChart", 760, 290, 500, 420, {"Category": [C("dim_date", "Month")],
                                                   "Y": [M("Application Completion Rate"), M("Start to Disbursal Conversion")]},
                title="Monthly completion vs disbursal conversion"))
pages.append(("Executive Summary", p))

# Page 2 - Drop-off analysis
p = header("Where and why applications are lost", "Non-disbursed applications by stage and reason")
p.append(visual("clusteredBarChart", 20, 84, 620, 626, {"Category": [C("applications", "drop_reason")], "Y": [M("Apps Lost")]},
                title="Drop-off / rejection reasons", sort_desc=("_Measures", "Apps Lost", "Measure"), labels=True))
p.append(visual("clusteredBarChart", 660, 84, 600, 300, {"Category": [C("applications", "drop_stage")], "Y": [M("Apps Lost")]},
                title="Applications lost by stage", sort_desc=("_Measures", "Apps Lost", "Measure"), labels=True))
p.append(visual("pivotTable", 660, 400, 600, 310, {"Rows": [C("applications", "channel"), C("applications", "device")],
                                                   "Values": [M("Apps Started"), M("Application Completion Rate"),
                                                              M("Abandonment Rate"), M("Start to Disbursal Conversion")]},
                title="Funnel by channel and device"))
pages.append(("Drop-off Analysis", p))

# Page 3 - KYC & income
p = header("KYC & Income Verification", "Method performance and failure reasons")
p.append(visual("clusteredBarChart", 20, 84, 610, 300, {"Category": [C("kyc_attempts", "kyc_method")], "Y": [M("KYC First Attempt Pass Rate")]},
                title="KYC first-attempt pass rate by method", sort_desc=("_Measures", "KYC First Attempt Pass Rate", "Measure"), labels=True))
p.append(visual("clusteredColumnChart", 650, 84, 610, 300, {"Category": [C("kyc_attempts", "time_slot")], "Y": [M("Video KYC Pass Rate")]},
                title="Video KYC pass rate: business hours vs off-hours", labels=True))
p.append(visual("clusteredBarChart", 20, 400, 610, 310, {"Category": [C("income_verification", "method")], "Y": [M("Income Verification Success Rate")]},
                title="Income verification success by method", sort_desc=("_Measures", "Income Verification Success Rate", "Measure"), labels=True))
p.append(visual("clusteredBarChart", 650, 400, 610, 310, {"Category": [C("kyc_attempts", "failure_reason")], "Y": [M("KYC Failed Attempts")]},
                title="KYC failure reasons (failed attempts)", sort_desc=("_Measures", "KYC Failed Attempts", "Measure"), labels=True))
pages.append(("KYC & Income", p))

# Page 4 - Underwriting & offer
p = header("Underwriting & Offer", "Decision path, waiting time and offer acceptance")
p.append(visual("clusteredColumnChart", 20, 84, 610, 300, {"Category": [C("credit_decisions", "tat_bucket")], "Y": [M("Underwriting Walk-away Rate")]},
                title="Walk-away rate by underwriting queue time", labels=True))
p.append(visual("clusteredBarChart", 650, 84, 610, 300, {"Category": [C("credit_decisions", "decision_path")],
                                                         "Y": [M("Avg Underwriting TAT Hours")]},
                title="Average underwriting TAT (hours): auto vs manual", labels=True))
p.append(visual("clusteredBarChart", 20, 400, 610, 310, {"Category": [C("customers", "credit_score_band")], "Y": [M("Loan Approval Rate")]},
                title="Approval rate by bureau score band", sort_desc=("_Measures", "Loan Approval Rate", "Measure"), labels=True))
p.append(visual("clusteredColumnChart", 650, 400, 610, 310, {"Category": [C("credit_decisions", "offer_band")], "Y": [M("Offer Acceptance Rate")]},
                title="Offer acceptance vs offer-to-requested amount", labels=True))
pages.append(("Underwriting & Offer", p))

# Page 5 - Segments
p = header("Segment Deep-dive", "Completion and disbursal by customer segment")
p.append(visual("pivotTable", 20, 84, 620, 400, {"Rows": [C("customers", "employment_type"), C("customers", "city_tier")],
                                                 "Values": [M("Apps Started"), M("Application Completion Rate"),
                                                            M("Start to Disbursal Conversion")]},
                title="Employment type × city tier"))
p.append(visual("clusteredBarChart", 660, 84, 600, 400, {"Category": [C("applications", "product")],
                                                         "Y": [M("Start to Disbursal Conversion")]},
                title="Start-to-disbursal conversion by product", labels=True))
p.append(visual("tableEx", 20, 500, 1240, 210, {"Values": [C("emandate_setup", "mandate_type"), M("Apps Started")]},
                title="e-Mandate setups by type"))
pages.append(("Segment Deep-dive", p))

report = {
    "config": json.dumps({"version": "5.59", "activeSectionIndex": 0, "defaultDrillFilterOtherVisuals": True,
                          "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": 1}}),
    "layoutOptimization": 0,
    "resourcePackages": [],
    "sections": [{"name": f"ReportSection{i}", "displayName": name, "displayOption": 1, "ordinal": i,
                  "width": 1280, "height": 720, "config": "{}", "filters": "[]", "visualContainers": vcs}
                 for i, (name, vcs) in enumerate(pages)],
}

# ------------------------------------------------------------------ write files
if OUT.exists():
    shutil.rmtree(OUT)
sm, rp = OUT / f"{NAME}.SemanticModel", OUT / f"{NAME}.Report"
sm.mkdir(parents=True)
rp.mkdir(parents=True)
w = lambda p, obj: p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")
w(OUT / f"{NAME}.pbip", {"version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
                         "settings": {"enableAutoRecovery": True}})
w(sm / "definition.pbism", {"version": "1.0", "settings": {}})
w(sm / "model.bim", model)
w(rp / "definition.pbir", {"version": "1.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}, "byConnection": None}})
w(rp / "report.json", report)
(OUT / ".gitignore").write_text("**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")
print(f"{len(tables)} tables, {len(MEASURES)} measures, {len(relationships)} relationships, "
      f"{len(pages)} pages, {sum(len(v) for _, v in pages)} visuals -> {OUT}")
