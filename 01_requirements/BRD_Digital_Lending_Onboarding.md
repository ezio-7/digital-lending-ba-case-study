---
title: "Business Requirements Document — Digital Lending Onboarding Optimisation"
subtitle: "LendFlow Finance (fictional digital NBFC) · Case study"
---

# Business Requirements Document (BRD)
## Digital Lending Onboarding: Application Drop-off & Process Improvement

| Item | Detail |
|---|---|
| Organisation | LendFlow Finance, a fictional RBI-registered digital NBFC (case study) |
| Document owner | Business Analyst, Digital Lending |
| Version | 1.0 (baselined after stakeholder review) |
| Analysis period | 01-Jan-2026 to 30-Jun-2026 (30,000 applications) |
| Products in scope | Personal Loan, Consumer Durable Loan, Small Business Loan |
| Related artefacts | AS-IS / TO-BE process maps · SQL funnel analysis · Power BI dashboard · User stories · UAT & RTM workbook |

> **Note:** LendFlow is a fictional company. The dataset is synthetic but modelled on how Indian digital-lending journeys typically work (eKYC, Account Aggregator, eNACH). Every figure below comes from the SQL analysis in `04_sql_analysis/`.

---

## 1. Executive summary

LendFlow receives about 5,000 loan applications a month, but **only 25.4% end in a disbursed loan**. **59.8% are abandoned** before a credit decision or before disbursal. A funnel analysis of 30,000 applications shows that most of the lost volume comes from **three fixable process problems, not credit risk**:

1. **Income verification (19% of all lost applications).** 52% of customers upload PDF bank statements, which succeed only 73.2% of the time. Account Aggregator succeeds 92.2% of the time but is not the default.
2. **Waiting for manual underwriting (2,146 walk-aways).** 52.8% of applications go to manual review, with an average turnaround of 41.3 h. The walk-away rate rises from **13.4% (<24 h) to 44.3% (72 h+)**.
3. **KYC friction.** First-attempt KYC pass rate is 73.9%. Video KYC passes only **28.6% outside business hours** and manual document upload only 55.5%, while DigiLocker passes 87.1%.

The proposed TO-BE journey targets an **increase in start-to-disbursal conversion from 25.4% to 31%**. That is about 1,675 additional loans, worth **₹32 Cr in disbursals per half-year** at the current average ticket size, with no change to credit risk appetite.

---

## 2. Background & problem statement

**Background.** LendFlow sources applications through its mobile app, its website, partner DSAs and customer referrals. The journey has nine stages:

`Start → Mobile OTP → Profile → KYC → Income verification → Credit decision → Offer acceptance → e-Sign & e-Mandate → Disbursal`

**Problem statement.**
> *Customers who start a loan application on LendFlow's digital channels abandon it before approval or disbursal at a high rate (59.8%). It takes an average of 41.8 hours from start to disbursal, and 106.6 hours at P90 for manually reviewed cases. This lowers disbursal volume, raises customer acquisition cost per funded loan, and hurts customer experience.*

**Business impact.**
- Marketing spend is paid for 30,000 starts, but only 7,634 loans are funded.
- 2,146 customers with fundable profiles withdrew while waiting for underwriting, most likely to a competitor.
- Operations handles avoidable manual work: manual KYC review, unreadable PDFs and repeated callbacks.

---

## 3. Business objectives & success metrics

| # | Objective | KPI (definition in §13) | Baseline (H1-2026) | Target (2 quarters post go-live) |
|---|---|---|---|---|
| O1 | Get more customers to submit a complete application | Application completion rate | **57.0%** | **68%** |
| O2 | Make identity verification first-time-right | KYC verification success rate (first attempt) | 86.2% (73.9%) | 93% (85%) |
| O3 | Reduce avoidable rejections through better pre-qualification | Application rejection rate | 24.4% | ≤ 22% |
| O4 | Disburse faster | Average processing time, start → disbursal | 41.8 h | ≤ 24 h |
| O5 | Stop silent drop-off | Application abandonment rate | **59.8%** | **≤ 48%** |
| O6 | Convert approvals into disbursals | Loan approval rate / Disbursal rate of approved | 72.1% / 70.8% | 75% / 80% |
| — | **North-star metric** | Start → disbursal conversion | **25.4%** | **≥ 31%** |

---

## 4. Scope

**In scope**
- The customer journey from application start to disbursal on the mobile app, web and partner-assisted channels
- KYC method orchestration, income verification, the manual underwriting workflow and its SLA, offer presentation, e-mandate setup
- Abandonment re-engagement (SMS, WhatsApp, push) and assisted-journey handoff
- Funnel event tracking and the management dashboard (Power BI)

**Out of scope**
- Changes to credit policy or risk appetite (cut-offs stay as they are; only the decision *path* changes)
- Collections, servicing and loan-management system changes
- Pricing and interest-rate strategy
- Marketing and acquisition campaign optimisation

---

## 5. Stakeholders

Full register, RACI and elicitation plan: [`stakeholder_analysis_and_elicitation.md`](stakeholder_analysis_and_elicitation.md).

| Stakeholder | Interest | Role in project |
|---|---|---|
| Head of Digital Lending (Sponsor) | Disbursal growth, CAC | Approves scope and budget, signs off BRD |
| Product Manager – Onboarding | Journey UX, conversion | Owns the backlog, prioritises stories |
| Credit / Risk Head | Portfolio quality | Approves auto-decision rule changes |
| Compliance Officer | RBI Digital Lending Guidelines, KYC Master Direction, DPDP Act | Approves consent, KYC and communication changes |
| Operations – Underwriting Lead | Queue, SLA, staffing | Defines the SLA workflow and roster |
| Engineering Lead | Feasibility, integrations | Estimates and builds; owns vendor APIs |
| Customer Support Lead | Complaint volume | Assisted-journey and callback process |
| Data / MIS team | Data availability | Event tracking and dashboard |
| Partners / DSAs | Assisted conversions | UAT participants for the assisted journey |

---

## 6. AS-IS process & key findings

The detailed AS-IS map is in `02_process_maps/AS_IS_process.md`. The findings below come from SQL queries Q1–Q19.

### 6.1 Funnel

| Stage | Reached | Step conversion | Cumulative | Lost at step |
|---|---:|---:|---:|---:|
| Application started | 30,000 | – | 100.0% | – |
| Mobile OTP verified | 27,924 | 93.1% | 93.1% | 2,076 |
| Profile completed | 24,755 | 88.7% | 82.5% | 3,169 |
| KYC verified | 21,348 | 86.2% | 71.2% | 3,407 |
| Income verified (= application complete) | 17,106 | 80.1% | 57.0% | 4,242 |
| Credit approved | 10,782 | 63.0% | 35.9% | 6,324 (4,178 rejected · 2,146 withdrew) |
| Offer accepted | 8,383 | 77.7% | 27.9% | 2,399 |
| e-Sign & e-Mandate | 7,756 | 92.5% | 25.9% | 627 |
| Disbursed | 7,634 | 98.4% | **25.4%** | 122 |

### 6.2 Findings

| # | Finding | Evidence |
|---|---|---|
| F1 | **Income verification is the largest controllable leak.** PDF upload is the default and most used method, and also the least reliable. | PDF: 52.0% of users, 73.2% success. Account Aggregator: 27.8% of users, 92.2% success. Top PDF failures: password-protected file (30.7% of income failures), statement shorter than 6 months (24.2%). |
| F2 | **Long manual underwriting queues push approved-quality customers to competitors.** | 52.8% of applications go to manual review, with an average TAT of 41.3 h against 0.2 h for auto decisions. Walk-away rate: 13.4% at <24 h, 19.7% at 24–48 h, 29.3% at 48–72 h, 44.3% at 72 h+. |
| F3 | **KYC method mix is suboptimal.** Weaker methods are offered too early, and Video KYC is offered when no agents are online. | First-attempt pass: DigiLocker 87.1%, Aadhaar OTP 79.5%, Manual upload 55.5%, Video KYC 53.8%. Video KYC passes 77.8% in business hours and 28.6% off-hours. "Aadhaar not linked to mobile" is the top failure reason (18.0% of KYC failures). |
| F4 | **Offers below what customers asked for are rejected.** | Offer ≥ 90% of requested amount: 90.4% accepted. Offer < 70% of requested: 49.6% accepted. 1,856 applications were lost to "offer amount lower than requested". |
| F5 | **The profile form is too long, especially on mobile web.** | "Form too long / exited" accounts for 1,808 losses. Profile completion is 72.7% on mobile web against 91.4% in agent-assisted journeys. |
| F6 | **Some e-mandate methods underperform.** | Net Banking eNACH succeeds 88.9% of the time and UPI Autopay 96.9%, yet Net Banking eNACH is 46.6% of the mix. |
| F7 | **Self-employed customers are under-served.** | Completion 54.7–55.6% and disbursal 20.4–21.8%, compared with 57.8–58.6% and 27.3–28.3% for salaried customers. |
| F8 | **Journey times vary widely.** | Median start-to-disbursal is 23.1 h for auto decisions and 56.6 h for manual. P90 for manual is 106.6 h. |

---

## 7. Root cause analysis

**5-Whys, primary problem: "Customers abandon after starting an application"**

1. *Why do they abandon?* They hit a step they cannot finish (KYC, statement upload) or a wait they won't tolerate (underwriting).
2. *Why can't they finish it?* The journey defaults to the methods that fail most (PDF upload, manual KYC upload) and has no automatic fallback.
3. *Why are they waiting?* More than half of applications need manual review, there is no SLA, and nobody is rostered at weekends.
4. *Why does so much go to manual review?* The rule engine sends all new-to-credit customers, all self-employed customers and the 650–699 score band to manual review, even when Account Aggregator cash-flow data could support an automated decision.
5. *Why wasn't this caught?* There is no stage-level event tracking or funnel MIS. Operations sees queue length but not customer drop-off.

**Fishbone summary**

| Category | Root causes |
|---|---|
| Process | No manual-review SLA; no weekend roster; no save-and-resume; no re-engagement |
| Technology | Fragile PDF parsing; no document quality check; Video KYC shown off-hours; no live eNACH bank status |
| Policy | Overly broad manual-referral rules; offer shown with no explanation and no options |
| People | Under-staffed underwriting at peak; agents not alerted to stuck applications |
| Measurement | No funnel events or reason codes; KPIs reviewed monthly, not daily |

---

## 8. Proposed solution (TO-BE summary)

Detailed TO-BE map: `02_process_maps/TO_BE_process.md`.

| Lever | Change | Addresses |
|---|---|---|
| L1. Smart KYC orchestration | DigiLocker first, then Aadhaar OTP, then assisted fallback. Automatically re-route on "mobile not linked". Video KYC only when agents are online; otherwise book a slot. Real-time image quality checks. | F3 |
| L2. Account Aggregator by default | AA is the primary income check (after confirming the customer's bank is on the AA network). PDF upload accepts password-protected files and validates the 6-month period before submit. | F1, F7 |
| L3. Faster underwriting | Extend automated decisions to the 650–699 band and self-employed customers using AA cash-flow rules (Credit-approved). Set a 24 h SLA on the manual queue, escalate at 18 h, roster weekends. | F2, F8 |
| L4. Transparent status | Show a live application tracker, and send proactive notifications at submission, at 12 h and on decision. | F2 |
| L5. Expectation-setting offers | Show an indicative eligibility range after the profile step (soft pull). Let customers adjust amount and tenure within the approved limit, and explain any lower amount. | F4 |
| L6. Lighter form | Pre-fill from PAN, bureau and DigiLocker data. Cut fields from 28 to 12. Make employer search tolerant of spelling. Auto-read OTP, with WhatsApp and voice fallback. | F5 |
| L7. Better mandates | Default to UPI Autopay when the EMI is within the UPI limit. Show which banks are live on eNACH. | F6 |
| L8. Recovery & visibility | Save and resume; stage-specific nudges at 1 h, 24 h and 72 h; callback button; funnel event tracking and Power BI dashboard with alerts. | All |

---

## 9. Business requirements

| ID | Business requirement | Priority | Objective |
|---|---|---|---|
| BR-01 | Raise first-attempt KYC success by routing customers to the most reliable method available to them | Must | O2, O5 |
| BR-02 | Simplify income verification so complete applications are not lost to document problems | Must | O1, O5 |
| BR-03 | Reduce underwriting turnaround and customer walk-away during review | Must | O4, O6 |
| BR-04 | Set loan-amount expectations early and increase offer acceptance | Should | O3, O6 |
| BR-05 | Reduce effort in OTP and profile capture | Should | O1 |
| BR-06 | Increase e-mandate success at the final step | Should | O6 |
| BR-07 | Recover customers who drop off mid-journey | Must | O5 |
| BR-08 | Give the business stage-level visibility of the funnel and KPIs | Must | All |

## 10. Functional requirements

| ID | Functional requirement | Parent BR | MoSCoW |
|---|---|---|---|
| FR-01 | The system shall present KYC methods in the order DigiLocker → Aadhaar OTP eKYC → Video KYC / assisted, and show manual upload only as a last resort. | BR-01 | Must |
| FR-02 | When Aadhaar OTP fails with "mobile not linked" or "OTP timeout", the system shall offer DigiLocker immediately without restarting KYC. | BR-01 | Must |
| FR-03 | The system shall check document images in real time for blur, glare and cropping, and block submission with guidance if the check fails. | BR-01 | Should |
| FR-04 | The system shall show Video KYC only when agents are online, with the estimated wait. Outside agent hours it shall offer slot booking with reminders. | BR-01 | Must |
| FR-05 | The system shall save progress at every stage and let the customer resume from the last completed stage on any device for 30 days. | BR-07 | Must |
| FR-06 | The system shall offer Account Aggregator as the default income-verification method when the customer's bank is on the AA network. | BR-02 | Must |
| FR-07 | The PDF upload shall accept password-protected statements (with a password field) and check before submission that statements cover 6 months. | BR-02 | Must |
| FR-08 | The decision engine shall support Credit-approved automated rules for the 650–699 band and for self-employed applicants with AA cash-flow data. | BR-03 | Must |
| FR-09 | The manual underwriting queue shall show an SLA timer (24 h), sort by age, escalate automatically at 18 h, and support a weekend roster. | BR-03 | Must |
| FR-10 | Customers shall see a real-time status tracker and receive notifications on submission, at 12 h in review, and on decision. | BR-03 | Should |
| FR-11 | After the profile step, the system shall show an indicative eligibility range based on a soft bureau pull with customer consent. | BR-04 | Should |
| FR-12 | The offer screen shall let customers adjust amount and tenure within the approved limit, explain the reason for a lower amount, and allow a re-review request. | BR-04 | Should |
| FR-13 | The profile form shall be pre-filled from PAN, bureau and DigiLocker data, reduced to at most 12 fields, and provide fuzzy employer search with an "Other" option. | BR-05 | Should |
| FR-14 | OTP shall be auto-read on Android, allow resend after 30 s, and fall back to WhatsApp or voice OTP after two failures. | BR-05 | Could |
| FR-15 | The system shall default to UPI Autopay when the EMI is within the UPI mandate limit, and show which banks are live for eNACH. | BR-06 | Should |
| FR-16 | The system shall send stage-specific re-engagement nudges at 1 h, 24 h and 72 h after inactivity, with a resume deep-link, respecting consent and DND preferences. | BR-07 | Must |
| FR-17 | Customers shall be able to request a callback from any stage. Requests shall create a task in the assisted-sales queue with full application context. | BR-07 | Could |
| FR-18 | Every stage entry, completion and failure shall be logged as an event with a standard reason code, timestamp, channel and device. | BR-08 | Must |
| FR-19 | A Power BI funnel dashboard shall refresh daily, drill down by channel, device, product, segment and stage, and alert owners when KPIs breach thresholds. | BR-08 | Must |

## 11. Non-functional requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Performance | Journey screens load in < 2 s (p95). KYC and AA vendor responses complete in < 5 s (p95), with a timeout and fallback after 15 s. |
| NFR-02 | Availability | 99.9% monthly uptime for the onboarding journey. Vendor outages trigger automatic method fallback. |
| NFR-03 | Security & privacy | Aadhaar is masked and stored per UIDAI rules. Consent is captured per DPDP Act 2023. Data is stored in India (RBI data localisation). |
| NFR-04 | Auditability | Every KYC, consent, credit decision and mandate event is immutable and retained for 8 years (RBI). |
| NFR-05 | Usability & accessibility | Available in English, Hindi and 4 regional languages. WCAG 2.1 AA. Usable on 4.7" screens and 3G networks. |
| NFR-06 | Reporting | Dashboard data latency ≤ 24 h. Event-to-warehouse reconciliation ≥ 99.5%. |
| NFR-07 | Regulatory | Key Fact Statement (KFS) and all-inclusive APR are shown before e-sign (RBI Digital Lending Guidelines). Cooling-off period is supported. |

## 12. Business rules

| ID | Rule |
|---|---|
| BRL-01 | A maximum of 3 KYC attempts per application. After the third failure, the application moves to *KYC Rejected* and is offered assisted KYC. |
| BRL-02 | Bank statements must cover the most recent 6 complete months. |
| BRL-03 | Manual review SLA is 24 clock hours from submission. At 18 h, the case escalates to the Underwriting Lead. |
| BRL-04 | A soft bureau pull for indicative eligibility must not affect the customer's credit score and needs explicit consent. |
| BRL-05 | Re-engagement messages stop after 3 nudges or on opt-out, and are sent only between 9 am and 9 pm. |
| BRL-06 | An application with no activity for 7 days is classified as *Abandoned* for reporting. Resume stays possible for 30 days. |
| BRL-07 | Offer amount ≤ approved limit. The customer may choose a lower amount but not a higher one without re-review. |

## 13. Data & reporting requirements: KPI definitions

| KPI | Formula | Grain |
|---|---|---|
| Application completion rate | Applications with income verified (stage ≥ 5) ÷ applications started | Daily, by channel / device / product |
| KYC verification success rate | Applications with a successful KYC ÷ applications that attempted KYC. Also tracked: first-attempt pass rate. | Daily, by KYC method |
| Application rejection rate | Credit-rejected applications ÷ completed applications | Weekly, by score band |
| Average processing time | Mean (and median, P90) hours from start to disbursal for disbursed loans | Daily, by decision path |
| Application abandonment rate | Applications ending as *Abandoned* (BRL-06) ÷ applications started | Daily, by drop stage |
| Loan approval rate | Approved ÷ (approved + rejected) | Weekly |
| Disbursal rate | Disbursed ÷ approved, and disbursed ÷ started | Daily |

Source tables: `applications`, `application_stage_events`, `kyc_attempts`, `income_verification`, `credit_decisions`, `emandate_setup`, `customers` (see `03_data/schema.sql`).

## 14. Assumptions, constraints & dependencies

**Assumptions**
- Credit risk appetite does not change. Automated rules for the 650–699 band are validated by Credit through a 4-week shadow run before going live.
- The DigiLocker and AA vendors (via an FIU licence) are already contracted.
- Downstream conversion rates for recovered applications match today's rates (used in benefit sizing).

**Constraints**
- RBI Digital Lending Guidelines (2022), RBI KYC Master Direction, the DPDP Act 2023 and UIDAI Aadhaar regulations.
- The engineering release cadence allows a 2-week sprint cycle. There is a code freeze in the last week of each quarter.

**Dependencies**
- Bank coverage on the AA network and eNACH live status from the NPCI API.
- A Video KYC vendor roster API that exposes agent availability.
- A WhatsApp Business API template approval for nudges.

## 15. Risks & mitigations

| Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|
| Wider automated decisioning increases delinquency | High | Medium | Shadow run, cap on volume, weekly vintage monitoring, kill-switch |
| AA consent fatigue or bank outages | Medium | Medium | Automatic fallback to improved PDF upload; live bank-status check |
| Nudges seen as spam, causing complaints | Medium | Low | Frequency cap, opt-out, approved templates, quiet hours |
| Vendor API latency | Medium | Medium | Timeouts, retries, fallback (NFR-01/02) |
| Ops cannot staff the weekend roster | Medium | Medium | Phase the roster; prioritise auto-decision expansion first |

## 16. Benefits (opportunity sizing)

Based on SQL Q19. Recovered applications are assumed to flow through the rest of the funnel at today's conversion rates. Average ticket size is ₹1.93 L.

| Lever | Applications recovered / 6 months | Additional disbursals | Additional disbursal value (₹ Cr / 6 months) |
|---|---:|---:|---:|
| Account Aggregator default + PDF fixes | 1,491 | 665 | 12.8 |
| Underwriting SLA + status nudges | 1,030 | 729 | 14.1 |
| Smart KYC orchestration | 785 | 281 | 5.4 |
| **Total (conservative, 3 levers only)** | **3,306** | **1,675** | **32.3** |

The total lifts start-to-disbursal conversion from **25.4% to about 31.0%**. Offer, form and e-mandate improvements (L5–L7) are upside not included in this figure.

## 17. Implementation roadmap

| Phase | Sprints | Scope | KPI expected to move |
|---|---|---|---|
| 0. Foundations | 1–2 | FR-18 event tracking, FR-19 dashboard, FR-05 save and resume | Visibility (baseline) |
| 1. Quick wins | 3–4 | FR-01, FR-02, FR-04, FR-06, FR-07, FR-16 | KYC success, completion, abandonment |
| 2. Decision speed | 5–7 | FR-08 (after shadow run), FR-09, FR-10 | Processing time, walk-aways |
| 3. Conversion polish | 8–9 | FR-03, FR-11–FR-15, FR-17 | Offer acceptance, mandate success |

## 18. Approval

| Name / Role | Decision | Date |
|---|---|---|
| Head of Digital Lending (Sponsor) | Approved | — |
| Credit / Risk Head | Approved, with shadow-run condition on FR-08 | — |
| Compliance Officer | Approved | — |
| Engineering Lead | Feasibility confirmed | — |
