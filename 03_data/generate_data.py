"""
Synthetic data generator for the Digital Lending Onboarding case study.

Simulates 30,000 loan applications (Jan-Jun 2026) moving through a 9-stage
digital onboarding journey, with realistic friction points baked in:
KYC failures, bank-statement upload issues, manual-underwriting delays,
down-sized offers and e-mandate failures.

Outputs: CSVs in ./raw and a SQLite database ./lending.db
Run:     python3 generate_data.py
"""
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_APPS = 30_000
START = datetime(2026, 1, 1)
END = datetime(2026, 6, 30, 23, 59)
OUT = Path(__file__).parent
RAW = OUT / "raw"
RAW.mkdir(exist_ok=True)

rng = np.random.default_rng(SEED)

STAGES = [
    (1, "Application Started"),
    (2, "Mobile OTP Verified"),
    (3, "Profile Completed"),
    (4, "KYC Verified"),
    (5, "Income Verified"),
    (6, "Credit Approved"),
    (7, "Offer Accepted"),
    (8, "Agreement & e-Mandate Signed"),
    (9, "Loan Disbursed"),
]


def pick(options, probs):
    return options[rng.choice(len(options), p=probs)]


def rand_created_at():
    """Weekday-heavy, with lunch and late-evening peaks."""
    while True:
        day = START + timedelta(days=int(rng.integers(0, (END - START).days + 1)))
        if day.weekday() >= 5 and rng.random() < 0.35:
            continue
        hour = int(rng.choice(24, p=HOUR_WEIGHTS))
        return day + timedelta(hours=hour, minutes=int(rng.integers(0, 60)))


_h = np.array([1, 1, 0.5, 0.3, 0.3, 0.5, 1.5, 3, 4, 5, 6, 7, 8, 7, 6, 5.5, 5, 5, 5.5, 6.5, 8, 8.5, 6, 3])
HOUR_WEIGHTS = _h / _h.sum()


def score_band(score):
    if score is None:
        return "New to Credit"
    if score < 650:
        return "<650"
    if score < 700:
        return "650-699"
    if score < 750:
        return "700-749"
    return "750+"


customers, apps, events, kyc_rows, income_rows, credit_rows, mandate_rows = [], [], [], [], [], [], []
kyc_id = 0

for i in range(1, N_APPS + 1):
    app_id = f"APP{i:06d}"
    cust_id = f"CUS{i:06d}"

    # ---------- customer + application attributes ----------
    channel = pick(["Mobile App", "Web", "Partner/DSA", "Referral"], [0.48, 0.27, 0.15, 0.10])
    if channel == "Mobile App":
        device = pick(["Android", "iOS"], [0.8, 0.2])
    elif channel == "Web":
        device = pick(["Desktop", "Mobile Web"], [0.55, 0.45])
    elif channel == "Partner/DSA":
        device = "Assisted (Agent Tablet)"
    else:
        device = pick(["Android", "iOS", "Mobile Web"], [0.6, 0.2, 0.2])

    product = pick(["Personal Loan", "Consumer Durable Loan", "Small Business Loan"], [0.62, 0.23, 0.15])
    employment = "Self-employed" if (product == "Small Business Loan" and rng.random() < 0.9) else pick(
        ["Salaried", "Self-employed"], [0.72, 0.28])
    city_tier = pick(["Tier 1", "Tier 2", "Tier 3"], [0.42, 0.35, 0.23])
    age = int(np.clip(rng.normal(32, 7), 21, 58))
    income = int(np.clip(rng.lognormal(10.75, 0.45), 15000, 400000) // 500 * 500)
    ntc = rng.random() < (0.12 if city_tier != "Tier 3" else 0.2)
    score = None if ntc else int(np.clip(rng.normal(718, 58), 450, 890))

    if product == "Personal Loan":
        requested = int(np.clip(rng.lognormal(12.2, 0.6), 25000, 1500000) // 5000 * 5000)
    elif product == "Consumer Durable Loan":
        requested = int(np.clip(rng.lognormal(10.8, 0.45), 8000, 250000) // 1000 * 1000)
    else:
        requested = int(np.clip(rng.lognormal(12.9, 0.55), 100000, 3000000) // 10000 * 10000)

    created = rand_created_at()
    t = created
    customers.append(dict(customer_id=cust_id, age=age, city_tier=city_tier, employment_type=employment,
                          monthly_income=income, credit_score=score, credit_score_band=score_band(score)))

    status, drop_stage, drop_reason = None, None, None
    reached = 1
    events.append(dict(application_id=app_id, stage_seq=1, stage_name=STAGES[0][1], event_ts=t, stage_status="Completed"))

    def complete(seq, ts):
        events.append(dict(application_id=app_id, stage_seq=seq, stage_name=STAGES[seq - 1][1], event_ts=ts,
                           stage_status="Completed"))

    def fail(seq, reason, terminal="Abandoned", ts=None):
        return terminal, STAGES[seq - 1][1], reason

    decision = decision_path = rejection_reason = None
    offer_amount = disbursed_amount = None
    decision_ts = disbursed_ts = None
    tat_hours = None

    # ---------- Stage 2: OTP ----------
    p = 0.94 if channel != "Web" else 0.90
    if rng.random() > p:
        status, drop_stage, drop_reason = fail(2, pick(["OTP not received", "Exited at sign-up"], [0.55, 0.45]))
    else:
        t += timedelta(minutes=float(rng.uniform(0.5, 3)))
        complete(2, t); reached = 2

    # ---------- Stage 3: Profile ----------
    if status is None:
        p = {"Mobile Web": 0.80, "Desktop": 0.87, "Assisted (Agent Tablet)": 0.97}.get(device, 0.89)
        if rng.random() > p:
            status, drop_stage, drop_reason = fail(3, pick(
                ["Form too long / exited", "Employer not found in list", "Session timeout"], [0.55, 0.25, 0.20]))
        else:
            t += timedelta(minutes=float(rng.uniform(4, 16)))
            complete(3, t); reached = 3

    # ---------- Stage 4: KYC (up to 3 attempts) ----------
    if status is None:
        if channel == "Partner/DSA":
            method_probs = [0.45, 0.15, 0.05, 0.35]
        elif device in ("Desktop",):
            method_probs = [0.40, 0.20, 0.12, 0.28]
        else:
            method_probs = [0.56, 0.20, 0.10, 0.14]
        methods = ["Aadhaar OTP eKYC", "DigiLocker", "Video KYC", "Manual Document Upload"]
        method = pick(methods, method_probs)
        verified = False
        for attempt in range(1, 4):
            kyc_id += 1
            business_hours = 9 <= t.hour < 19 and t.weekday() < 6
            if method == "Aadhaar OTP eKYC":
                ok = rng.random() < 0.79
                reason = None if ok else pick(["Aadhaar not linked to mobile", "OTP timeout", "PAN-Aadhaar name mismatch"],
                                              [0.46, 0.30, 0.24])
                dur = rng.uniform(2, 6)
            elif method == "DigiLocker":
                ok = rng.random() < 0.87
                reason = None if ok else pick(["DigiLocker consent declined", "PAN-Aadhaar name mismatch"], [0.6, 0.4])
                dur = rng.uniform(2, 5)
            elif method == "Video KYC":
                ok = rng.random() < (0.78 if business_hours else 0.30)
                reason = None if ok else ("Agent unavailable (outside business hours)" if not business_hours else
                                          pick(["Long queue wait - customer left", "Poor video/network quality"], [0.6, 0.4]))
                dur = rng.uniform(8, 35) if business_hours else rng.uniform(1, 5)
            else:
                ok = rng.random() < 0.57
                reason = None if ok else pick(["Blurry / unreadable document", "Document mismatch", "Unsupported file format"],
                                              [0.52, 0.28, 0.20])
                dur = rng.uniform(5, 14)
            kyc_rows.append(dict(kyc_attempt_id=kyc_id, application_id=app_id, attempt_no=attempt, kyc_method=method,
                                 attempt_ts=t, result="Success" if ok else "Failed", failure_reason=reason,
                                 duration_mins=round(float(dur), 1)))
            t += timedelta(minutes=float(dur))
            if ok:
                verified = True
                break
            if attempt == 3 or rng.random() > 0.55:
                break
            if method in ("Video KYC", "Manual Document Upload", "Aadhaar OTP eKYC") and rng.random() < 0.45:
                method = pick(["Aadhaar OTP eKYC", "DigiLocker"], [0.5, 0.5])
            t += timedelta(minutes=float(rng.uniform(1, 30)))
        if verified:
            complete(4, t); reached = 4
        elif attempt == 3:
            status, drop_stage, drop_reason = "Rejected", STAGES[3][1], "KYC failed after 3 attempts"
        else:
            status, drop_stage, drop_reason = "Abandoned", STAGES[3][1], kyc_rows[-1]["failure_reason"]

    # ---------- Stage 5: Income verification ----------
    if status is None:
        inc_method = pick(["Account Aggregator", "PDF Statement Upload", "Net Banking Login"], [0.28, 0.52, 0.20])
        base = {"Account Aggregator": 0.93, "PDF Statement Upload": 0.66, "Net Banking Login": 0.78}[inc_method]
        if employment == "Self-employed":
            base -= 0.07
        attempts, ok = 1, rng.random() < base
        reason = None
        if not ok:
            reason = {
                "Account Aggregator": pick(["Bank not on AA network", "Consent timeout"], [0.6, 0.4]),
                "PDF Statement Upload": pick(["Password-protected PDF", "Statement < 6 months", "Unreadable / scanned PDF"],
                                             [0.45, 0.33, 0.22]),
                "Net Banking Login": pick(["Bank not supported", "Login / captcha failure"], [0.5, 0.5]),
            }[inc_method]
            if rng.random() < 0.38:
                attempts = 2
                ok = rng.random() < 0.72
        # some users leave and come back later
        t += timedelta(minutes=float(rng.uniform(3, 15))) if rng.random() < 0.8 else timedelta(hours=float(rng.uniform(2, 72)))
        income_rows.append(dict(application_id=app_id, method=inc_method, attempts=attempts,
                                result="Success" if ok else "Failed", failure_reason=None if ok else reason, verified_ts=t if ok else None))
        if ok:
            complete(5, t); reached = 5
        else:
            status, drop_stage, drop_reason = "Abandoned", STAGES[4][1], reason

    # ---------- Stage 6: Credit decision ----------
    if status is None:
        manual = (score is None or (650 <= score < 700) or requested > 500000 or employment == "Self-employed")
        manual = manual and rng.random() < 0.85
        decision_path = "Manual Underwriting" if manual else "Auto Decision"
        if manual:
            tat_hours = float(np.clip(rng.lognormal(3.3, 0.6), 4, 160))
            if t.weekday() >= 4 and t.hour >= 15:  # Fri-evening / weekend submissions wait for Monday
                tat_hours += 48
        else:
            tat_hours = float(rng.uniform(0.02, 0.4))
        if score is None:
            p_rej = 0.42
        elif score < 650:
            p_rej = 0.74
        elif score < 700:
            p_rej = 0.38
        elif score < 750:
            p_rej = 0.17
        else:
            p_rej = 0.07
        if income * 18 < requested:
            p_rej += 0.12
        # customer walks away while waiting (takes a competitor offer)
        p_walk = min(0.05 + 0.0045 * tat_hours, 0.55) if manual else 0.01
        if rng.random() < p_walk:
            t_walk = t + timedelta(hours=tat_hours * float(rng.uniform(0.3, 1.0)))
            status, drop_stage, drop_reason = "Abandoned", STAGES[5][1], "Withdrew during underwriting wait"
            # underwriter picks the case up at tat_hours and finds the customer has withdrawn
            credit_rows.append(dict(application_id=app_id, decision_path=decision_path, decision="Withdrawn",
                                    rejection_reason=None, submitted_ts=t, decision_ts=t + timedelta(hours=tat_hours),
                                    tat_hours=round(tat_hours, 2), requested_amount=requested, offer_amount=None))
            t = t_walk
        else:
            decision_ts = t + timedelta(hours=tat_hours)
            if rng.random() < min(p_rej, 0.95):
                rejection_reason = pick(["Low bureau score", "High FOIR / existing obligations",
                                         "Insufficient income", "Policy - negative pincode", "Thin file / no history"],
                                        [0.34, 0.26, 0.18, 0.08, 0.14] if score else [0.0, 0.2, 0.25, 0.1, 0.45])
                decision = "Rejected"
                status, drop_stage, drop_reason = "Rejected", STAGES[5][1], rejection_reason
            else:
                decision = "Approved"
                if score is not None and score >= 750:
                    factor = 1.0 if rng.random() < 0.85 else rng.uniform(0.75, 0.95)
                elif score is not None and score >= 700:
                    factor = 1.0 if rng.random() < 0.6 else rng.uniform(0.6, 0.95)
                else:
                    factor = rng.uniform(0.4, 0.9)
                offer_amount = int(requested * factor // 1000 * 1000)
            credit_rows.append(dict(application_id=app_id, decision_path=decision_path, decision=decision,
                                    rejection_reason=rejection_reason, submitted_ts=t, decision_ts=decision_ts,
                                    tat_hours=round(tat_hours, 2), requested_amount=requested, offer_amount=offer_amount))
            t = decision_ts
            if decision == "Approved":
                complete(6, t); reached = 6

    # ---------- Stage 7: Offer acceptance ----------
    if status is None:
        ratio = offer_amount / requested
        p = 0.91 if ratio >= 0.9 else (0.78 if ratio >= 0.7 else 0.52)
        if tat_hours > 48:
            p -= 0.10
        if rng.random() > p:
            status, drop_stage, drop_reason = "Abandoned", STAGES[6][1], (
                "Offer amount lower than requested" if ratio < 0.9 else pick(["Interest rate too high", "No response to offer"], [0.55, 0.45]))
        else:
            t += timedelta(hours=float(rng.exponential(6)))
            complete(7, t); reached = 7

    # ---------- Stage 8: e-Sign + e-Mandate ----------
    if status is None:
        m = pick(["UPI Autopay", "Net Banking eNACH", "Debit Card eNACH"], [0.33, 0.47, 0.20])
        base = {"UPI Autopay": 0.94, "Net Banking eNACH": 0.79, "Debit Card eNACH": 0.86}[m]
        ok, attempts = rng.random() < base, 1
        reason = None
        if not ok:
            reason = {"UPI Autopay": "UPI app mandate limit", "Net Banking eNACH": pick(["Bank not live on eNACH", "Session timeout at bank page"], [0.5, 0.5]),
                      "Debit Card eNACH": "Card not enabled for e-mandate"}[m]
            if rng.random() < 0.6:
                attempts = 2
                ok = rng.random() < 0.82
        mandate_rows.append(dict(application_id=app_id, mandate_type=m, attempts=attempts,
                                 result="Success" if ok else "Failed", failure_reason=None if ok else reason))
        t += timedelta(minutes=float(rng.uniform(5, 40)))
        if ok:
            complete(8, t); reached = 8
        else:
            status, drop_stage, drop_reason = "Abandoned", STAGES[7][1], reason

    # ---------- Stage 9: Disbursal ----------
    if status is None:
        if rng.random() < 0.985:
            t += timedelta(hours=float(rng.uniform(1, 26)))
            disbursed_ts, disbursed_amount = t, offer_amount
            complete(9, t); reached = 9
            status = "Disbursed"
        else:
            status, drop_stage, drop_reason = "Failed", STAGES[8][1], "Bank account validation (penny-drop) failed"

    if status in ("Abandoned", "Rejected", "Failed") and drop_stage:
        seq = next(s for s, n in STAGES if n == drop_stage)
        events.append(dict(application_id=app_id, stage_seq=seq, stage_name=drop_stage, event_ts=t,
                           stage_status="Rejected" if status == "Rejected" else "Dropped"))

    apps.append(dict(application_id=app_id, customer_id=cust_id, created_ts=created, channel=channel, device=device,
                     product=product, requested_amount=requested, final_status=status, last_stage_completed=STAGES[reached - 1][1],
                     last_stage_seq=reached, drop_stage=drop_stage, drop_reason=drop_reason,
                     approved_amount=offer_amount, disbursed_amount=disbursed_amount, disbursed_ts=disbursed_ts,
                     last_activity_ts=t))

tables = {
    "customers": pd.DataFrame(customers),
    "applications": pd.DataFrame(apps),
    "application_stage_events": pd.DataFrame(events),
    "kyc_attempts": pd.DataFrame(kyc_rows),
    "income_verification": pd.DataFrame(income_rows),
    "credit_decisions": pd.DataFrame(credit_rows),
    "emandate_setup": pd.DataFrame(mandate_rows),
}
tables["application_stage_events"].insert(0, "event_id", range(1, len(tables["application_stage_events"]) + 1))

db_path = OUT / "lending.db"
db_path.unlink(missing_ok=True)
con = sqlite3.connect(db_path)
con.executescript((OUT / "schema.sql").read_text())
for name, df in tables.items():
    for c in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[c]) or c.endswith("_ts"):
            df[c] = pd.to_datetime(df[c]).dt.strftime("%Y-%m-%d %H:%M:%S")
    df.to_csv(RAW / f"{name}.csv", index=False)
    df.to_sql(name, con, if_exists="append", index=False)
con.commit()
con.close()

for name, df in tables.items():
    print(f"{name:28s} {len(df):>8,} rows")
print(tables["applications"]["final_status"].value_counts())
