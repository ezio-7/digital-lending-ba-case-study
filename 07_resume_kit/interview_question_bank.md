# Interview Question Bank: Digital Lending BA Case Study

About 130 questions an interviewer could ask about this project and about BA work in general. Each has a short model answer. **Don't memorise the answers.** Learn the points behind them and say them in your own words.

**How to use this:** cover the answer, say yours out loud, then compare. Section 1 and the starred (★) questions come up most often, so practise those first.

**Numbers to know by heart**

| | |
|---|---|
| Volume | 30,000 applications · Jan–Jun 2026 · 9-stage journey |
| Outcome | 25.4% disbursed · 59.8% abandoned · 57.0% completion · 41.8 h average processing time |
| Root cause 1 | PDF upload 73.2% success vs Account Aggregator 92.2% |
| Root cause 2 | Manual review: 52.8% of applications, 41.3 h average wait; walk-away 13.4% → 44.3% |
| Root cause 3 | KYC first-attempt pass: DigiLocker 87.1% vs manual upload 55.5%; Video KYC 28.6% off-hours |
| Impact | Target 31% conversion · +1,675 loans · ₹32.3 Cr per 6 months |
| Artefacts | 8 BRs · 19 FRs · 7 NFRs · 19 user stories (128 pts) · 44 UAT cases · 4 defects · RTM |

---

## 1. Project walkthrough ★

**1. ★ Walk me through this project.**
Use the 60-second pitch: problem (25% conversion, 60% abandonment) → approach (SQL funnel analysis, root cause) → three findings → TO-BE design → documents (BRD, stories, UAT, RTM) → sized impact (25.4% → 31%, ₹32 Cr per half-year).

**2. ★ Why did you choose this project?**
Digital lending is a large, fast-growing BFSI area, and onboarding drop-off is one of its most common problems. The project also needed the full BA toolkit: data analysis, requirements, process design and testing.

**3. ★ Is this real data?**
No, and I say so upfront. It's a synthetic dataset of 30,000 applications that I generated to reflect how Indian digital-lending journeys work: eKYC, Account Aggregator, eNACH. The company is fictional. The analysis methods, documents and SQL are exactly what I would use on real data.

**4. Why use synthetic data instead of a public dataset?**
Public lending datasets cover credit outcomes, not stage-by-stage onboarding events with timestamps and failure reasons. Funnel analysis needs those, so I designed a data model that real onboarding systems would capture.

**5. ★ What was the single most important insight?**
Most avoidable loss came from process problems, not credit risk. For example, 2,146 applicants walked away while waiting for manual review, and the walk-away rate more than tripled as the wait grew from under a day to over three days.

**6. What surprised you?**
The income-verification step lost more applications (4,242) than any other single customer-input step, and the cause was the *default* method, not the customer.

**7. If you had only one week, what would you have delivered?**
The funnel analysis, the top three root causes with evidence, and a one-page recommendation with sizing. The full BRD and backlog would come next.

**8. How long did it take and what was the hardest part?**
Be honest about your own time. The hardest part is usually defining the metrics consistently (for example, what counts as "abandoned") and keeping requirement IDs consistent across the BRD, stories, tests and RTM.

---

## 2. Business and domain (digital lending) ★

**9. ★ Explain the loan journey you analysed.**
Nine stages: Start → Mobile OTP → Profile → KYC → Income verification → Credit decision → Offer acceptance → e-Sign & e-Mandate → Disbursal.

**10. What is eKYC? What KYC methods exist in India?**
eKYC means verifying identity electronically. The methods in this project are Aadhaar OTP eKYC, DigiLocker (documents pulled from the government locker), Video KYC (V-CIP, a live agent call) and manual document upload.

**11. ★ What is the Account Aggregator framework?**
An RBI-regulated framework. With the customer's consent, an Account Aggregator fetches their bank statements directly from the bank and shares them with the lender (the "FIU"). No PDFs are involved, and the data is structured and reliable.

**12. What are eNACH and UPI Autopay?**
Electronic mandates that let the lender auto-debit EMIs. eNACH runs through net banking or a debit card. UPI Autopay is a UPI mandate (with a per-transaction limit).

**13. What is FOIR?**
Fixed Obligation to Income Ratio: existing EMIs plus the new EMI, divided by monthly income. Lenders cap it (often at 50–60%). It was one of the rejection reasons in the data.

**14. What does "new to credit" (NTC) mean, and why does it matter?**
Applicants with no bureau history. They are harder to assess, so they were all sent to manual review. Account Aggregator cash-flow data can support automated decisions for them.

**15. What is TAT? What is STP?**
TAT is turnaround time. STP (straight-through processing) means an application is decided automatically with no manual touch. Raising STP was a key lever (FR-08).

**16. ★ Which regulations affected your requirements?**
- RBI Digital Lending Guidelines 2022: Key Fact Statement (KFS) and all-inclusive APR before signing, cooling-off period, lender-controlled disbursal
- RBI KYC Master Direction
- UIDAI rules: Aadhaar masking
- DPDP Act 2023: consent for the soft bureau pull, AA and WhatsApp messages
- RBI data localisation

**17. What is a soft bureau pull versus a hard pull?**
A soft pull (an enquiry for eligibility checks) doesn't affect the customer's credit score. A hard pull is a formal credit enquiry. I used a consented soft pull for the indicative eligibility range (FR-11, BRL-04).

**18. What is an NBFC? How does a DSA channel work?**
An NBFC is a Non-Banking Financial Company, licensed by the RBI to lend. A DSA (Direct Selling Agent) is a partner who sources customers and assists them with the journey. In this data, the agent-assisted channel had the best conversion (27.7%).

**19. What are the business costs of drop-off?**
Wasted acquisition spend, a higher cost per funded loan, lost revenue to competitors, extra operational work on incomplete files, and a poor customer experience.

---

## 3. Requirements and BRD ★

**20. ★ What sections did your BRD contain?**
Executive summary, problem statement, objectives and KPIs, scope, stakeholders, AS-IS findings, root cause, proposed solution, business requirements, functional requirements, non-functional requirements, business rules, KPI definitions, assumptions/constraints/dependencies, risks, benefits, roadmap, sign-off.

**21. ★ What's the difference between a BRD, an FRD and an SRS?**
- **BRD:** *what* the business needs and *why* (objectives, business requirements).
- **FRD:** *what the system must do* (functional behaviour).
- **SRS:** a detailed technical specification for developers, often including design and interfaces.

**22. ★ Business requirement versus functional requirement: give an example from your project.**
- BR-02: "Simplify income verification so complete applications are not lost to document problems."
- FR-06: "The system shall offer Account Aggregator as the default when the customer's bank is on the AA network."

**23. ★ What are non-functional requirements? Give examples.**
Quality attributes rather than features. Examples from this project: page load under 2 s (p95), 99.9% uptime, Aadhaar masking and DPDP consent, an 8-year audit trail, support for Hindi plus 4 regional languages, dashboard data latency of 24 h or less.

**24. What's the difference between a business rule and a requirement?**
A business rule is a policy that holds regardless of the system, e.g. "maximum 3 KYC attempts" or "statements must cover 6 months". Requirements describe what the system does to enforce or support those rules.

**25. How did you make your requirements testable?**
Each one uses "the system shall", with measurable criteria (24 h SLA, escalation at 18 h, at most 12 fields), and maps to acceptance criteria and UAT cases.

**26. What makes a good requirement?**
Clear, concise, testable, feasible, necessary, unambiguous, traceable and prioritised. In short: SMART, and agreed by stakeholders.

**27. How did you prioritise requirements?**
With MoSCoW (Must / Should / Could / Won't). Musts were the high-impact, low-risk fixes: AA by default, smart KYC routing, the SLA queue, event tracking.

**28. What was out of scope, and why does that matter?**
Changes to credit policy, pricing, collections and marketing. Setting scope prevents scope creep and keeps the team focused on the drop-off problem.

**29. What assumptions and dependencies did you list?**
- **Assumptions:** risk appetite stays the same; vendors (DigiLocker, AA) are already contracted; recovered applications convert at today's downstream rates.
- **Dependencies:** bank coverage on the AA network, NPCI eNACH status, the Video KYC roster API, WhatsApp template approval.

**30. How do you handle changing requirements mid-project?**
Log the change request, assess its impact on scope, timeline, cost and risk, discuss it with the PO or sponsor, update the BRD version and the RTM, and re-prioritise the backlog. Never accept a change silently.

**31. How do you get sign-off on a BRD?**
Walk the stakeholders through it, resolve comments, baseline it as v1.0, and get recorded approval. In this project, Credit approved FR-08 on the condition of a shadow run first.

---

## 4. Stakeholders and elicitation

**32. ★ Who were your stakeholders, and how did you analyse them?**
Sponsor, PM, Credit, Compliance, Underwriting Ops, Engineering, Support, Data, and DSA partners. I placed them on a power/interest grid and built a RACI.

**33. What elicitation techniques did you use?**
Data analysis, interviews, process walkthroughs and shadowing, a support-ticket review, workshops, and regulatory document analysis.

**34. ★ What is a RACI matrix?**
It records who is Responsible (does the work), Accountable (owns the decision; only one person), Consulted (gives input) and Informed (kept updated) for each activity.

**35. What would you ask the Credit team in an interview?**
Which segments go to manual review and why, and what evidence they would need to automate the 650–699 band.

**36. ★ How do you handle conflicting stakeholders?**
Example: Product wants faster approvals, Credit worries about risk. I'd bring data (most manual cases in the 650–699 band are approved anyway), find shared goals, and propose a compromise: a shadow run, a volume cap and a kill-switch. If it's still unresolved, I escalate to the sponsor with the options laid out.

**37. A stakeholder keeps changing their mind. What do you do?**
Document decisions, show the impact of each change, use prototypes or walkthroughs to firm up their needs, and get sign-off at key points.

**38. How do you deal with a stakeholder who isn't engaged?**
Find out what they care about, keep meetings short and focused, show how the project helps their goals, and use asynchronous reviews.

**39. What is the "voice of the customer", and how did you capture it?**
The customer's own pain points. I reviewed support tickets: the top themes were "where is my application?" (31%), statement upload errors (22%) and KYC/OTP problems (18%). *These shares are illustrative, not from real tickets.*

---

## 5. Process mapping

**40. ★ What are AS-IS and TO-BE process maps?**
AS-IS shows how the process works today, including pain points. TO-BE shows the improved future process. Gap analysis is the bridge between them.

**41. What notation did you use?**
A BPMN-style flowchart (written in Mermaid) with swimlanes for Customer, App, Vendors, Underwriting Ops and Finance. Pain points were highlighted and each new step was tagged with its FR ID.

**42. ★ What is gap analysis?**
Comparing the current and future states for each area to identify what must change. For example: KYC had 4 equal options with no fallback; the TO-BE routes by reliability with automatic fallback (FR-01 to FR-04).

**43. What are the main BPMN symbols?**
Events (circles: start/end), activities (rounded rectangles), gateways (diamonds: decisions), sequence flows (arrows), pools and swimlanes.

**44. How do you validate a process map?**
Walk through it with the people who actually do the work, check edge cases and exceptions, and compare it with the data (do the volumes on each path add up?).

**45. Name three pain points from your AS-IS map.**
Manual upload offered alongside better KYC options; PDF upload as the default; no SLA or weekend roster for manual review. Also: offers shown with no explanation, no save and resume, no funnel reporting.

---

## 6. SQL ★

**46. ★ How did you calculate the funnel conversion?**
Count distinct applications that completed each stage, use `LAG()` to get the previous stage's count, and divide. `FIRST_VALUE()` gives the cumulative conversion from the start (query Q2).

**47. ★ Write a query for the application completion rate.**
```sql
SELECT ROUND(100.0 * SUM(last_stage_seq >= 5) / COUNT(*), 1) AS completion_pct
FROM applications;
```
In SQL Server or PostgreSQL, use `SUM(CASE WHEN last_stage_seq >= 5 THEN 1 ELSE 0 END)`.

**48. ★ What are window functions? Which did you use?**
Calculations across related rows that don't collapse the rows the way GROUP BY does. I used `LAG`, `FIRST_VALUE`, `ROW_NUMBER`, `COUNT() OVER`, and `SUM(COUNT(*)) OVER ()` for percent-of-total.

**49. How did you calculate the median and P90 processing time?**
SQLite has no percentile function, so I numbered rows with `ROW_NUMBER() OVER (PARTITION BY path ORDER BY hours)` and picked the row at 50% and 90% of `n`. In PostgreSQL you'd use `PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY hours)`.

**50. ★ What's the difference between WHERE and HAVING?**
WHERE filters rows before aggregation; HAVING filters groups after it.

**51. ★ Explain INNER, LEFT, RIGHT and FULL joins.**
- INNER: only matching rows
- LEFT: all rows from the left table, plus matches
- RIGHT: the mirror of LEFT
- FULL: all rows from both tables

For example, a LEFT JOIN from applications to credit_decisions keeps applications that never reached a decision.

**52. What is a CTE and why use one?**
`WITH name AS (...)` is a named subquery. It makes multi-step logic readable. I used CTEs for KYC first attempts and outcomes before joining them.

**53. How did you find the first KYC method each customer chose?**
Filter `attempt_no = 1`. In general, `ROW_NUMBER() OVER (PARTITION BY application_id ORDER BY attempt_ts) = 1`.

**54. Find the top 5 drop-off reasons.**
```sql
SELECT drop_reason, COUNT(*) AS n FROM applications
WHERE final_status <> 'Disbursed'
GROUP BY drop_reason ORDER BY n DESC LIMIT 5;
```
In SQL Server, use `TOP 5` instead of `LIMIT 5`.

**55. How do you calculate the time between two timestamps?**
In SQLite: `(julianday(t2) - julianday(t1)) * 24` for hours. In SQL Server: `DATEDIFF(MINUTE, t1, t2) / 60.0`. In PostgreSQL: `EXTRACT(EPOCH FROM t2 - t1) / 3600`.

**56. What's the difference between RANK, DENSE_RANK and ROW_NUMBER?**
With ties: ROW_NUMBER gives unique numbers (1,2,3), RANK leaves gaps (1,1,3), DENSE_RANK has no gaps (1,1,2).

**57. How would you find applications with more than 2 KYC attempts?**
`SELECT application_id FROM kyc_attempts GROUP BY application_id HAVING COUNT(*) > 2;`

**58. How do you handle NULLs in your analysis?**
- `COALESCE` for defaults.
- `NULLIF(x, 0)` to avoid dividing by zero.
- Remember that `COUNT(col)` skips NULLs.
- For example, `credit_score` is NULL for new-to-credit customers, so I labelled them as a separate band.

**59. How do you check your SQL results are correct?**
- Reconcile totals: funnel losses should add up to starts minus disbursals.
- Cross-check the same figure with a second method: I reproduced every KPI in Python and in the DAX measures.
- Spot-check individual applications.

**60. Query: monthly abandonment trend.**
```sql
SELECT strftime('%Y-%m', created_ts) AS month,
       ROUND(100.0 * AVG(final_status = 'Abandoned'), 1) AS abandon_pct
FROM applications GROUP BY month ORDER BY month;
```

**61. What does the opportunity-sizing query do?**
For each lever, it estimates how many applications are recovered and multiplies by the conversion rate from that stage onward and by the average ticket size (₹1.93 L), giving extra loans and ₹ Cr.

---

## 7. Data analysis and metrics ★

**62. ★ Define each of the six KPIs.**
- **Completion:** income verified ÷ started
- **KYC success:** verified ÷ attempted
- **Rejection:** credit-rejected ÷ completed
- **Processing time:** average hours from start to disbursal
- **Abandonment:** abandoned ÷ started
- **Approval:** approved ÷ (approved + rejected)
- **Disbursal:** disbursed ÷ approved

**63. ★ How did you define "abandoned"?**
Not disbursed, rejected or failed, and no activity for 7 days (BRL-06). It's important to agree this definition so every team reports the same number.

**64. Why track the first-attempt KYC pass rate as well as the overall KYC success rate?**
Overall success (86.2%) hides friction. First-attempt pass (73.9%) shows how often customers hit a failure, and each failure is a chance to drop off.

**65. ★ Why use median and P90 as well as the average?**
Processing times are skewed by long waits. The average (41.8 h) can mislead: the median shows the typical case and P90 shows the worst experiences (106.6 h for manual review).

**66. ★ Correlation versus causation: does a longer wait *cause* walk-aways?**
The data shows a strong association. Proving causation would need an experiment (for example, A/B testing SLA nudges), because confounders such as weekends or loan type could play a part. I'd say "associated with" and validate with a pilot.

**67. How did you find the root causes, not just the symptoms?**
Funnel → the stage with the biggest loss → failure reasons → segment cuts (method, channel, hour of day, score band) → 5-Whys → fishbone diagram.

**68. Which segments performed worst?**
- Self-employed applicants: 20–22% disbursed vs 27–28% for salaried.
- Mobile-web users: 72.7% completed the profile vs 91.4% with agent assistance.
- Applicants with scores below 650: 25.3% approval.

**69. ★ How confident are you in the ₹32 Cr estimate?**
It's directional. It rests on stated assumptions: 50% adoption of the better methods, a 60% reduction in walk-aways, and today's downstream conversion rates. I'd present it as a range and validate it through phased rollouts and A/B tests.

**70. What's a north-star metric, and what was yours?**
The single metric that best captures value. Mine was start-to-disbursal conversion, because it combines every stage.

**71. What are leading versus lagging indicators here?**
- **Leading:** KYC first-attempt pass rate, underwriting queue age, AA adoption.
- **Lagging:** disbursal volume, conversion rate.

**72. How would you measure success after go-live?**
Compare against the baseline, ideally with an A/B test or phased rollout. Track KPIs daily on the dashboard, and review at 30, 60 and 90 days against the targets (e.g. completion 57% → 68%).

---

## 8. Power BI and DAX ★

**73. ★ Explain your data model.**
A star schema: `applications` is the central table, linked to customers, dim_date, and the event tables (KYC, income, credit, e-mandate) by application_id. That's 10 tables and 7 relationships.

**74. ★ What's the difference between a measure and a calculated column?**
- A **calculated column** is computed per row at refresh time and stored. It can be used in slicers and on axes.
- A **measure** is computed when the report is viewed, using the current filter context, and is used for aggregations.

All 34 of my KPIs are measures.

**75. ★ What does CALCULATE do?**
It evaluates an expression with a modified filter context. Example: `Apps Disbursed = CALCULATE([Apps Started], applications[final_status] = "Disbursed")`.

**76. Row context versus filter context?**
- **Row context:** iterating over rows, e.g. inside `AVERAGEX` or a calculated column.
- **Filter context:** the filters applied by visuals and slicers.

`CALCULATE` turns row context into filter context.

**77. Why DIVIDE() instead of "/"?**
`DIVIDE` handles division by zero safely, returning BLANK or a chosen alternate value.

**78. How did you build the funnel visual?**
A disconnected stage table. The measure `Apps Reached Stage` uses `SELECTEDVALUE(dim_stage[stage_seq])` to count applications with `last_stage_seq >= s`.

**79. Why is a date table needed?**
For time intelligence, consistent month sorting, and filtering across facts. It must be marked as a date table with continuous dates.

**80. What is relationship cardinality and filter direction?**
In one-to-many relationships, filters flow from the "one" side to the "many" side, e.g. customers → applications → kyc_attempts. I avoided bidirectional filters to keep results predictable.

**81. How do you set up alerts and refresh?**
Publish to Power BI Service, schedule a daily refresh (through a gateway for on-premises sources), and add data alerts on KPI cards, e.g. KYC first pass below 80% (FR-19).

**82. How would you make the dashboard useful to executives?**
KPI cards against targets at the top, one-click drill-downs, problem bars highlighted, at most 6–8 visuals per page, and consistent filters.

**83. Import versus DirectQuery?**
Import is fast, with data refreshed on a schedule. DirectQuery reads live data but is slower and limits DAX. Import suited a daily-refresh funnel report.

---

## 9. Agile, user stories, acceptance criteria ★

**84. ★ What is a user story? Give one from your project.**
"As a loan applicant whose Aadhaar isn't linked to my current mobile, I want to be switched to DigiLocker automatically when Aadhaar OTP fails, so that I don't get stuck or have to restart." (US-02)

**85. ★ Write acceptance criteria in Gherkin.**
"*Given* Aadhaar OTP returns 'mobile not linked', *When* the error is received, *Then* a one-tap 'Verify with DigiLocker' option appears on the same screen and the PAN already entered is retained."

**86. What is INVEST?**
A user story should be Independent, Negotiable, Valuable, Estimable, Small and Testable.

**87. Epic versus feature versus story versus task?**
An epic is a large body of work (E1 Smart KYC). Features and stories are deliverable slices (US-01 to US-04). Tasks are the technical steps within a story.

**88. ★ Definition of Ready versus Definition of Done?**
- **Ready:** the story traces to an FR/BR, acceptance criteria are agreed, dependencies are known, test data is known, and it's estimated.
- **Done:** acceptance criteria are met, UAT has passed, there are no open P1/P2 defects, events are tracked, and the PO has accepted it.

**89. What are story points?**
A relative estimate of effort, complexity and uncertainty, usually on a Fibonacci scale. My backlog is 19 stories, 128 points.

**90. ★ What does a BA do in Scrum ceremonies?**
- Backlog refinement: writing and clarifying stories and acceptance criteria
- Sprint planning: answering scope questions
- Daily stand-up: unblocking the team
- Sprint review: demoing against acceptance criteria
- Retrospective: suggesting process improvements

**91. BA versus Product Owner: what's the difference?**
The PO owns the *what* and the *priority* (value). The BA elicits, analyses and documents the requirements and makes sure they're clear and testable.

**92. How did you slice the work into releases?**
Phase 0: tracking and dashboard. Phase 1: quick wins in KYC, AA and nudges. Phase 2: decision speed. Phase 3: conversion polish. Ordered by value, risk and dependencies.

**93. Waterfall versus Agile: which would you use here?**
A hybrid. A baselined BRD for regulatory and sign-off needs, with delivery in Agile sprints, since the KYC and AA changes benefit from iterating.

---

## 10. UAT, testing and RTM ★

**94. ★ What is UAT, and who does it?**
User Acceptance Testing: business users confirm the solution meets the business need before go-live. In this project the testers were Ops, Credit, a DSA partner and the BA.

**95. SIT versus UAT?**
SIT (System Integration Testing) checks that components and APIs work together, and is done by QA. UAT checks business fitness, and is done by business users.

**96. ★ What makes a good test case?**
An ID, the linked story, preconditions, steps, test data, expected result, type (positive, negative or edge case), priority, and actual status.

**97. Give a positive, a negative and an edge test case.**
- **Positive:** AA is the default when the customer's bank is on the AA network (TC-013).
- **Negative:** a 4-month statement is flagged before submission (TC-018).
- **Edge:** KYC is rejected after the third failed attempt (TC-004).

**98. ★ What is an RTM and why is it important?**
A Requirements Traceability Matrix links each BR to its FRs, user stories, test cases and the KPI it affects. It proves full coverage, shows the impact of changes, and shows which requirements have open defects.

**99. ★ Tell me about a defect you found.**
DEF-004: nudges were sent at 23:00 because the scheduler used UTC instead of IST, breaking the 9 am–9 pm quiet-hours rule. Severity was medium, a workaround was in place, and the fix was planned for build 1.4.4.

**100. Severity versus priority?**
Severity is the technical impact. Priority is how urgently it must be fixed. A typo in the company name is low severity but high priority.

**101. ★ What were your UAT exit criteria, and what was the result?**
- **Criteria:** 100% of Must stories tested, a final pass rate of at least 95%, no open Critical or High defects, sign-off.
- **Result:** 97.6% final pass rate (90.9% on first run), and 1 open Medium defect with a workaround. Recommendation: conditional GO.

**102. What is regression testing?**
Re-testing existing features after a change to make sure nothing broke. Retests TC-005, 016 and 030 confirmed the fixes.

**103. How do you prepare UAT test data?**
Cover the main segments and edge cases: different score bands, banks on and off the AA network, KYC failure stubs, and timing scenarios such as off-hours and the 18-hour SLA escalation.

---

## 11. Solution design and prioritisation

**104. ★ Why make Account Aggregator the default instead of improving PDF upload?**
AA already succeeds 92.2% of the time, against 73.2% for PDF, and it gives structured data that also enables automated decisions. I kept an improved PDF upload as the fallback for banks not on the AA network.

**105. ★ Won't automating more decisions increase defaults?**
Credit policy cut-offs don't change; only the decision path does. Safeguards: a 4-week shadow run, a volume cap, weekly vintage monitoring and a kill-switch (FR-08 acceptance criteria).

**106. Why not simply hire more underwriters?**
It adds cost, scales linearly, and still leaves weekend gaps. Automating low-risk cases plus an SLA queue fixes the cause. Extra staff could be a short-term bridge.

**107. How did you decide what goes in Phase 1?**
Impact × effort × risk. AA by default, KYC routing and nudges had high impact, low effort and low risk. Automated decisioning needed Credit validation, so it went in Phase 2.

**108. What risks did you identify?**
Delinquency from wider automation, AA outages, nudges seen as spam, vendor latency, and weekend staffing. Each has a mitigation in the BRD.

**109. How would you A/B test one of these changes?**
Randomly split new applicants. For example, the control group defaults to PDF and the test group defaults to AA. Measure income-step success and completion, with sample sizes set for statistical significance. Then roll out gradually.

**110. What would you do differently with real data?**
- Check event-tracking completeness first.
- Use survival or hazard analysis for walk-aways during the wait.
- Run A/B tests instead of relying on sizing assumptions.
- Interview real customers.

**111. Why not lower the interest rate to improve offer acceptance?**
Pricing was out of scope and affects margins. The data showed acceptance depended mostly on the offer *amount* relative to the request (49.6% vs 90.4%), so expectation-setting and adjustable offers are cheaper levers.

---

## 12. Skeptical and challenge questions

**112. ★ Since you generated the data, didn't you just find what you put in?**
"Fair challenge. I designed the friction points to be realistic, based on known industry patterns. The point of the project is the *method*: how I structured the analysis, defined the metrics, traced root causes, and turned them into requirements, tests and measurable targets. On real data, the same queries would reveal whatever the real drivers are."

**113. Why should we trust your numbers?**
Every number comes from a documented query. I cross-checked the KPIs three ways (SQL, Python and DAX), and the dataset can be regenerated from a fixed seed.

**114. Did any stakeholders actually review this?**
No. The stakeholder interviews and sign-offs show how I would run the process; they're illustrative. Say so clearly.

**115. Isn't a 31% target too optimistic?**
It's conservative: it counts only 3 of the 8 levers and assumes partial adoption. I'd still present it as a range and adjust after the pilot.

**116. What's missing from your analysis?**
Cost to implement (so no ROI), customer lifetime value, a cohort view, the impact on credit loss rates, and qualitative customer research.

**117. What would a developer push back on?**
Vendor dependencies (AA bank coverage, Video KYC roster API), the effort for real-time image quality checks, and changes to the event schema. That's why I flagged dependencies and phased the work.

---

## 13. Behavioural BA questions (STAR format) ★

Use **STAR**: Situation, Task, Action, Result. Use this project where it fits, and **real stories from your current job** (data pipelines, DQ rules, stakeholder requests) for the rest.

**118. ★ Tell me about a time you turned data into a recommendation.**
Use this project, or a real example from work (e.g. a data quality finding you escalated).

**119. ★ Tell me about a time you handled ambiguous requirements.**
Structure: clarifying questions → examples and prototypes → documented assumptions → sign-off.

**120. Tell me about a conflict with a team member or stakeholder.**
Show that you listened, used data, found a compromise and kept the relationship.

**121. Tell me about a mistake you made.**
Pick a real, small one. Explain what you learned and the process you now follow (e.g. "I now confirm metric definitions in writing").

**122. How do you explain technical issues to non-technical people?**
Analogies, visuals and impact in business terms. For example: "PDF upload fails for 1 in 4 customers; AA fails for 1 in 13."

**123. How do you manage multiple priorities?**
Impact and urgency, transparent trade-offs, and agreeing priorities with stakeholders.

**124. Tell me about a time you went beyond your role.**
For example, building a dashboard or automating a report no one asked for, because it unblocked decisions.

**125. ★ Why do you want to move into a BA role?**
Connect it to your background. You already work on healthcare data pipelines (ETL, DQ rules, reporting) and enjoy understanding *why* the business needs something. A BA role lets you work at that intersection.

---

## 14. General BA fundamentals

**126. ★ What does a business analyst do?**
Understands the business problem, elicits and analyses requirements, designs solutions with stakeholders, and makes sure what's delivered actually solves the problem and creates value.

**127. What tools does a BA use?**
- Jira and Confluence: backlog and documentation
- Visio, Lucidchart, draw.io: process maps
- SQL: data analysis
- Power BI or Tableau: dashboards
- Excel: analysis, RTM, UAT
- Figma or Balsamiq: wireframes

**128. What is SWOT analysis? PESTLE? MoSCoW?**
- **SWOT:** strengths, weaknesses, opportunities, threats.
- **PESTLE:** external factors (political, economic, social, technological, legal, environmental).
- **MoSCoW:** must, should, could, won't, for prioritisation.

**129. What is a use case versus a user story?**
A use case is a detailed actor–system interaction, with main and alternate flows. A user story is a short statement of need written from the user's perspective, with acceptance criteria.

**130. What is feasibility analysis?**
Assessing whether a solution is technically, operationally, financially and legally viable before committing to it.

**131. What is a wireframe, and when would you use one?**
A low-fidelity screen layout used to validate flows early. For example, you'd use one for the KYC fallback screen or the offer slider before building them.

**132. What is a KPI versus a metric?**
A metric is any measurement. A KPI is a metric tied directly to a business objective, with a target.

**133. What is change management?**
Helping users and teams adopt a change: communication, training, support and measuring adoption. In this project: an underwriter SLA process, and training DSA agents on the assisted flow.

---

## Questions *you* should ask the interviewer (always ask 2–3)

- What does success look like for this role in the first 90 days?
- How do BAs work with product, engineering and data teams here?
- What tools do you use for requirements and backlog management?
- What's the biggest challenge the team is facing right now?
- How are requirements validated with users before build?
