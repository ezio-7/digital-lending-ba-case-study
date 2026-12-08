# Stakeholder Analysis & Requirement Elicitation Plan

## 1. Stakeholder register (power / interest)

| Stakeholder | Power | Interest | Strategy | Key concern |
|---|---|---|---|---|
| Head of Digital Lending (Sponsor) | High | High | Manage closely | Disbursal growth, CAC per funded loan |
| Credit / Risk Head | High | Medium | Keep satisfied | Portfolio quality if auto-decisioning expands |
| Compliance Officer | High | Medium | Keep satisfied | RBI DLG, KYC Master Direction, DPDP consent |
| Product Manager – Onboarding | Medium | High | Manage closely | Journey UX, backlog priority |
| Engineering Lead | Medium | High | Manage closely | Vendor integrations, effort |
| Underwriting Ops Lead | Medium | High | Keep informed + involve | Queue SLA, staffing |
| Customer Support Lead | Low | High | Keep informed | Callback load, complaints |
| Data / MIS Analyst | Low | High | Keep informed | Event schema, dashboard |
| DSA Partners | Low | Medium | Monitor | Assisted-journey usability |

## 2. RACI

| Activity | BA | PM | Sponsor | Credit | Compliance | Eng | Ops |
|---|---|---|---|---|---|---|---|
| Funnel analysis & findings | **R/A** | C | I | C | – | C | C |
| BRD | **R** | C | **A** | C | C | C | C |
| AS-IS / TO-BE process maps | **R** | **A** | I | C | C | C | C |
| Auto-decision rule change (FR-08) | C | C | I | **A/R** | C | R | I |
| User stories & acceptance criteria | **R** | **A** | – | C | C | C | C |
| UAT planning & execution | **R** | A | I | C | C | C | R |
| Go-live sign-off | C | R | **A** | C | C | C | C |

R = Responsible · A = Accountable · C = Consulted · I = Informed

## 3. Elicitation techniques used

| Technique | With whom | Purpose | Output |
|---|---|---|---|
| Data analysis (SQL) | Data team | Quantify where and why applications drop | Funnel + root-cause evidence (Q1–Q19) |
| Stakeholder interviews (8 × 45 min) | Sponsor, Credit, Compliance, Ops, Support, Eng, PM | Goals, constraints, pain points | Interview notes → business requirements |
| Process walkthrough / shadowing | Underwriting team, DSA agent | Observe the real AS-IS workflow | AS-IS map, manual-review bottlenecks |
| Customer call-log & complaint review (200 tickets) | Support | Voice of the customer | Top pain-point themes |
| Workshop (2 × 2 h) | PM, Eng, Credit, Ops | Co-design TO-BE, prioritise via MoSCoW | TO-BE map, prioritised backlog |
| Document analysis | Compliance | Regulatory constraints | NFRs and business rules |

## 4. Interview guide (sample questions)

**Sponsor:** Which outcome matters most this year: volume, speed or cost per funded loan? What would make this project a failure?
**Credit:** Which segments go to manual review today, and why? What evidence would you need to automate the 650–699 band?
**Compliance:** Which journey changes need regulatory review? What are the consent rules for soft pulls, AA and WhatsApp nudges?
**Underwriting Ops:** Walk me through a manual case end to end. Where do cases wait? What happens on weekends?
**Support:** What are the top 5 reasons customers call during onboarding?
**Engineering:** Which vendor APIs give failure reason codes today? What is the effort to switch the default KYC and income method?

## 5. Synthesised voice of customer (from support-ticket review)

| Theme | Share of onboarding tickets | Representative paraphrase |
|---|---|---|
| "Where is my application?" during review | 31% | Customer submitted two days ago and has heard nothing |
| Bank statement upload errors | 22% | Customer's bank PDF has a password and the upload keeps failing |
| KYC / Aadhaar OTP issues | 18% | OTP goes to an old number linked to Aadhaar |
| Offer lower than expected | 14% | Customer asked for ₹3 L and was offered ₹1.5 L without explanation |
| Video KYC wait / unavailable | 9% | Customer tried at night and no agent was available |
| Other | 6% | — |

Theme shares are illustrative: they are synthesised to match the quantitative findings and are not taken from real tickets.
