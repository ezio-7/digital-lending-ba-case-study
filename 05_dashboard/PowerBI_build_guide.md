# Power BI Build Guide: Lending Funnel Dashboard

> **The report is already built.** `powerbi/LendingFunnel.pbip` contains this whole model and 5 report pages (see `powerbi/HOW_TO_OPEN.md`). Use this guide to understand and explain each piece in interviews, or to rebuild visuals by hand.

## 1. Load data (Power Query)

**Get Data → Text/CSV:** load all 7 files from `03_data/raw/`.

| Table | Transformations |
|---|---|
| `applications` | Change type: `created_ts`, `disbursed_ts`, `last_activity_ts` → Date/Time. Add column `created_date = DateTime.Date([created_ts])`. |
| `application_stage_events` | `event_ts` → Date/Time |
| `kyc_attempts` | `attempt_ts` → Date/Time. Add `is_business_hours = Time.Hour([attempt_ts]) >= 9 and Time.Hour([attempt_ts]) < 19 and Date.DayOfWeek([attempt_ts], Day.Monday) < 6` |
| `credit_decisions` | Add `tat_bucket` (conditional column: <24, 24–48, 48–72, 72+) and `tat_bucket_sort` (1–4) |
| `customers`, `income_verification`, `emandate_setup` | Types only |

Create **`dim_stage`** (Enter Data) with `stage_seq` 1–9 and `stage_name`. Create **`dim_date`**:

```DAX
dim_date = ADDCOLUMNS(CALENDAR(DATE(2026,1,1), DATE(2026,7,31)),
    "Month", FORMAT([Date], "MMM yyyy"), "MonthSort", YEAR([Date])*100 + MONTH([Date]),
    "Weekday", FORMAT([Date], "ddd"))
```

## 2. Data model (star schema)

```
customers 1──* applications *──1 dim_date (created_date)
                  │1
   ┌──────────────┼───────────────┬───────────────┬──────────────┐
   *              *               1               1              1
stage_events   kyc_attempts   income_verif.   credit_dec.   emandate_setup
   *
   1
dim_stage
```

- Use single-direction filters from `applications` to the child tables.
- Mark `dim_date` as a date table.
- Sort `tat_bucket` by `tat_bucket_sort`.

## 3. DAX measures (create a `_Measures` table)

```DAX
Apps Started        = COUNTROWS(applications)
Apps Completed      = CALCULATE([Apps Started], applications[last_stage_seq] >= 5)
Apps Disbursed      = CALCULATE([Apps Started], applications[final_status] = "Disbursed")
Apps Abandoned      = CALCULATE([Apps Started], applications[final_status] = "Abandoned")

Application Completion Rate = DIVIDE([Apps Completed], [Apps Started])
Abandonment Rate            = DIVIDE([Apps Abandoned], [Apps Started])
Start to Disbursal %        = DIVIDE([Apps Disbursed], [Apps Started])

KYC Attempted Apps  = DISTINCTCOUNT(kyc_attempts[application_id])
KYC Verified Apps   = CALCULATE(DISTINCTCOUNT(kyc_attempts[application_id]), kyc_attempts[result] = "Success")
KYC Success Rate    = DIVIDE([KYC Verified Apps], [KYC Attempted Apps])
KYC First Pass Rate = DIVIDE(
                        CALCULATE(COUNTROWS(kyc_attempts), kyc_attempts[attempt_no] = 1, kyc_attempts[result] = "Success"),
                        [KYC Attempted Apps])

Approved            = CALCULATE(COUNTROWS(credit_decisions), credit_decisions[decision] = "Approved")
Rejected            = CALCULATE(COUNTROWS(credit_decisions), credit_decisions[decision] = "Rejected")
Withdrawn           = CALCULATE(COUNTROWS(credit_decisions), credit_decisions[decision] = "Withdrawn")
Loan Approval Rate  = DIVIDE([Approved], [Approved] + [Rejected])
Application Rejection Rate = DIVIDE([Rejected], [Apps Completed])
Disbursal Rate of Approved = DIVIDE([Apps Disbursed], [Approved])
Walk-away Rate      = DIVIDE([Withdrawn], COUNTROWS(credit_decisions))

Avg Processing Hours =
    AVERAGEX(FILTER(applications, applications[final_status] = "Disbursed"),
             DATEDIFF(applications[created_ts], applications[disbursed_ts], MINUTE) / 60)

Median Processing Hours =
    MEDIANX(FILTER(applications, applications[final_status] = "Disbursed"),
            DATEDIFF(applications[created_ts], applications[disbursed_ts], MINUTE) / 60)

Disbursed Value (Cr) = DIVIDE(SUM(applications[disbursed_amount]), 1e7)

-- Funnel: apps reaching a stage (use dim_stage[stage_name] on the axis)
Apps Reached Stage =
    VAR s = SELECTEDVALUE(dim_stage[stage_seq])
    RETURN CALCULATE([Apps Started], applications[last_stage_seq] >= s)

Step Conversion % =
    VAR s = SELECTEDVALUE(dim_stage[stage_seq])
    VAR prev = CALCULATE([Apps Started], applications[last_stage_seq] >= s - 1)
    RETURN IF(s = 1, BLANK(), DIVIDE([Apps Reached Stage], prev))

-- KPI target lines (for KPI visuals)
Target Completion   = 0.68
Target Abandonment  = 0.48
Target Conversion   = 0.31

-- Alert flag used by data-driven alerts / conditional formatting
KYC Alert = IF([KYC First Pass Rate] < 0.80, "Below threshold", "OK")
```

Format rates as percentages with 1 decimal place.

## 4. Report pages

| Page | Visuals | Purpose |
|---|---|---|
| **1. Executive Summary** | 8 KPI cards with target (Card / KPI visual). Funnel visual (`dim_stage` × `Apps Reached Stage`). Line chart of completion % and disbursal % by month. Slicers: Channel, Product, Month. | One-glance health check for the Sponsor |
| **2. Drop-off Analysis** | Bar chart: top drop reasons (`applications[drop_reason]`, filtered to non-disbursed). Matrix: drop stage × channel. Decomposition tree: Abandoned → stage → device → reason. | Where and why customers leave |
| **3. KYC & Income** | Clustered bar: KYC first pass by method. Column chart: Video KYC business vs off-hours. Bar chart: income success by method. Donut: income method mix. | Supports FR-01–FR-07 |
| **4. Underwriting & Offer** | Column chart: walk-away % by TAT bucket. Card: avg TAT (manual vs auto). Bar chart: approval % by score band. Bar chart: offer acceptance by offer/ask ratio. | Supports FR-08–FR-12 |
| **5. Segment Deep-dive** | Matrix: employment × city tier (completion %, disbursal %) with conditional formatting. Scatter: channel/device completion vs disbursal. | Targeting and personalisation |

**Design tips:** use one accent colour for "problem" bars and neutral blue for the rest; put slicers in one row at the top; add tooltip pages for the funnel stages; turn on *Show as table* for accessibility.

## 5. Publish & alerts

1. Publish to the Power BI Service (a free account works for *Publish to web*, so you can share a public link in your portfolio).
2. Set up a daily scheduled refresh. In a real deployment, connect to the warehouse instead of CSVs.
3. Add data alerts on the KYC First Pass and Abandonment Rate cards (FR-19).
