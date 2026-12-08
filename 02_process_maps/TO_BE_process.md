# TO-BE Process: Optimised Digital Loan Onboarding

Green nodes are new or changed steps. Requirement IDs (FR-xx) trace to the BRD and RTM.

```mermaid
flowchart TD
    classDef new fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef ok fill:#e8f4ea,stroke:#2e7d32,color:#1b5e20
    classDef end1 fill:#eeeeee,stroke:#666,color:#333

    B1([Start application]) --> B2[Mobile OTP<br/>auto-read + WhatsApp/voice fallback<br/>FR-14]:::new
    B2 --> B3[Pre-filled 12-field profile<br/>PAN/bureau/DigiLocker prefill<br/>FR-13]:::new
    B3 --> B4[Indicative eligibility range<br/>soft pull, consented<br/>FR-11]:::new
    B4 --> B5{DigiLocker KYC<br/>default · FR-01}:::new
    B5 -- Pass --> B8
    B5 -- Fail --> B6{Aadhaar OTP eKYC<br/>auto-offered · FR-02}:::new
    B6 -- Pass --> B8
    B6 -- Fail --> B7[Video KYC if agent online<br/>else book slot · FR-04<br/>Doc upload with quality check · FR-03]:::new
    B7 --> B8{Account Aggregator<br/>default if bank on AA · FR-06}:::new
    B8 -- Bank not on AA --> B9[Smart PDF upload<br/>password field + 6-month check<br/>FR-07]:::new
    B8 -- Consent OK --> B10
    B9 --> B10{Decision engine<br/>expanded auto rules · FR-08}:::new
    B10 -- Auto ~75% --> B12{Decision}
    B10 -- Manual ~25% --> B11[SLA queue 24h<br/>escalate at 18h · weekend roster<br/>FR-09]:::new
    B11 --> B12
    B11 -. live tracker + notifications FR-10 .-> B11
    B12 -- Rejected --> R([Rejected with reason<br/>+ re-apply guidance]):::end1
    B12 -- Approved --> B13[Flexible offer<br/>amount/tenure slider, reason shown<br/>FR-12]:::new
    B13 --> B14[UPI Autopay default<br/>live eNACH bank status · FR-15]:::new
    B14 --> B15[KFS + e-Sign] --> B16([Disbursed<br/>target ≥ 31%]):::ok

    subgraph REC[Recovery layer, active at every stage]
        N1[Save & resume 30 days · FR-05]:::new
        N2[Nudges at 1h / 24h / 72h · FR-16]:::new
        N3[Request callback → assisted queue · FR-17]:::new
        N4[Stage events + reason codes → Power BI · FR-18/19]:::new
    end
```

## Gap analysis (AS-IS → TO-BE)

| Area | AS-IS | TO-BE | Gap closed by | KPI impact |
|---|---|---|---|---|
| OTP | SMS only | Auto-read, resend after 30 s, WhatsApp/voice fallback | FR-14 | Completion ↑ |
| Profile | 28 manual fields | 12 fields, pre-filled | FR-13 | Completion ↑ (mobile web 72.7% → 85%) |
| Expectation setting | Amount first seen at offer | Indicative range before KYC | FR-11 | Offer acceptance ↑, rejection ↓ |
| KYC | 4 equal options, no fallback | Ordered by reliability, automatic fallback, Video KYC only when agents are online | FR-01–04 | First-attempt pass 73.9% → 85% |
| Income | PDF default | AA default; smarter PDF upload | FR-06–07 | Income-step success 80.1% → 90% |
| Underwriting | 53% manual, no SLA | ~25% manual, 24 h SLA, weekend roster | FR-08–09 | Avg TAT 41.3 h → < 20 h; walk-away ↓ 60% |
| Communication | Silent wait | Live tracker + notifications | FR-10 | "Where is my app?" tickets ↓ |
| Offer | Take it or leave it | Adjustable with explanation | FR-12 | Acceptance 77.7% → 85% |
| Mandate | NB eNACH default | UPI Autopay default | FR-15 | Mandate success 92.5% → 96% |
| Recovery | None | Save and resume, nudges, callback | FR-05, 16, 17 | Abandonment 59.8% → ≤ 48% |
| MIS | Monthly static report | Daily funnel dashboard with alerts | FR-18–19 | Faster course-correction |
