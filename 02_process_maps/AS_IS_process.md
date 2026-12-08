# AS-IS Process: Digital Loan Onboarding (H1-2026)

Swimlanes: **Customer · LendFlow App · Vendors (KYC/AA/Bureau/NPCI) · Underwriting Ops · Finance**.
Red nodes are pain points, annotated with evidence from the SQL analysis.

```mermaid
flowchart TD
    classDef pain fill:#fde2e1,stroke:#c0392b,color:#7b241c
    classDef ok fill:#e8f4ea,stroke:#2e7d32,color:#1b5e20
    classDef end1 fill:#eeeeee,stroke:#666,color:#333

    subgraph C[Customer]
        A1([Start application]) --> A2[Enter mobile number]
        A4[Fill 28-field profile form]
        A6[Choose KYC method<br/>from 4 equal options]
        A9[Upload PDF bank statement<br/>default option]
        A14[View offer]
        A16[e-Sign + set up e-Mandate]
    end

    subgraph S[LendFlow App]
        A3{OTP verified?}
        A5{Form submitted?}
        A10{Statement parsed?}
        A12{Rule engine:<br/>NTC / self-employed / 650-699<br/>/ amount > 5L?}
        A17[Disburse to bank account]
    end

    subgraph V[Vendors]
        A7{KYC passed?}
        A11[Bureau pull]
    end

    subgraph U[Underwriting Ops]
        A13[Manual review queue<br/>no SLA, no weekend roster]
    end

    A2 --> A3
    A3 -- No 6.9% --> X1([Abandoned]):::end1
    A3 -- Yes --> A4 --> A5
    A5 -- No 11.3% --> X2([Abandoned]):::end1
    A5 -- Yes --> A6 --> A7
    A7 -- Fail --> A8[Retry or quit<br/>no auto-fallback]:::pain
    A8 -- quit --> X3([Abandoned / KYC rejected]):::end1
    A8 -- retry --> A7
    A7 -- Pass --> A9 --> A10
    A10 -- "No: 19.9% lost<br/>(PDF fails 26.8%)" --> X4([Abandoned]):::end1
    A10 -- Yes --> A11 --> A12
    A12 -- Auto 47% --> A15{Approved?}
    A12 -- Manual 53% --> A13 --> A15
    A13 -. avg 41h wait<br/>22.9% withdraw .-> X5([Withdrawn]):::end1
    A15 -- Rejected --> X6([Rejected]):::end1
    A15 -- Approved --> A14
    A14 -- "Offer < 70% of ask:<br/>50% decline" --> X7([Abandoned]):::end1
    A14 -- Accept --> A16
    A16 -- "NB eNACH fails 11%" --> X8([Abandoned]):::end1
    A16 -- OK --> A17 --> Z([Loan disbursed 25.4%]):::ok

    class A4,A6,A9,A13,A14 pain
```

## Pain-point register

| # | Step | Pain point | Evidence | Owner |
|---|---|---|---|---|
| P1 | Mobile OTP | OTP not received; no fallback channel | 1,174 apps lost to "OTP not received" | Eng |
| P2 | Profile | 28 fields, manual entry, rigid employer list | 1,808 "form too long"; mobile web 72.7% completion vs 91.4% assisted | Product |
| P3 | KYC | All 4 methods shown as equal options; weakest methods picked; no fallback | Manual upload 55.5% and Video KYC 53.8% first pass, vs DigiLocker 87.1% | Product / Eng |
| P4 | KYC | Video KYC offered when no agent is online | 28.6% pass off-hours vs 77.8% in business hours | Ops |
| P5 | Income | PDF upload is the default; password-protected and short statements rejected after upload | PDF 73.2% success vs AA 92.2%; 4,242 apps lost | Product / Eng |
| P6 | Underwriting | 53% go to manual review; no SLA; weekend backlog; no status updates | Avg TAT 41.3 h; walk-away rises from 13.4% to 44.3% with wait | Credit / Ops |
| P7 | Offer | Offer shown with no explanation or adjustment options | < 70% of ask → 49.6% acceptance | Credit / Product |
| P8 | e-Mandate | Net Banking eNACH is the default; no live bank-status check | 88.9% success vs 96.9% UPI Autopay | Eng |
| P9 | Overall | No save and resume, no nudges, no funnel MIS | 59.8% abandonment; drop-off only visible in monthly reports | BA / Data |
