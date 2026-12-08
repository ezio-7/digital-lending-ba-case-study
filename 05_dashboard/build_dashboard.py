"""Builds dashboard.html (self-contained, interactive) and README chart PNGs
from ../03_data/lending.db. Run after generate_data.py."""
import json
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import pandas as pd

HERE = Path(__file__).parent
con = sqlite3.connect(HERE.parent / "03_data" / "lending.db")
q = lambda s: pd.read_sql_query(s, con)

apps = q("SELECT * FROM applications")
kyc = q("SELECT * FROM kyc_attempts")
cd = q("SELECT * FROM credit_decisions")
inc = q("SELECT * FROM income_verification")
for c in ("created_ts", "disbursed_ts"):
    apps[c] = pd.to_datetime(apps[c])

STAGES = ["Application Started", "Mobile OTP Verified", "Profile Completed", "KYC Verified", "Income Verified",
          "Credit Approved", "Offer Accepted", "Agreement & e-Mandate Signed", "Loan Disbursed"]


def pct(n, d):
    return round(100.0 * n / d, 1) if d else 0.0


def slice_stats(a):
    ids = set(a.application_id)
    k = kyc[kyc.application_id.isin(ids)]
    c = cd[cd.application_id.isin(ids)]
    kyc_apps = k.application_id.nunique()
    decided = c.decision.isin(["Approved", "Rejected"]).sum()
    approved = (c.decision == "Approved").sum()
    disb = a[a.final_status == "Disbursed"]
    e2e = (disb.disbursed_ts - disb.created_ts).dt.total_seconds() / 3600
    lost = a[a.final_status != "Disbursed"]
    reasons = (lost.groupby(["drop_stage", "drop_reason"]).size().sort_values(ascending=False).head(10)
               .reset_index(name="n"))
    return {
        "kpi": {
            "started": len(a),
            "completion": pct((a.last_stage_seq >= 5).sum(), len(a)),
            "kyc_success": pct(k[k.result == "Success"].application_id.nunique(), kyc_apps),
            "kyc_first": pct(((k.attempt_no == 1) & (k.result == "Success")).sum(), kyc_apps),
            "rejection": pct(((a.final_status == "Rejected") & (a.drop_stage == "Credit Approved")).sum(),
                             (a.last_stage_seq >= 5).sum()),
            "abandonment": pct((a.final_status == "Abandoned").sum(), len(a)),
            "approval": pct(approved, decided),
            "disb_of_approved": pct(len(disb), approved),
            "conversion": pct(len(disb), len(a)),
            "avg_hours": round(float(e2e.mean()), 1),
            "disbursed_cr": round(float(disb.disbursed_amount.sum()) / 1e7, 1),
        },
        "funnel": [int((a.last_stage_seq >= i + 1).sum()) for i in range(len(STAGES))],
        "reasons": [{"label": f"{r.drop_reason}", "stage": r.drop_stage, "n": int(r.n),
                     "pct": pct(r.n, len(lost))} for r in reasons.itertuples()],
    }


slices = {"All channels": slice_stats(apps)}
for ch in ["Mobile App", "Web", "Partner/DSA", "Referral"]:
    slices[ch] = slice_stats(apps[apps.channel == ch])

static = {
    "kyc_methods": q("""
        WITH f AS (SELECT application_id, kyc_method m, result r FROM kyc_attempts WHERE attempt_no = 1)
        SELECT m AS label, COUNT(*) n, ROUND(100.0*AVG(r='Success'),1) AS v FROM f GROUP BY m ORDER BY v DESC
    """).to_dict("records"),
    "video_hours": q("""
        SELECT CASE WHEN CAST(strftime('%H', attempt_ts) AS INT) BETWEEN 9 AND 18 AND strftime('%w', attempt_ts) <> '0'
                    THEN 'Business hours' ELSE 'Off-hours / Sunday' END AS label,
               COUNT(*) n, ROUND(100.0*AVG(result='Success'),1) v
        FROM kyc_attempts WHERE kyc_method='Video KYC' GROUP BY label ORDER BY v DESC
    """).to_dict("records"),
    "income": q("""SELECT method label, COUNT(*) n, ROUND(100.0*AVG(result='Success'),1) v,
                          ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM income_verification),1) mix
                   FROM income_verification GROUP BY method ORDER BY v DESC""").to_dict("records"),
    "tat": q("""SELECT CASE WHEN tat_hours < 24 THEN '< 24h' WHEN tat_hours < 48 THEN '24–48h'
                            WHEN tat_hours < 72 THEN '48–72h' ELSE '72h+' END label,
                       MIN(tat_hours) o, COUNT(*) n, ROUND(100.0*AVG(decision='Withdrawn'),1) v
                FROM credit_decisions WHERE decision_path='Manual Underwriting' GROUP BY label ORDER BY o""")
             .drop(columns="o").to_dict("records"),
    "offer": q("""WITH o AS (SELECT 1.0*c.offer_amount/c.requested_amount r, a.last_stage_seq s
                             FROM credit_decisions c JOIN applications a USING(application_id) WHERE c.decision='Approved')
                  SELECT CASE WHEN r>=0.9 THEN '≥ 90% of ask' WHEN r>=0.7 THEN '70–89% of ask' ELSE '< 70% of ask' END label,
                         MIN(-r) o, COUNT(*) n, ROUND(100.0*AVG(s>=7),1) v FROM o GROUP BY label ORDER BY o""")
               .drop(columns="o").to_dict("records"),
    "monthly": q("""SELECT strftime('%Y-%m', created_ts) m, COUNT(*) n,
                           ROUND(100.0*AVG(last_stage_seq>=5),1) completion,
                           ROUND(100.0*AVG(final_status='Disbursed'),1) disbursed
                    FROM applications GROUP BY m ORDER BY m""").to_dict("records"),
    "path": q("""SELECT decision_path label, COUNT(*) n, ROUND(AVG(tat_hours),1) tat,
                        ROUND(100.0*AVG(decision='Withdrawn'),1) walk FROM credit_decisions GROUP BY decision_path""")
             .to_dict("records"),
    "opportunity": pd.read_csv(HERE.parent / "04_sql_analysis" / "results" / "q19_opportunity_sizing.csv").to_dict("records"),
}

data = {"stages": STAGES, "slices": slices, "static": static}
html = (HERE / "dashboard_template.html").read_text().replace("/*__DATA__*/null", json.dumps(data))
(HERE / "dashboard.html").write_text(html)
print("dashboard.html written;", slices["All channels"]["kpi"])

# ------------------------------------------------------------------ README PNGs
IMG = HERE.parent / "images"
IMG.mkdir(exist_ok=True)
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "sans-serif", "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK})


def hbar(labels, values, fname, title, subtitle, fmt="{:.1f}%", highlight=None, xmax=None):
    fig, ax = plt.subplots(figsize=(8, 0.48 * len(labels) + 1.3), dpi=160)
    colors = [ORANGE if (highlight and highlight(l, v)) else BLUE for l, v in zip(labels, values)]
    y = range(len(labels))[::-1]
    ax.barh(list(y), values, color=colors, height=0.62)
    for yi, v in zip(y, values):
        ax.text(v + (xmax or max(values)) * 0.01, yi, fmt.format(v), va="center", color=INK, fontsize=9)
    ax.set_yticks(list(y), labels)
    ax.set_xlim(0, (xmax or max(values)) * 1.12)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.text(0.01, 0.97, title, ha="left", va="top", fontsize=12, fontweight="bold", color=INK)
    fig.text(0.01, 0.915, subtitle, ha="left", va="top", fontsize=9, color=MUTED)
    fig.savefig(IMG / fname)
    plt.close(fig)


f = slices["All channels"]["funnel"]
steps = [None] + [f[i] / f[i - 1] for i in range(1, len(f))]
worst = min(range(1, len(f)), key=lambda i: steps[i])
hbar(STAGES, f, "funnel.png", "Application funnel, H1 2026 (30,000 starts)",
     "Orange = biggest step loss: credit decision (4,178 rejected + 2,146 walked away)",
     fmt="{:,.0f}", highlight=lambda l, v: l == STAGES[worst])
km = static["kyc_methods"]
hbar([r["label"] for r in km], [r["v"] for r in km], "kyc_methods.png", "KYC first-attempt pass rate by method",
     "Manual upload and Video KYC fail far more often than DigiLocker", highlight=lambda l, v: v < 60, xmax=100)
tt = static["tat"]
hbar([r["label"] for r in tt], [r["v"] for r in tt], "underwriting_walkaway.png",
     "Customers who withdraw during manual underwriting, by queue time",
     "Walk-away rate more than triples once the wait exceeds 72 hours", highlight=lambda l, v: v > 25, xmax=50)
im = static["income"]
hbar([f'{r["label"]} ({r["mix"]:.0f}% of users)' for r in im], [r["v"] for r in im], "income_methods.png",
     "Income verification success by method",
     "PDF upload is the default and most used, yet the least reliable", highlight=lambda l, v: v < 75, xmax=100)
print("PNGs written to", IMG)
