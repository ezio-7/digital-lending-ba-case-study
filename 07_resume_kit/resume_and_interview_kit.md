# Resume & Interview Kit

## A. Resume entry: full version (use if you have space)

**Digital Lending Onboarding: Drop-off Analysis & Process Redesign** | *Independent BA Case Study* | SQL · Power BI · Excel · JIRA-style backlog
GitHub: https://github.com/ezio-7/digital-lending-ba-case-study · Live dashboard: https://ezio-7.github.io/digital-lending-ba-case-study/05_dashboard/dashboard.html

- Analysed a **30,000-application** digital-lending funnel with **19 SQL queries** (CTEs, window functions). Found that **59.8%** of applicants abandon and only **25.4%** reach disbursal, and traced most of the avoidable loss to 3 process issues rather than credit risk.
- Quantified the root causes: PDF bank-statement upload failed **27%** of the time against **8%** for Account Aggregator; walk-aways during manual underwriting rose from **13% to 44%** as wait time passed 72 h; Video KYC passed only **29%** of attempts off-hours.
- Authored a **BRD** with 8 business requirements, 19 functional requirements, 7 NFRs and KPI definitions. Mapped **AS-IS and TO-BE** journeys across 9 stages, with a pain-point register and gap analysis covering RBI Digital Lending and KYC constraints.
- Designed a TO-BE journey (smart KYC routing, Account Aggregator by default, 24 h underwriting SLA, re-engagement nudges) projected to lift conversion **from 25.4% to about 31%**: **about 1,675 more loans and ₹32 Cr in disbursals per half-year**.
- Built a **Power BI** dashboard tracking 6 KPIs against targets, with channel, device and segment drill-downs. Wrote **19 user stories** with Gherkin acceptance criteria, **44 UAT test cases** and a full **RTM** (BR → FR → story → test → KPI).

## B. Resume entry: compact version (3 bullets)

**Digital Lending Onboarding Optimisation** | *BA Case Study* | SQL, Power BI, Excel
- Ran a SQL funnel analysis of 30K loan applications and found that 3 process gaps (statement upload, underwriting wait, KYC method order) drive most of the 59.8% abandonment rate.
- Wrote the BRD (19 FRs, 7 NFRs), AS-IS / TO-BE process maps, 19 user stories with acceptance criteria, 44 UAT cases and an RTM.
- Proposed a TO-BE journey sized at +5.6 pp conversion (25.4% → 31%), worth ₹32 Cr in additional disbursals every 6 months; built a Power BI KPI dashboard to track it.

## C. Skills line (add to your Skills section)

Requirements elicitation · BRD/FRD · Process mapping (AS-IS/TO-BE, BPMN) · Gap & root-cause analysis · SQL (CTEs, window functions) · Power BI (DAX) · Advanced Excel · User stories & acceptance criteria (Gherkin) · UAT · Requirement Traceability Matrix · Agile/Scrum · Stakeholder management · Digital lending domain (eKYC, Account Aggregator, eNACH)

## D. LinkedIn "Projects" description

> Why do 6 in 10 loan applicants abandon a digital lending journey? I analysed a 30,000-application funnel with SQL. Three fixable process issues, not credit risk, cause most of the loss: bank-statement uploads that fail, a manual underwriting queue that drives customers to competitors, and KYC methods offered in the wrong order. The deliverables include a full BRD, AS-IS/TO-BE process maps, a Power BI dashboard, 19 user stories with acceptance criteria, UAT test cases and an RTM. The proposed redesign lifts conversion from 25% to 31%, about ₹32 Cr in additional disbursals every six months. (Synthetic data, fictional company.)

## E. Be upfront about what this is

Always describe this as an **independent / self-initiated case study on synthetic data**, never as work done for a real employer. Interviewers respect that, and it holds up under questioning. Don't claim "increased conversion by X%". Say "**identified**", "**sized**", "**projected**" or "**designed**", as the bullets above do.

## F. 60-second pitch ("Tell me about a project")

> "I picked a common problem in digital lending: lots of people start loan applications, few finish. I built a dataset of 30,000 applications across a 9-stage journey and ran a SQL funnel analysis. Only 25% reached disbursal. The interesting part was *why*. Most people assumed credit rejections were the main cause, but the biggest controllable losses were process problems. The bank-statement upload failed for more than a quarter of users even though Account Aggregator worked 92% of the time. Half the applications sat in a manual underwriting queue, and the longer they waited, the more customers walked away: 13% under a day, 44% after three days. I wrote a BRD, mapped the AS-IS and TO-BE journeys, broke the solution into 19 user stories with acceptance criteria, and planned UAT with a traceability matrix. The redesign is sized at about 6 points of conversion, roughly ₹32 Cr in extra disbursals per half-year, without touching credit policy."

## G. Likely interview questions and strong answers

> Full bank of about 130 questions with model answers: [`interview_question_bank.md`](interview_question_bank.md)

**1. How did you decide what to fix first?**
I sized each lever by how many applications it recovers and how many of those convert downstream, then weighed that against effort and risk. Account Aggregator as default and the underwriting SLA were high-impact and low-risk, so they went in Phase 1–2. Expanding automated decisions needs a Credit shadow run first, so it's gated.

**2. How did you define "abandonment"?**
An application that isn't disbursed, rejected or failed, with no activity for 7 days (business rule BRL-06). Agreeing that definition with stakeholders up front matters: otherwise Product and Ops report different numbers.

**3. What's the difference between your KYC success rate and first-attempt pass rate?**
Success rate (86.2%) counts anyone who eventually passed. First-attempt pass (73.9%) shows friction. Every retry is a chance to drop off, so first-time-right is the better operational KPI.

**4. How did you handle the Credit team's concern that faster approvals mean more risk?**
Credit policy stays unchanged; only the *path* changes. The new automated rules run in shadow mode for 4 weeks alongside manual decisions, with a volume cap, vintage monitoring and a kill-switch. This is FR-08, and its acceptance criteria cover shadow mode and the kill-switch.

**5. Walk me through your RTM.**
Each business requirement maps to functional requirements, user stories, test cases, and the KPI it moves. During UAT, it shows coverage gaps and which requirements still have open defects. In my UAT cycle, 18 of 19 stories passed. One had an open medium defect (a timezone bug in the nudge scheduler) with a workaround, so I recommended a conditional go-live.

**6. Write a query to compute step-wise conversion.**
Count distinct applications reaching each stage, then `LAG(count) OVER (ORDER BY stage_seq)` for the previous stage, and divide (see Q2 in `funnel_analysis.sql`).

**7. What would you do differently with real data?**
Validate event-tracking completeness first. I'd also use cohort or survival analysis for the underwriting wait (hazard of walking away per hour waited), and A/B test each lever instead of relying on sizing assumptions.

**8. Which regulations shaped your requirements?**
The RBI Digital Lending Guidelines (Key Fact Statement and APR disclosure before e-sign, cooling-off period), the RBI KYC Master Direction, UIDAI rules on Aadhaar masking, the DPDP Act 2023 for consent (soft bureau pull, AA, WhatsApp), and RBI data localisation.

## H. Publish it (20 minutes)

1. Create a public GitHub repo, e.g. `digital-lending-ba-case-study`, and push this folder. `.gitignore` already excludes the SQLite DB, which can be regenerated.
2. **Settings → Pages → Deploy from branch (main, root).** Your dashboard will be live at `https://<username>.github.io/digital-lending-ba-case-study/05_dashboard/dashboard.html`. Put that link on your resume.
3. *(Strongly recommended)* Open `05_dashboard/powerbi/LendingFunnel.pbip` in Power BI Desktop (steps in `HOW_TO_OPEN.md`), refresh, apply a theme, save it as `.pbix`, and add screenshots to the README. Be ready to explain any measure in it.
4. Pin the repo on your GitHub profile and add it under LinkedIn → Featured.
