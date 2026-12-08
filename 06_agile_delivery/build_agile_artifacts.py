"""Single source of truth for user stories, UAT cases and traceability.
Generates user_stories.md and UAT_Test_Cases_and_RTM.xlsx so IDs never drift."""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule

HERE = Path(__file__).parent

BRS = {
    "BR-01": ("Raise first-attempt KYC success via smart method routing", "KYC success rate"),
    "BR-02": ("Simplify income verification", "Application completion rate"),
    "BR-03": ("Reduce underwriting TAT and walk-aways", "Avg processing time; Approval-to-disbursal"),
    "BR-04": ("Set expectations early; lift offer acceptance", "Rejection rate; Offer acceptance"),
    "BR-05": ("Reduce OTP and profile effort", "Application completion rate"),
    "BR-06": ("Increase e-mandate success", "Disbursal rate of approved"),
    "BR-07": ("Recover mid-journey drop-offs", "Abandonment rate"),
    "BR-08": ("Stage-level funnel visibility", "All KPIs (monitoring)"),
}

EPICS = {
    "BR-01": "E1 Smart KYC", "BR-02": "E2 Frictionless Income Check", "BR-03": "E3 Faster Decisioning",
    "BR-04": "E4 Transparent Offers", "BR-05": "E5 Low-effort Onboarding", "BR-06": "E6 Reliable e-Mandate",
    "BR-07": "E7 Drop-off Recovery", "BR-08": "E8 Funnel MIS",
}

# (US id, FR id, BR id, persona, want, so_that, [AC gherkin], MoSCoW, points)
STORIES = [
    ("US-01", "FR-01", "BR-01", "loan applicant", "to be offered the most reliable KYC method first (DigiLocker)",
     "I can verify my identity in one attempt",
     ["Given I have completed my profile, When I reach the KYC step, Then DigiLocker is shown as the recommended option above Aadhaar OTP",
      "Given I am on the KYC step, Then Manual Document Upload is not shown until two digital methods have failed or are unavailable"],
     "Must", 5),
    ("US-02", "FR-02", "BR-01", "loan applicant whose Aadhaar is not linked to my current mobile",
     "to be switched to DigiLocker automatically when Aadhaar OTP fails",
     "I don't get stuck or have to restart",
     ["Given Aadhaar OTP returns 'mobile not linked' or times out, When the error is received, Then I see a one-tap 'Verify with DigiLocker' option on the same screen",
      "Given I switch to DigiLocker, Then my already-entered PAN and profile data are retained",
      "Given 3 KYC attempts have failed, Then the application moves to 'KYC Rejected' and an assisted-KYC callback is offered (BRL-01)"],
     "Must", 5),
    ("US-03", "FR-03", "BR-01", "loan applicant uploading ID documents",
     "instant feedback if my photo is blurry or cropped", "my document isn't rejected later",
     ["Given I capture a document image, When blur/glare/crop score fails threshold, Then submission is blocked and guidance text is shown",
      "Given the image passes quality check, Then upload proceeds without additional prompts"],
     "Should", 8),
    ("US-04", "FR-04", "BR-01", "loan applicant applying at night",
     "to see whether Video KYC agents are available, and book a slot if not", "I don't wait for an agent who isn't there",
     ["Given no Video KYC agent is online, When I view KYC options, Then Video KYC shows 'Book a slot' instead of 'Start now'",
      "Given I book a slot, Then I receive SMS/WhatsApp confirmation and a reminder 15 minutes before",
      "Given agents are online, Then estimated wait time is displayed and refreshed every 30 seconds"],
     "Must", 5),
    ("US-05", "FR-05", "BR-07", "loan applicant who gets interrupted",
     "to resume my application from where I left off on any device", "I don't re-enter information",
     ["Given I completed stage N and exit, When I log in again within 30 days, Then I land on stage N+1 with prior data pre-filled",
      "Given 30 days have passed, Then the draft is expired and I am informed before starting fresh"],
     "Must", 8),
    ("US-06", "FR-06", "BR-02", "salaried or self-employed applicant",
     "to verify income through Account Aggregator by default", "I don't hunt for and upload bank statements",
     ["Given my bank is on the AA network, When I reach income verification, Then AA is the default option",
      "Given my bank is not on the AA network, Then PDF upload is shown as the default with a note explaining why",
      "Given AA consent fails or times out, Then I can switch to PDF upload without losing progress"],
     "Must", 8),
    ("US-07", "FR-07", "BR-02", "applicant uploading a PDF statement",
     "to upload password-protected statements and know immediately if the period is short",
     "my upload isn't rejected after I submit",
     ["Given I upload a password-protected PDF, Then I am prompted for the password and the file is parsed successfully",
      "Given my statements cover fewer than 6 months, Then I see which months are missing before submission (BRL-02)",
      "Given an incorrect PDF password is entered 3 times, Then I am offered AA or Net Banking as alternatives"],
     "Must", 5),
    ("US-08", "FR-08", "BR-03", "credit risk manager",
     "auto-decision rules for the 650-699 band and self-employed applicants with AA cash-flow data",
     "low-risk applications don't wait in the manual queue",
     ["Given a 650-699 applicant passes AA cash-flow rules, Then the decision is automated within 5 minutes",
      "Given the rule set is in shadow mode, Then the auto-decision is logged but the case still routes to manual review",
      "Given the kill-switch is enabled, Then all affected segments revert to manual review immediately"],
     "Must", 13),
    ("US-09", "FR-09", "BR-03", "underwriting operations lead",
     "an SLA timer, age-based sorting and auto-escalation in the manual queue",
     "no case waits more than 24 hours",
     ["Given a case is in the queue, Then the remaining SLA time is shown and the queue is sorted oldest-first",
      "Given a case reaches 18 hours, Then it is auto-escalated to the Underwriting Lead with an alert",
      "Given it is a weekend, Then cases are assigned to the weekend roster"],
     "Must", 8),
    ("US-10", "FR-10", "BR-03", "applicant awaiting a decision",
     "to see live status and receive updates", "I know my application is progressing and don't apply elsewhere",
     ["Given my application is submitted, Then I receive a confirmation with expected decision time",
      "Given my case is in review for 12 hours, Then I receive a progress notification",
      "Given a decision is made, Then I am notified within 5 minutes via push and SMS"],
     "Should", 5),
    ("US-11", "FR-11", "BR-04", "loan applicant",
     "to see an indicative eligible amount before I complete KYC", "I know what to expect before investing time",
     ["Given I consent to a soft bureau check, When I complete my profile, Then an indicative range (min-max) is displayed",
      "Given I decline consent, Then the journey continues without the indicative range",
      "Given a soft pull is performed, Then no hard enquiry is recorded on the bureau (BRL-04)"],
     "Should", 8),
    ("US-12", "FR-12", "BR-04", "approved applicant",
     "to adjust amount and tenure and understand why my limit is lower", "I can choose an offer that works for me",
     ["Given I am approved for less than requested, Then the reason category is displayed",
      "Given I move the amount/tenure slider, Then EMI, APR and total cost update instantly and never exceed the approved limit (BRL-07)",
      "Given I request a re-review, Then a ticket is created and I receive acknowledgement"],
     "Should", 8),
    ("US-13", "FR-13", "BR-05", "mobile-web applicant",
     "my profile pre-filled and fewer fields to complete", "I can finish quickly on my phone",
     ["Given PAN is verified, Then name, DOB and address are pre-filled and editable",
      "Given I search for an employer, Then fuzzy matches appear and 'Other' allows free text",
      "Then the profile step has no more than 12 mandatory fields"],
     "Should", 8),
    ("US-14", "FR-14", "BR-05", "applicant signing up",
     "OTP auto-read and alternate channels if SMS doesn't arrive", "I'm not blocked at step one",
     ["Given I am on Android, Then the OTP is auto-filled on arrival",
      "Given 30 seconds have passed, Then the resend option becomes active",
      "Given two OTP attempts fail, Then WhatsApp and voice OTP options are shown"],
     "Could", 3),
    ("US-15", "FR-15", "BR-06", "approved applicant setting up repayment",
     "UPI Autopay suggested by default and to see if my bank supports eNACH", "my mandate succeeds first time",
     ["Given my EMI is within the UPI mandate limit, Then UPI Autopay is the default option",
      "Given I choose Net Banking eNACH, Then banks not live on eNACH are greyed out with an alternative suggested"],
     "Should", 5),
    ("US-16", "FR-16", "BR-07", "applicant who dropped off",
     "a timely reminder with a link to continue", "I can complete my application",
     ["Given I am inactive for 1 hour at a stage, Then I receive a stage-specific nudge with a resume deep-link",
      "Given I have received 3 nudges or opted out, Then no further nudges are sent (BRL-05)",
      "Given the current time is outside 9am-9pm, Then the nudge is queued until 9am"],
     "Must", 5),
    ("US-17", "FR-17", "BR-07", "applicant who is stuck",
     "to request a callback from any screen", "someone helps me complete the application",
     ["Given I tap 'Request a callback', Then a task with my application context is created in the assisted-sales queue",
      "Then I see the expected callback window"],
     "Could", 5),
    ("US-18", "FR-18", "BR-08", "business analyst",
     "every stage entry, completion and failure logged with reason codes", "drop-offs can be measured and diagnosed",
     ["Given any stage event occurs, Then an event with application_id, stage, status, reason_code, channel, device and timestamp is written",
      "Then daily event counts reconcile to the applications table within 0.5% (NFR-06)"],
     "Must", 8),
    ("US-19", "FR-19", "BR-08", "Head of Digital Lending",
     "a daily-refreshed funnel dashboard with drill-downs and alerts", "I can act on problems within a day",
     ["Given the dashboard is opened, Then the six KPIs show current vs baseline vs target",
      "Given I filter by channel/device/product, Then all visuals update consistently",
      "Given a KPI breaches its threshold (e.g., KYC first-pass < 80%), Then the owner receives an email alert"],
     "Must", 8),
]

# (TC id, US id, scenario, preconditions, steps, test data, expected, type, priority, status, defect)
TESTS = [
    ("TC-001", "US-01", "DigiLocker shown as recommended KYC method", "Profile completed", "1. Proceed to KYC step 2. Observe method order", "Applicant A (salaried, Android)", "DigiLocker shown first with 'Recommended' tag; Manual Upload hidden", "Positive", "High", "Pass", ""),
    ("TC-002", "US-01", "Manual upload hidden until digital methods fail", "Profile completed", "1. Open KYC 2. Look for Manual Upload", "Applicant A", "Manual Upload not visible", "Negative", "Medium", "Pass", ""),
    ("TC-003", "US-02", "Auto-switch to DigiLocker on 'mobile not linked'", "Aadhaar not linked to mobile (stub)", "1. Choose Aadhaar OTP 2. Submit Aadhaar 3. Receive error", "Aadhaar stub: NOT_LINKED", "One-tap DigiLocker option shown on same screen; PAN retained", "Negative", "High", "Pass", ""),
    ("TC-004", "US-02", "KYC rejected after 3 failed attempts", "Stub all KYC to fail", "1. Fail Aadhaar OTP 2. Fail DigiLocker 3. Fail Video KYC", "Stub: FAIL x3", "Status = KYC Rejected; assisted callback offered", "Edge", "High", "Fail", "DEF-001"),
    ("TC-005", "US-02", "Retest: KYC rejected after 3 failed attempts", "DEF-001 fixed in build 1.4.2", "Repeat TC-004", "Stub: FAIL x3", "Status = KYC Rejected; callback offered", "Edge", "High", "Pass", ""),
    ("TC-006", "US-03", "Blurry document blocked", "On document capture", "1. Capture blurred PAN image", "Blur score 0.2", "Submission blocked; guidance text shown", "Negative", "Medium", "Pass", ""),
    ("TC-007", "US-03", "Clear document accepted", "On document capture", "1. Capture clear PAN image", "Blur score 0.9", "Upload succeeds", "Positive", "Medium", "Pass", ""),
    ("TC-008", "US-04", "Video KYC off-hours shows slot booking", "System time 22:30; no agents online", "1. Open KYC options", "Roster API: 0 agents", "'Book a slot' displayed instead of 'Start now'", "Positive", "High", "Pass", ""),
    ("TC-009", "US-04", "Slot reminder sent", "Slot booked for 10:00", "1. Wait until 09:45", "Slot 10:00", "Reminder SMS/WhatsApp received at 09:45", "Positive", "Medium", "Pass", ""),
    ("TC-010", "US-04", "Live wait time during business hours", "3 agents online", "1. Open KYC options 2. Wait 30s", "Roster API: 3 agents", "Estimated wait displayed and refreshed", "Positive", "Low", "Pass", ""),
    ("TC-011", "US-05", "Resume on a different device", "Stage 4 completed on Android", "1. Log in on desktop", "Applicant B", "Lands on Income Verification with data pre-filled", "Positive", "High", "Pass", ""),
    ("TC-012", "US-05", "Draft expiry after 30 days", "Draft last active 31 days ago", "1. Log in", "System date +31d", "Expiry message; new application started", "Edge", "Medium", "Pass", ""),
    ("TC-013", "US-06", "AA default for supported bank", "Bank = HDFC (on AA)", "1. Reach income step", "AA bank list stub", "AA preselected as default", "Positive", "High", "Pass", ""),
    ("TC-014", "US-06", "PDF default for non-AA bank", "Bank not on AA", "1. Reach income step", "Bank: Co-op bank X", "PDF default with explanation", "Negative", "High", "Pass", ""),
    ("TC-015", "US-06", "Fallback when AA consent times out", "AA consent pending > 5 min", "1. Initiate AA 2. Let consent expire", "AA stub: TIMEOUT", "Switch to PDF offered; prior data kept", "Negative", "High", "Fail", "DEF-002"),
    ("TC-016", "US-06", "Retest: AA consent timeout fallback", "DEF-002 fixed in build 1.4.3", "Repeat TC-015", "AA stub: TIMEOUT", "Switch to PDF offered; prior data kept", "Negative", "High", "Pass", ""),
    ("TC-017", "US-07", "Password-protected PDF parsed", "On PDF upload", "1. Upload protected PDF 2. Enter password", "6-month PDF, pwd=correct", "File parsed; income extracted", "Positive", "High", "Pass", ""),
    ("TC-018", "US-07", "Short statement flagged before submit", "On PDF upload", "1. Upload 4-month statement", "Jan-Apr only", "Missing months listed; submit disabled", "Negative", "High", "Pass", ""),
    ("TC-019", "US-07", "Wrong password 3 times", "On PDF upload", "1. Enter wrong password 3x", "pwd=wrong", "AA / Net Banking alternatives offered", "Edge", "Medium", "Pass", ""),
    ("TC-020", "US-08", "Auto decision for 650-699 with AA data", "Rule set live", "1. Submit application", "Score 672, AA FOIR 35%", "Decision in < 5 min; path = Auto", "Positive", "High", "Pass", ""),
    ("TC-021", "US-08", "Shadow mode logs but routes to manual", "Rule set in shadow mode", "1. Submit application", "Score 672", "Shadow decision logged; case in manual queue", "Positive", "High", "Pass", ""),
    ("TC-022", "US-08", "Kill-switch reverts to manual", "Kill-switch ON", "1. Submit application", "Score 672", "Routed to manual review", "Edge", "High", "Pass", ""),
    ("TC-023", "US-09", "Queue sorted by age with SLA timer", "10 cases in queue", "1. Open underwriter queue", "Mixed ages", "Oldest first; SLA countdown visible", "Positive", "High", "Pass", ""),
    ("TC-024", "US-09", "Escalation at 18 h", "Case aged 17h59m", "1. Advance clock 2 min", "Case U-1001", "Escalation alert to Underwriting Lead", "Edge", "High", "Pass", ""),
    ("TC-025", "US-10", "Submission confirmation with ETA", "Application submitted", "1. Submit", "Applicant C", "Push + SMS with expected decision time", "Positive", "Medium", "Pass", ""),
    ("TC-026", "US-10", "12-hour progress notification", "Case in review 12 h", "1. Advance clock", "Applicant C", "Progress notification received", "Positive", "Medium", "Pass", ""),
    ("TC-027", "US-11", "Indicative range shown after consent", "Profile done; consent given", "1. Complete profile", "Score 731", "Range e.g. ₹1.5-2.5 L displayed", "Positive", "Medium", "Pass", ""),
    ("TC-028", "US-11", "No hard enquiry on soft pull", "Soft pull executed", "1. Check bureau enquiry log", "Bureau sandbox", "Enquiry type = SOFT", "Negative", "High", "Pass", ""),
    ("TC-029", "US-12", "Slider cannot exceed approved limit", "Approved ₹2 L", "1. Drag slider to max", "Approved 200000", "Max = ₹2,00,000; EMI/APR update", "Edge", "High", "Fail", "DEF-003"),
    ("TC-030", "US-12", "Retest: slider limit", "DEF-003 fixed in build 1.4.3", "Repeat TC-029", "Approved 200000", "Max = ₹2,00,000", "Edge", "High", "Pass", ""),
    ("TC-031", "US-13", "Profile pre-filled from PAN", "PAN verified", "1. Open profile", "PAN stub", "Name/DOB/address pre-filled; ≤ 12 mandatory fields", "Positive", "Medium", "Pass", ""),
    ("TC-032", "US-13", "Employer fuzzy search", "On profile", "1. Type 'infosis'", "-", "'Infosys' suggested; 'Other' available", "Positive", "Low", "Pass", ""),
    ("TC-033", "US-14", "OTP fallback to WhatsApp", "2 OTP failures", "1. Fail OTP twice", "SMS stub: not delivered", "WhatsApp and voice OTP options shown", "Negative", "Medium", "Pass", ""),
    ("TC-034", "US-15", "UPI Autopay default within limit", "EMI ₹8,500", "1. Reach mandate step", "-", "UPI Autopay preselected", "Positive", "Medium", "Pass", ""),
    ("TC-035", "US-15", "Non-live eNACH bank greyed out", "NB eNACH chosen", "1. Open bank list", "NPCI stub: Bank Y inactive", "Bank Y disabled; alternative suggested", "Negative", "Medium", "Pass", ""),
    ("TC-036", "US-16", "1-hour stage nudge", "Inactive 1 h at Income step", "1. Advance clock 1 h", "Applicant D", "WhatsApp nudge with resume deep-link", "Positive", "High", "Pass", ""),
    ("TC-037", "US-16", "Quiet hours respected", "Nudge due at 23:00", "1. Advance clock", "Applicant D", "Nudge queued until 09:00", "Edge", "Medium", "Fail", "DEF-004"),
    ("TC-038", "US-16", "Frequency cap of 3 nudges", "3 nudges sent", "1. Remain inactive", "Applicant D", "No 4th nudge", "Edge", "Medium", "Pass", ""),
    ("TC-039", "US-17", "Callback request creates task", "Any stage", "1. Tap 'Request a callback'", "Applicant E", "Task created with context; callback window shown", "Positive", "Low", "Pass", ""),
    ("TC-040", "US-18", "Stage event logged with reason code", "Event pipeline live", "1. Fail KYC once 2. Query events table", "-", "Event row with reason_code = AADHAAR_NOT_LINKED", "Positive", "High", "Pass", ""),
    ("TC-041", "US-18", "Event reconciliation ≥ 99.5%", "1 day of events", "1. Run reconciliation SQL", "Prod-like sample", "Variance ≤ 0.5%", "Positive", "High", "Pass", ""),
    ("TC-042", "US-19", "KPI cards show actual vs target", "Dashboard refreshed", "1. Open Executive page", "-", "6 KPIs with baseline and target", "Positive", "High", "Pass", ""),
    ("TC-043", "US-19", "Filters update all visuals", "Dashboard open", "1. Filter Channel = Web", "-", "All visuals filtered consistently", "Positive", "Medium", "Pass", ""),
    ("TC-044", "US-19", "Threshold alert email", "KYC first-pass set to 78%", "1. Trigger refresh", "Test dataset", "Alert email to KYC owner", "Edge", "Medium", "Pass", ""),
]

DEFECTS = [
    ("DEF-001", "TC-004", "Application stays in 'KYC Pending' after 3rd failure instead of 'KYC Rejected'", "High", "P1", "Closed", "Fixed in 1.4.2; retested TC-005"),
    ("DEF-002", "TC-015", "AA consent timeout clears income step data when switching to PDF", "High", "P1", "Closed", "Fixed in 1.4.3; retested TC-016"),
    ("DEF-003", "TC-029", "Offer slider allows ₹2,05,000 due to rounding on step size", "Critical", "P1", "Closed", "Fixed in 1.4.3; retested TC-030"),
    ("DEF-004", "TC-037", "Nudge sent at 23:00 because scheduler uses UTC instead of IST", "Medium", "P2", "Open", "Fix in 1.4.4; workaround: disable night batch"),
]

RETESTED_IN = {"TC-004": "TC-005", "TC-015": "TC-016", "TC-029": "TC-030"}

KPIS = [
    ("Application completion rate", "Apps with income verified ÷ apps started", "57.0%", "68%", "Product Manager"),
    ("KYC verification success rate", "Apps KYC-verified ÷ apps attempting KYC", "86.2%", "93%", "KYC Product Owner"),
    ("KYC first-attempt pass rate", "Attempt-1 successes ÷ apps attempting KYC", "73.9%", "85%", "KYC Product Owner"),
    ("Application rejection rate", "Credit-rejected ÷ completed applications", "24.4%", "≤ 22%", "Credit Head"),
    ("Average processing time", "Mean hours start → disbursal (disbursed loans)", "41.8 h", "≤ 24 h", "Ops Lead"),
    ("Application abandonment rate", "Abandoned ÷ apps started", "59.8%", "≤ 48%", "Product Manager"),
    ("Loan approval rate", "Approved ÷ (approved + rejected)", "72.1%", "75%", "Credit Head"),
    ("Disbursal rate (of approved)", "Disbursed ÷ approved", "70.8%", "80%", "Ops Lead"),
    ("Start → disbursal conversion", "Disbursed ÷ apps started", "25.4%", "≥ 31%", "Sponsor"),
]

# ---------------------------------------------------------------- markdown
md = ["# Product Backlog: User Stories & Acceptance Criteria\n",
      "Format: *As a <persona>, I want <goal>, so that <benefit>.* Acceptance criteria use Given/When/Then. "
      "Estimates are in story points (Fibonacci). Every story traces to a functional requirement (FR) and business requirement (BR); see the RTM in `UAT_Test_Cases_and_RTM.xlsx`.\n",
      "## Definition of Ready\n- Story traces to an FR/BR, AC agreed with PO, dependencies identified, test data known, estimated.\n",
      "## Definition of Done\n- AC met, UAT cases passed, no open P1/P2 defects, events instrumented (FR-18), PO accepted.\n"]
for br, epic in EPICS.items():
    md.append(f"\n## {epic}  ·  {br}: {BRS[br][0]}\n")
    for us, fr, b, persona, want, so, acs, prio, pts in STORIES:
        if b != br:
            continue
        md.append(f"### {us} ({fr}) · {prio} · {pts} pts\n**As a** {persona}, **I want** {want}, **so that** {so}.\n\n**Acceptance criteria**")
        for i, ac in enumerate(acs, 1):
            md.append(f"{i}. {ac}")
        tcs = ", ".join(t[0] for t in TESTS if t[1] == us)
        md.append(f"\n*UAT coverage:* {tcs}\n")
total_pts = sum(s[8] for s in STORIES)
md.append(f"\n---\n**Backlog size:** {len(STORIES)} stories · {total_pts} story points · {len(EPICS)} epics\n")
(HERE / "user_stories.md").write_text("\n".join(md))

# ---------------------------------------------------------------- workbook
wb = Workbook()
HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(bold=True, color="FFFFFF")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


def sheet(ws, headers, rows, widths):
    ws.append(headers)
    for r in rows:
        ws.append(list(r))
    for c in ws[1]:
        c.fill, c.font, c.alignment = HDR_FILL, HDR_FONT, Alignment(wrap_text=True, vertical="center")
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row):
        for c in row:
            c.border = BORDER
            if c.row > 1:
                c.alignment = WRAP
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


# Summary
ws = wb.active
ws.title = "UAT Summary"
ws["A1"] = "UAT Summary: Digital Lending Onboarding Release 1.4"
ws["A1"].font = Font(bold=True, size=14, color="1F3864")
ws["A2"] = "Cycle: UAT-1 (build 1.4.1) + retest (1.4.2 / 1.4.3) · Environment: UAT · Testers: Ops, Credit, DSA partner, BA"
summary = [
    ("Total executions (incl. retests)", '=COUNTA(\'UAT Test Cases\'!A2:A500)'),
    ("Passed", '=COUNTIF(\'UAT Test Cases\'!J2:J500,"Pass")'),
    ("Failed (incl. later retested)", '=COUNTIF(\'UAT Test Cases\'!J2:J500,"Fail")'),
    ("Final pass rate (latest run per scenario)", '=B5/(B4-COUNTA(\'UAT Test Cases\'!M2:M500))'),
    ("First-run pass rate", "=B5/B4"),
    ("Defects raised", "=COUNTA(Defects!A2:A200)"),
    ("Open defects", '=COUNTIF(Defects!F2:F200,"Open")'),
    ("User stories covered", "=COUNTA(RTM!D2:D200)"),
    ("Requirements with ≥1 passed test", '=COUNTIF(RTM!H2:H200,"Covered - Passed")'),
]
for i, (k, f) in enumerate(summary, start=4):
    ws.cell(row=i, column=1, value=k).font = Font(bold=True)
    ws.cell(row=i, column=2, value=f)
ws["B7"].number_format = "0.0%"
ws["B8"].number_format = "0.0%"
ws["A14"] = "Exit criteria"
ws["A14"].font = Font(bold=True)
for i, t in enumerate(["100% of Must-have stories tested", "≥ 95% final pass rate (latest run per scenario)", "0 open Critical/High defects",
                       "Open Medium defects have an agreed workaround and fix date", "Business sign-off from Sponsor, Credit, Compliance"], 15):
    ws.cell(row=i, column=1, value=f"• {t}")
ws["A21"] = "Recommendation: GO for production, conditional on DEF-004 (Medium, workaround in place) being fixed in 1.4.4."
ws["A21"].font = Font(bold=True, color="2E7D32")
ws.column_dimensions["A"].width = 42
ws.column_dimensions["B"].width = 14

ws = wb.create_sheet("Business Requirements")
sheet(ws, ["BR ID", "Business requirement", "KPI impacted", "Epic"],
      [(k, v[0], v[1], EPICS[k]) for k, v in BRS.items()], [10, 55, 40, 28])

ws = wb.create_sheet("User Stories")
sheet(ws, ["US ID", "FR ID", "BR ID", "Epic", "User story", "Acceptance criteria", "MoSCoW", "Story points"],
      [(us, fr, br, EPICS[br], f"As a {p}, I want {w}, so that {s}.", "\n".join(f"{i}. {a}" for i, a in enumerate(ac, 1)), pr, pt)
       for us, fr, br, p, w, s, ac, pr, pt in STORIES], [8, 8, 8, 22, 50, 80, 9, 8])

ws = wb.create_sheet("UAT Test Cases")
fr_of = {s[0]: s[1] for s in STORIES}
sheet(ws, ["TC ID", "US ID", "FR ID", "Scenario", "Preconditions", "Test steps", "Test data", "Expected result",
           "Type", "Status", "Priority", "Defect ID", "Retested in", "Tester", "Executed on"],
      [(t[0], t[1], fr_of[t[1]], t[2], t[3], t[4], t[5], t[6], t[7], t[9], t[8], t[10] or None, RETESTED_IN.get(t[0]),
        ["Ops Analyst", "Credit Analyst", "DSA Partner", "BA"][i % 4], f"2026-09-{8 + i // 6:02d}")
       for i, t in enumerate(TESTS)], [8, 7, 7, 34, 26, 34, 20, 38, 9, 9, 9, 9, 10, 13, 11])
dv = DataValidation(type="list", formula1='"Pass,Fail,Blocked,Not Run"', allow_blank=True)
ws.add_data_validation(dv)
dv.add(f"J2:J{ws.max_row}")
red, green = PatternFill("solid", fgColor="F8D7DA"), PatternFill("solid", fgColor="D4EDDA")
ws.conditional_formatting.add(f"J2:J{ws.max_row}", CellIsRule(operator="equal", formula=['"Fail"'], fill=red))
ws.conditional_formatting.add(f"J2:J{ws.max_row}", CellIsRule(operator="equal", formula=['"Pass"'], fill=green))

ws = wb.create_sheet("Defects")
sheet(ws, ["Defect ID", "Found in TC", "Description", "Severity", "Priority", "Status", "Resolution / notes"],
      DEFECTS, [10, 11, 60, 10, 9, 9, 40])

ws = wb.create_sheet("RTM")
rtm_rows = []
for us, fr, br, *_ in STORIES:
    tcs = [t for t in TESTS if t[1] == us]
    final = [t for t in tcs if t[0] not in RETESTED_IN]  # retests supersede the failed run
    status = "Covered - Passed" if all(t[9] == "Pass" for t in final) else "Covered - Open defect"
    rtm_rows.append((br, BRS[br][0], fr, us, ", ".join(t[0] for t in tcs), len(tcs), BRS[br][1], status))
sheet(ws, ["BR ID", "Business requirement", "FR ID", "US ID", "Test cases", "# Tests", "KPI impacted", "Coverage status"],
      rtm_rows, [8, 40, 8, 8, 26, 8, 34, 22])
amber = PatternFill("solid", fgColor="FFF3CD")
ws.conditional_formatting.add(f"H2:H{ws.max_row}", CellIsRule(operator="equal", formula=['"Covered - Open defect"'], fill=amber))
ws.conditional_formatting.add(f"H2:H{ws.max_row}", CellIsRule(operator="equal", formula=['"Covered - Passed"'], fill=green))

ws = wb.create_sheet("KPI Definitions")
sheet(ws, ["KPI", "Formula", "Baseline H1-2026", "Target", "Owner"], KPIS, [32, 50, 16, 10, 20])

wb.save(HERE / "UAT_Test_Cases_and_RTM.xlsx")
print(f"{len(STORIES)} stories ({total_pts} pts), {len(TESTS)} test cases, {len(DEFECTS)} defects")
print("RTM:", sum(r[7] == "Covered - Passed" for r in rtm_rows), "passed /", len(rtm_rows))
