-- Data-quality checks on the raw extract and the cleaned tables (MySQL 8). Each query should be read with
-- the matching rule in outputs/data_quality_report.md.
USE orion_lending;

-- DQ00 Row count received
SELECT COUNT(*) AS raw_rows FROM applications_raw;

-- DQ01 Exact duplicate rows (groups appearing more than once)
SELECT COUNT(*) AS duplicate_groups, SUM(n - 1) AS surplus_rows
FROM (SELECT COUNT(*) AS n FROM applications_raw
      GROUP BY application_id, customer_id, application_date, product, requested_amount,
               channel, decision_hours, approved, sla_breach
      HAVING COUNT(*) > 1) d;

-- DQ02 Product labels that are not in the agreed list exactly
SELECT product, COUNT(*) AS n FROM applications_raw
WHERE product NOT IN ('Home Improvement', 'Car Finance', 'Personal') GROUP BY product;

-- DQ03 Dates not in ISO YYYY-MM-DD format
SELECT application_date, COUNT(*) AS n FROM applications_raw
WHERE application_date NOT REGEXP '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' GROUP BY application_date;

-- DQ04 Missing channel
SELECT COUNT(*) AS missing_channel FROM applications_raw WHERE channel IS NULL OR channel = '';

-- DQ05 SLA flag inconsistent with the 48-hour rule
SELECT COUNT(*) AS inconsistent_sla FROM applications_raw
WHERE CAST(sla_breach AS UNSIGNED) <> (CAST(decision_hours AS UNSIGNED) > 48);

-- DQ06 Orphan customer IDs (no customer record)
SELECT r.application_id, r.customer_id FROM applications_raw r
LEFT JOIN customers c ON c.customer_id = CAST(r.customer_id AS UNSIGNED)
WHERE c.customer_id IS NULL;

-- Reconciliation of cleaned tables
SELECT (SELECT COUNT(*) FROM applications)                         AS applications,
       (SELECT SUM(approved) FROM applications)                    AS approved,
       (SELECT COUNT(*) FROM loans)                                AS funded_loans,
       (SELECT COUNT(*) FROM loans l LEFT JOIN applications a
               ON a.application_id = l.application_id WHERE a.application_id IS NULL) AS orphan_loans,
       (SELECT COUNT(*) FROM loans l JOIN applications a
               ON a.application_id = l.application_id WHERE a.approved = 0) AS loans_without_approval;
