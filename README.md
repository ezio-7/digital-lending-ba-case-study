# Digital Lending Onboarding: Application Drop-off & Process Improvement

**A business analysis case study** · Banking / FinTech / BFSI
**[▶ Live interactive dashboard](https://ezio-7.github.io/digital-lending-ba-case-study/05_dashboard/dashboard.html)**

`Requirement elicitation` · `BRD / FRD` · `AS-IS / TO-BE (BPMN-style)` · `SQL funnel analysis` · `Power BI` · `User stories & Gherkin AC` · `UAT` · `RTM`

> **The problem:** a digital NBFC receives about 5,000 loan applications a month, but only **1 in 4** becomes a disbursed loan. **59.8% of applicants abandon** the journey.
> **The outcome:** I found that three process problems, none of them credit risk, account for most of the avoidable loss. I designed a TO-BE journey that is projected to lift start-to-disbursal conversion from **25.4% to about 31%**: roughly **1,675 additional loans and ₹32 Cr in disbursals every six months**, with no change to credit policy.

*LendFlow Finance is a fictional company. The 30,000-application dataset is synthetic, generated to reflect how Indian digital-lending journeys work (DigiLocker / Aadhaar eKYC, Account Aggregator, eNACH / UPI Autopay).*

---

## 1. Key findings

![Funnel](images/funnel.png)

| KPI | Baseline (H1-2026) | TO-BE target |
|---|---:|---:|
| Application completion rate | 57.0% | 68% |
| KYC verification success (first attempt) | 86.2% (73.9%) | 93% (85%) |
| Application rejection rate | 24.4% | ≤ 22% |
| Average processing time (start → disbursal) | 41.8 h | ≤ 24 h |
| **Application abandonment rate** | **59.8%** | **≤ 48%** |
| Loan approval / disbursal-of-approved | 72.1% / 70.8% | 75% / 80% |
| **Start → disbursal conversion** | **25.4%** | **≥ 31%** |

**Three root causes behind most of the avoidable loss:**

| | Insight | Evidence |
|---|---|---|
| 1 | **Bank-statement upload is the default, and it fails.** | PDF upload is used by 52% of applicants and succeeds 73.2% of the time. Account Aggregator succeeds 92.2% of the time. Password-protected PDFs are the #1 failure. |
| 2 | **The manual-underwriting wait drives customers to competitors.** | 53% of applications go to manual review (average 41 h). The walk-away rate climbs from **13% (<24 h) to 44% (72 h+)**. |
| 3 | **Weak KYC methods are offered first, with no fallback.** | DigiLocker passes 87% of first attempts against 55% for manual upload. Video KYC passes **28.6% off-hours** against 77.8% in business hours. |

| | |
|---|---|
| ![Income](images/income_methods.png) | ![Walk-away](images/underwriting_walkaway.png) |

Also found: offers below 70% of the requested amount are accepted only 49.6% of the time, against 90.4% for offers at 90% or more. Only 72.7% of mobile-web users get past the profile step, against 91.4% with agent assistance. Net Banking eNACH fails three times as often as UPI Autopay.

## 2. Recommendations (TO-BE)

1. **Smart KYC orchestration:** DigiLocker first, automatic fallback, Video KYC only when agents are online, and image-quality checks.
2. **Account Aggregator as the default** income check, plus a smarter PDF upload (password field, 6-month check before submit).
3. **Faster decisions:** Credit-approved automated rules for the 650–699 band and self-employed applicants, a 24 h SLA queue with escalation, and a weekend roster.
4. **Transparency:** live status tracker and notifications; indicative eligibility shown up front; adjustable offers with reasons.
5. **Recovery:** save and resume, stage-specific nudges at 1 h, 24 h and 72 h, a callback option, and a daily funnel dashboard with alerts.

| Lever | Extra loans / 6 mo | ₹ Cr / 6 mo |
|---|---:|---:|
| Account Aggregator default | 665 | 12.8 |
| Underwriting SLA + nudges | 729 | 14.1 |
| Smart KYC | 281 | 5.4 |
| **Total** | **1,675** | **32.3** |

## 3. Deliverables

| # | Artefact | File |
|---|---|---|
| 1 | **Business Requirements Document**: objectives, scope, findings, root cause (5-Whys and fishbone), 8 BRs, 19 FRs, 7 NFRs, business rules, KPI definitions, risks, roadmap | [`01_requirements/BRD_Digital_Lending_Onboarding.md`](01_requirements/BRD_Digital_Lending_Onboarding.md) (+ `.docx`) |
| 2 | Stakeholder register, RACI, elicitation plan, interview guide | [`01_requirements/stakeholder_analysis_and_elicitation.md`](01_requirements/stakeholder_analysis_and_elicitation.md) |
| 3 | **AS-IS process map** with pain-point register | [`02_process_maps/AS_IS_process.md`](02_process_maps/AS_IS_process.md) |
| 4 | **TO-BE process map** with gap analysis | [`02_process_maps/TO_BE_process.md`](02_process_maps/TO_BE_process.md) |
| 5 | Data model (7 tables, about 300K rows) and generator | [`03_data/`](03_data/) |
| 6 | **SQL funnel analysis**: 19 queries using CTEs, window functions (LAG, FIRST_VALUE, ROW_NUMBER) and percentiles | [`04_sql_analysis/funnel_analysis.sql`](04_sql_analysis/funnel_analysis.sql) → [results](04_sql_analysis/analysis_results.md) |
| 7 | **Power BI report** (Power BI Project: 5 pages, 49 visuals, 34 DAX measures, star schema) | [`05_dashboard/powerbi/LendingFunnel.pbip`](05_dashboard/powerbi/) · [how to open](05_dashboard/powerbi/HOW_TO_OPEN.md) · [DAX guide](05_dashboard/PowerBI_build_guide.md) |
| 8 | **Interactive web dashboard** (channel filter, tooltips, table views) | [`05_dashboard/dashboard.html`](05_dashboard/dashboard.html) |
| 9 | **Product backlog**: 8 epics, 19 user stories (128 pts) with Gherkin acceptance criteria | [`06_agile_delivery/user_stories.md`](06_agile_delivery/user_stories.md) |
| 10 | **UAT workbook**: 44 test cases, defect log, RTM (BR → FR → US → TC → KPI), UAT summary with go/no-go | [`06_agile_delivery/UAT_Test_Cases_and_RTM.xlsx`](06_agile_delivery/UAT_Test_Cases_and_RTM.xlsx) |

## 4. Approach

```
Discover            Analyse                  Design                 Deliver
────────            ───────                  ──────                 ───────
Stakeholder map  →  SQL funnel analysis   →  TO-BE process       →  User stories + AC
Interviews          Root cause (5-Whys)      BRD / FRs / NFRs       UAT test cases
AS-IS process       Opportunity sizing       KPI framework          RTM + go/no-go
```

## 5. Reproduce it

```bash
pip install -r requirements.txt
python3 03_data/generate_data.py          # builds 03_data/lending.db + raw CSVs (seeded, deterministic)
python3 04_sql_analysis/run_analysis.py   # runs all 19 SQL queries → results/
python3 05_dashboard/build_dashboard.py   # builds dashboard.html + README charts
python3 06_agile_delivery/build_agile_artifacts.py   # user stories + UAT/RTM workbook
python3 05_dashboard/build_pbip.py       # Power BI Project (open .pbip in Power BI Desktop)
```

## 6. Tools

SQL (SQLite; portable to PostgreSQL / SQL Server) · Python (pandas) for data generation · Power BI / DAX · Excel (UAT, RTM) · Mermaid for process maps · Markdown / Word for the BRD
