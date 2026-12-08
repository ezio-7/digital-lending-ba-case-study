/* =====================================================================
   Digital Lending Onboarding - Funnel & Drop-off Analysis
   Engine : SQLite 3.25+ (window functions). Portable to PostgreSQL /
            SQL Server with minor date-function changes.
   Period : 01-Jan-2026 to 30-Jun-2026 | 30,000 applications
   Each block starts with "-- @query:<id> | <title>" so run_analysis.py
   can execute it and save the result set.
   ===================================================================== */


-- @query:q01_kpi_scorecard | Q1. Executive KPI scorecard (the six business metrics)
WITH base AS (
    SELECT a.*,
           (julianday(a.disbursed_ts) - julianday(a.created_ts)) * 24 AS e2e_hours
    FROM applications a
),
kyc AS (
    SELECT COUNT(DISTINCT application_id)                                        AS kyc_attempted,
           COUNT(DISTINCT CASE WHEN result = 'Success' THEN application_id END)   AS kyc_verified,
           SUM(CASE WHEN attempt_no = 1 AND result = 'Success' THEN 1 ELSE 0 END) AS kyc_first_pass
    FROM kyc_attempts
),
cd AS (
    SELECT SUM(decision IN ('Approved','Rejected'))  AS decisioned,
           SUM(decision = 'Approved')                AS approved,
           SUM(decision = 'Rejected')                AS rejected
    FROM credit_decisions
)
SELECT
    COUNT(*)                                                                         AS applications_started,
    ROUND(100.0 * SUM(last_stage_seq >= 5) / COUNT(*), 1)                            AS application_completion_rate_pct,
    ROUND(100.0 * kyc.kyc_verified / kyc.kyc_attempted, 1)                            AS kyc_success_rate_pct,
    ROUND(100.0 * kyc.kyc_first_pass / kyc.kyc_attempted, 1)                          AS kyc_first_attempt_pass_pct,
    ROUND(100.0 * SUM(final_status = 'Rejected' AND drop_stage = 'Credit Approved')
          / SUM(last_stage_seq >= 5), 1)                                              AS application_rejection_rate_pct,
    ROUND(100.0 * cd.rejected / cd.decisioned, 1)                                     AS credit_rejection_rate_pct,
    ROUND(100.0 * SUM(final_status = 'Abandoned') / COUNT(*), 1)                     AS abandonment_rate_pct,
    ROUND(100.0 * cd.approved / cd.decisioned, 1)                                     AS loan_approval_rate_pct,
    ROUND(100.0 * SUM(final_status = 'Disbursed') / cd.approved, 1)                  AS disbursement_rate_of_approved_pct,
    ROUND(100.0 * SUM(final_status = 'Disbursed') / COUNT(*), 1)                     AS start_to_disbursal_conversion_pct,
    ROUND(AVG(e2e_hours), 1)                                                         AS avg_processing_time_hours,
    ROUND(SUM(disbursed_amount) / 1e7, 1)                                            AS disbursed_value_inr_crore
FROM base, kyc, cd;


-- @query:q02_stage_funnel | Q2. Stage-wise funnel with step and cumulative conversion
WITH reached AS (
    SELECT stage_seq, stage_name, COUNT(DISTINCT application_id) AS apps_reached
    FROM application_stage_events
    WHERE stage_status = 'Completed'
    GROUP BY stage_seq, stage_name
)
SELECT stage_seq,
       stage_name,
       apps_reached,
       LAG(apps_reached) OVER (ORDER BY stage_seq) - apps_reached                          AS lost_at_this_step,
       ROUND(100.0 * apps_reached / LAG(apps_reached) OVER (ORDER BY stage_seq), 1)       AS step_conversion_pct,
       ROUND(100.0 * apps_reached / FIRST_VALUE(apps_reached) OVER (ORDER BY stage_seq), 1) AS cumulative_conversion_pct
FROM reached
ORDER BY stage_seq;


-- @query:q03_where_journeys_end | Q3. Where non-disbursed journeys end (share of all lost applications)
SELECT drop_stage,
       final_status,
       COUNT(*)                                                    AS applications,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)          AS pct_of_lost
FROM applications
WHERE final_status <> 'Disbursed'
GROUP BY drop_stage, final_status
ORDER BY applications DESC;


-- @query:q04_top_drop_reasons | Q4. Top 12 drop-off / rejection reasons
SELECT drop_stage,
       drop_reason,
       COUNT(*)                                                    AS applications,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)          AS pct_of_lost
FROM applications
WHERE final_status <> 'Disbursed'
GROUP BY drop_stage, drop_reason
ORDER BY applications DESC
LIMIT 12;


-- @query:q05_funnel_by_channel_device | Q5. Funnel by channel and device
SELECT channel,
       device,
       COUNT(*)                                                           AS started,
       ROUND(100.0 * SUM(last_stage_seq >= 3) / COUNT(*), 1)              AS profile_done_pct,
       ROUND(100.0 * SUM(last_stage_seq >= 4) / COUNT(*), 1)              AS kyc_done_pct,
       ROUND(100.0 * SUM(last_stage_seq >= 5) / COUNT(*), 1)              AS completion_pct,
       ROUND(100.0 * SUM(final_status = 'Disbursed') / COUNT(*), 1)       AS disbursed_pct
FROM applications
GROUP BY channel, device
ORDER BY disbursed_pct DESC;


-- @query:q06_kyc_by_method | Q6. KYC performance by method (first-attempt pass vs eventual success)
WITH first_try AS (
    SELECT application_id, kyc_method AS first_method, result AS first_result
    FROM kyc_attempts WHERE attempt_no = 1
),
outcome AS (
    SELECT application_id,
           MAX(result = 'Success') AS verified,
           COUNT(*)                AS attempts,
           SUM(duration_mins)      AS total_mins
    FROM kyc_attempts GROUP BY application_id
)
SELECT f.first_method                                                   AS kyc_method,
       COUNT(*)                                                         AS applications,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS method_mix_pct,
       ROUND(100.0 * AVG(f.first_result = 'Success'), 1)                AS first_attempt_pass_pct,
       ROUND(100.0 * AVG(o.verified), 1)                                AS eventual_success_pct,
       ROUND(AVG(o.attempts), 2)                                        AS avg_attempts,
       ROUND(AVG(o.total_mins), 1)                                      AS avg_minutes_spent
FROM first_try f JOIN outcome o USING (application_id)
GROUP BY f.first_method
ORDER BY first_attempt_pass_pct;


-- @query:q07_kyc_failure_reasons | Q7. KYC failure reasons (all failed attempts)
SELECT kyc_method,
       failure_reason,
       COUNT(*)                                                        AS failed_attempts,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)              AS pct_of_kyc_failures
FROM kyc_attempts
WHERE result = 'Failed'
GROUP BY kyc_method, failure_reason
ORDER BY failed_attempts DESC;


-- @query:q08_video_kyc_hours | Q8. Video KYC pass rate: business hours vs off-hours
SELECT CASE WHEN CAST(strftime('%H', attempt_ts) AS INTEGER) BETWEEN 9 AND 18
             AND strftime('%w', attempt_ts) <> '0'
            THEN 'Business hours (Mon-Sat 9am-7pm)' ELSE 'Off-hours / Sunday' END AS slot,
       COUNT(*)                                                         AS attempts,
       ROUND(100.0 * AVG(result = 'Success'), 1)                        AS pass_pct
FROM kyc_attempts
WHERE kyc_method = 'Video KYC'
GROUP BY slot;


-- @query:q09_income_verification | Q9. Income verification success by method
SELECT method,
       COUNT(*)                                                         AS applications,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS method_mix_pct,
       ROUND(100.0 * AVG(result = 'Success'), 1)                        AS success_pct,
       SUM(result = 'Failed')                                           AS failed,
       ROUND(AVG(attempts), 2)                                          AS avg_attempts
FROM income_verification
GROUP BY method
ORDER BY success_pct;


-- @query:q10_income_failure_reasons | Q10. Income verification failure reasons
SELECT method, failure_reason, COUNT(*) AS failures,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_failures
FROM income_verification
WHERE result = 'Failed'
GROUP BY method, failure_reason
ORDER BY failures DESC;


-- @query:q11_underwriting_path | Q11. Auto vs manual underwriting: volume, TAT, outcomes
SELECT decision_path,
       COUNT(*)                                                         AS submitted,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS share_pct,
       ROUND(AVG(tat_hours), 1)                                         AS avg_tat_hours,
       ROUND(100.0 * AVG(decision = 'Approved'), 1)                     AS approved_pct,
       ROUND(100.0 * AVG(decision = 'Rejected'), 1)                     AS rejected_pct,
       ROUND(100.0 * AVG(decision = 'Withdrawn'), 1)                    AS withdrew_while_waiting_pct
FROM credit_decisions
GROUP BY decision_path;


-- @query:q12_tat_vs_conversion | Q12. Manual underwriting: queue time (TAT) vs customer walk-away
SELECT CASE WHEN c.tat_hours < 24 THEN '1. < 24h'
            WHEN c.tat_hours < 48 THEN '2. 24-48h'
            WHEN c.tat_hours < 72 THEN '3. 48-72h'
            ELSE '4. 72h+' END                                         AS tat_bucket,
       COUNT(*)                                                        AS applications,
       ROUND(100.0 * AVG(c.decision = 'Withdrawn'), 1)                 AS withdrew_pct,
       ROUND(100.0 * SUM(a.final_status = 'Disbursed')
             / NULLIF(SUM(c.decision = 'Approved'), 0), 1)             AS approved_to_disbursed_pct
FROM credit_decisions c JOIN applications a USING (application_id)
WHERE c.decision_path = 'Manual Underwriting'
GROUP BY tat_bucket
ORDER BY tat_bucket;


-- @query:q13_approval_by_score | Q13. Approval rate by bureau score band
SELECT cu.credit_score_band,
       COUNT(*)                                                         AS decisioned,
       ROUND(100.0 * AVG(c.decision = 'Approved'), 1)                   AS approval_pct,
       ROUND(100.0 * AVG(c.decision_path = 'Manual Underwriting'), 1)   AS manual_review_pct
FROM credit_decisions c
JOIN applications a  USING (application_id)
JOIN customers   cu  USING (customer_id)
WHERE c.decision IN ('Approved', 'Rejected')
GROUP BY cu.credit_score_band
ORDER BY approval_pct DESC;


-- @query:q14_offer_acceptance | Q14. Offer acceptance vs offer-to-requested amount ratio
WITH o AS (
    SELECT c.application_id, 1.0 * c.offer_amount / c.requested_amount AS ratio, a.last_stage_seq
    FROM credit_decisions c JOIN applications a USING (application_id)
    WHERE c.decision = 'Approved'
)
SELECT CASE WHEN ratio >= 0.9 THEN '1. >= 90% of ask'
            WHEN ratio >= 0.7 THEN '2. 70-89% of ask'
            ELSE '3. < 70% of ask' END                                 AS offer_vs_request,
       COUNT(*)                                                        AS offers,
       ROUND(100.0 * AVG(last_stage_seq >= 7), 1)                      AS accepted_pct
FROM o
GROUP BY offer_vs_request
ORDER BY offer_vs_request;


-- @query:q15_emandate | Q15. e-Mandate success by type
SELECT mandate_type,
       COUNT(*)                                                         AS applications,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS mix_pct,
       ROUND(100.0 * AVG(result = 'Success'), 1)                        AS success_pct,
       SUM(result = 'Failed')                                           AS failed
FROM emandate_setup
GROUP BY mandate_type
ORDER BY success_pct;


-- @query:q16_processing_time | Q16. Processing time (start -> disbursal): mean, median, P90 by path
WITH t AS (
    SELECT c.decision_path,
           (julianday(a.disbursed_ts) - julianday(a.created_ts)) * 24 AS hrs
    FROM applications a JOIN credit_decisions c USING (application_id)
    WHERE a.final_status = 'Disbursed'
),
r AS (
    SELECT decision_path, hrs,
           ROW_NUMBER() OVER (PARTITION BY decision_path ORDER BY hrs) AS rn,
           COUNT(*)     OVER (PARTITION BY decision_path)              AS n
    FROM t
)
SELECT decision_path,
       MAX(n)                                                            AS disbursed_loans,
       ROUND(AVG(hrs), 1)                                                AS mean_hours,
       ROUND(MAX(CASE WHEN rn = CAST(0.5 * n AS INT) THEN hrs END), 1)   AS median_hours,
       ROUND(MAX(CASE WHEN rn = CAST(0.9 * n AS INT) THEN hrs END), 1)   AS p90_hours
FROM r
GROUP BY decision_path;


-- @query:q17_monthly_trend | Q17. Monthly KPI trend
SELECT strftime('%Y-%m', created_ts)                                    AS month,
       COUNT(*)                                                         AS started,
       ROUND(100.0 * SUM(last_stage_seq >= 5) / COUNT(*), 1)            AS completion_pct,
       ROUND(100.0 * SUM(final_status = 'Abandoned') / COUNT(*), 1)     AS abandonment_pct,
       ROUND(100.0 * SUM(final_status = 'Disbursed') / COUNT(*), 1)     AS disbursed_pct,
       ROUND(SUM(disbursed_amount) / 1e7, 2)                            AS disbursed_inr_cr
FROM applications
GROUP BY month
ORDER BY month;


-- @query:q18_segment_completion | Q18. Completion by employment type and city tier
SELECT cu.employment_type,
       cu.city_tier,
       COUNT(*)                                                         AS started,
       ROUND(100.0 * AVG(a.last_stage_seq >= 5), 1)                     AS completion_pct,
       ROUND(100.0 * AVG(a.final_status = 'Disbursed'), 1)              AS disbursed_pct
FROM applications a JOIN customers cu USING (customer_id)
GROUP BY cu.employment_type, cu.city_tier
ORDER BY cu.employment_type, cu.city_tier;


-- @query:q19_opportunity_sizing | Q19. Opportunity sizing: extra disbursals if TO-BE targets are hit
/* Assumptions (documented in BRD section 9):
   - KYC: move first-attempt failures on Manual Upload / Video KYC to DigiLocker-level pass (87%)
   - Income: shift PDF users to Account Aggregator, recover 50% of PDF failures
   - Underwriting: cut manual-review walk-aways by 60% through SLA + status nudges
   Recovered applications flow down the remaining funnel at today's downstream rates. */
WITH rates AS (
    SELECT
        (SELECT 1.0 * SUM(final_status = 'Disbursed') / COUNT(*) FROM applications WHERE last_stage_seq >= 4) AS kyc_to_disb,
        (SELECT 1.0 * SUM(final_status = 'Disbursed') / COUNT(*) FROM applications WHERE last_stage_seq >= 5) AS inc_to_disb,
        (SELECT 1.0 * SUM(final_status = 'Disbursed') / COUNT(*) FROM applications WHERE last_stage_seq >= 6) AS appr_to_disb,
        (SELECT AVG(disbursed_amount) FROM applications WHERE final_status = 'Disbursed')                    AS avg_ticket
),
kyc_gain AS (
    -- apps that started on Manual Upload / Video KYC and never got verified;
    -- assume 50% adopt DigiLocker (87% pass) when it becomes the default
    SELECT SUM(o.verified = 0) * 0.5 * 0.87 AS recovered
    FROM (SELECT k.application_id,
                 MAX(k.result = 'Success') AS verified,
                 MAX(CASE WHEN k.attempt_no = 1 THEN k.kyc_method END) AS first_method
          FROM kyc_attempts k GROUP BY k.application_id) o
    WHERE o.first_method IN ('Manual Document Upload', 'Video KYC')
),
inc_gain AS (
    SELECT SUM(result = 'Failed') * 0.5 AS recovered FROM income_verification WHERE method = 'PDF Statement Upload'
),
uw_gain AS (
    SELECT SUM(decision = 'Withdrawn') * 0.6 * 0.80 AS recovered  -- 80% of returners get approved
    FROM credit_decisions
)
SELECT 'KYC fixes'                    AS lever, ROUND(k.recovered) AS apps_recovered, ROUND(k.recovered * r.kyc_to_disb) AS extra_disbursals,
       ROUND(k.recovered * r.kyc_to_disb * r.avg_ticket / 1e7, 1) AS extra_inr_crore_6m FROM kyc_gain k, rates r
UNION ALL
SELECT 'Account Aggregator default', ROUND(i.recovered), ROUND(i.recovered * r.inc_to_disb),
       ROUND(i.recovered * r.inc_to_disb * r.avg_ticket / 1e7, 1) FROM inc_gain i, rates r
UNION ALL
SELECT 'Underwriting SLA + nudges',  ROUND(u.recovered), ROUND(u.recovered * r.appr_to_disb),
       ROUND(u.recovered * r.appr_to_disb * r.avg_ticket / 1e7, 1) FROM uw_gain u, rates r;
