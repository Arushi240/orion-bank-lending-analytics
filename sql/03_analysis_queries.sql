-- Business questions answered in SQL (MySQL 8: CTEs and window functions). Results should match
-- outputs/kpi_summary.json and the dashboard.
USE orion_lending;

-- Q1 Headline KPIs
SELECT COUNT(*)                                   AS applications,
       ROUND(AVG(approved), 4)                    AS approval_rate,
       SUM(funded)                                AS funded_loans,
       SUM(principal)                             AS funded_principal_eur,
       ROUND(SUM(default_12m) / SUM(funded), 4)   AS default_rate,
       ROUND(AVG(sla_breach), 4)                  AS sla_breach_rate,
       ROUND(AVG(decision_hours), 2)              AS avg_decision_hours,
       ROUND(AVG(churn_12m), 4)                   AS churn_rate
FROM v_applications;

-- Q2 Monthly volume with running total and month-on-month change
WITH m AS (
  SELECT DATE_FORMAT(application_date, '%Y-%m') AS month, COUNT(*) AS applications, SUM(funded) AS funded
  FROM v_applications GROUP BY DATE_FORMAT(application_date, '%Y-%m')
)
SELECT month, applications, funded,
       SUM(applications) OVER (ORDER BY month)                      AS running_applications,
       applications - LAG(applications) OVER (ORDER BY month)       AS mom_change
FROM m ORDER BY month;

-- Q3 Approval rate by region, ranked
SELECT region, COUNT(*) AS applications, ROUND(AVG(approved), 4) AS approval_rate,
       RANK() OVER (ORDER BY AVG(approved) DESC) AS approval_rank
FROM v_applications GROUP BY region;

-- Q4 Default rate by credit-score band (funded loans only) with share of book
SELECT score_band, COUNT(*) AS loans, ROUND(AVG(default_12m), 4) AS default_rate,
       ROUND(COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS share_of_loans
FROM v_applications WHERE funded = 1 GROUP BY score_band ORDER BY MIN(credit_score);

-- Q5 Risk matrix: credit-score band x loan-to-income band (default rate and count)
SELECT score_band, dti_band, COUNT(*) AS loans, ROUND(AVG(default_12m), 4) AS default_rate
FROM v_applications WHERE funded = 1 GROUP BY score_band, dti_band
ORDER BY CASE score_band WHEN '<=550' THEN 1 WHEN '551-650' THEN 2 WHEN '651-750' THEN 3 ELSE 4 END,
         CASE dti_band WHEN '<=0.5x' THEN 1 WHEN '0.5-1.0x' THEN 2 WHEN '1.0-1.5x' THEN 3 ELSE 4 END;

-- Q6 Is pricing risk-based? Average rate and default rate by score band
SELECT score_band, ROUND(AVG(interest_rate), 4) AS avg_rate, ROUND(AVG(default_12m), 4) AS default_rate
FROM v_applications WHERE funded = 1 GROUP BY score_band ORDER BY MIN(credit_score);

-- Q7 Product performance with 12-month credit loss (LGD 45%)
SELECT product, COUNT(*) AS loans, SUM(principal) AS principal_eur, ROUND(AVG(default_12m), 4) AS default_rate,
       ROUND(0.45 * SUM(CASE WHEN default_12m = 1 THEN outstanding_12m ELSE 0 END), 0) AS credit_loss_eur
FROM v_applications WHERE funded = 1 GROUP BY product ORDER BY default_rate DESC;

-- Q8 Vintage: default rate by origination quarter
SELECT CONCAT(YEAR(application_date), '-Q', QUARTER(application_date)) AS vintage, COUNT(*) AS loans,
       ROUND(AVG(default_12m), 4) AS default_rate
FROM v_applications WHERE funded = 1 GROUP BY vintage ORDER BY vintage;

-- Q9 SLA performance by channel and product
SELECT channel, product, COUNT(*) AS applications, ROUND(AVG(sla_breach), 4) AS breach_rate,
       ROUND(AVG(decision_hours), 1) AS avg_hours
FROM v_applications GROUP BY channel, product ORDER BY breach_rate DESC;

-- Q10 Decision-time distribution in 24-hour buckets
SELECT CONCAT(FLOOR(decision_hours / 24) * 24, '-', FLOOR(decision_hours / 24) * 24 + 23, 'h') AS bucket,
       COUNT(*) AS applications
FROM v_applications GROUP BY FLOOR(decision_hours / 24) ORDER BY FLOOR(decision_hours / 24);

-- Q11 Churn by segment and tenure
SELECT segment,
       CASE WHEN tenure_years <= 3 THEN '0-3 yrs' WHEN tenure_years <= 7 THEN '4-7 yrs'
            WHEN tenure_years <= 11 THEN '8-11 yrs' ELSE '12+ yrs' END AS tenure_band,
       COUNT(*) AS customers, ROUND(AVG(churn_12m), 4) AS churn_rate
FROM v_applications GROUP BY segment, tenure_band ORDER BY segment, tenure_band;

-- Q12 Credit policy back-test: keep loans with score > 550 AND loan-to-income <= 2.0x
SELECT SUM(CASE WHEN credit_score > 550 AND dti <= 2.0 THEN 1 ELSE 0 END)                     AS loans_kept,
       ROUND(AVG(CASE WHEN credit_score > 550 AND dti <= 2.0 THEN 1 ELSE 0 END), 4)            AS share_kept,
       ROUND(SUM(CASE WHEN credit_score > 550 AND dti <= 2.0 THEN default_12m END)
             / SUM(CASE WHEN credit_score > 550 AND dti <= 2.0 THEN 1 END), 4)                 AS default_rate_kept,
       SUM(CASE WHEN NOT (credit_score > 550 AND dti <= 2.0) THEN default_12m ELSE 0 END)      AS defaults_avoided
FROM v_applications WHERE funded = 1;

-- Q13 Top 10 largest loans that defaulted (for case review)
SELECT loan_id, product, region, credit_score, dti, principal, outstanding_12m
FROM v_applications WHERE default_12m = 1 ORDER BY outstanding_12m DESC LIMIT 10;
