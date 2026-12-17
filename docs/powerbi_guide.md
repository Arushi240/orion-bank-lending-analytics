# Power BI build guide

Use this guide to rebuild the dashboard in Power BI Desktop. No .pbix file is supplied, because building it is
part of the assessment.

## 1. Load data
Import `data/customers.csv`, `outputs/applications_cleaned.csv` (rename the table to `applications`) and
`data/loans.csv`. Set data types: IDs as whole number, `application_date` as Date, rates as decimal.

## 2. Model (star schema)
- `customers` 1 → * `applications` on customer_id (single direction)
- `applications` 1 → 0..1 `loans` on application_id (single direction)
- Add a `Date` table: `Date = CALENDAR(DATE(2024,1,1), DATE(2025,12,31))`, mark it as a date table, and relate it to `applications[application_date]`.
- Do **not** add a direct customers → loans relationship (it creates ambiguous paths).

## 3. Calculated columns
```dax
applications[LTI] = DIVIDE(applications[requested_amount], RELATED(customers[annual_income]))
customers[Score Band] = SWITCH(TRUE(), customers[credit_score] <= 550, "<=550", customers[credit_score] <= 650, "551-650",
                               customers[credit_score] <= 750, "651-750", "751+")
applications[LTI Band] = SWITCH(TRUE(), applications[LTI] <= 0.5, "<=0.5x", applications[LTI] <= 1, "0.5-1.0x",
                                applications[LTI] <= 1.5, "1.0-1.5x", ">1.5x")
loans[Credit Loss 12m] = IF(loans[default_12m] = 1, 0.45 * loans[outstanding_12m], 0)
```

## 4. Measures
```dax
Applications      = COUNTROWS(applications)
Approved          = SUM(applications[approved])
Approval Rate     = DIVIDE([Approved], [Applications])
Funded Loans      = COUNTROWS(loans)
Funded Principal  = SUM(loans[principal])
Defaults          = SUM(loans[default_12m])
Default Rate      = DIVIDE([Defaults], [Funded Loans])
Credit Loss       = SUM(loans[Credit Loss 12m])
Loss Rate         = DIVIDE([Credit Loss], [Funded Principal])
SLA Breach Rate   = DIVIDE(SUM(applications[sla_breach]), [Applications])
Avg Decision Hrs  = AVERAGE(applications[decision_hours])
Churn Rate        = DIVIDE(SUM(customers[churn_12m]), COUNTROWS(customers))
Breach Rate vs Target = [SLA Breach Rate] - 0.576
```

## 5. What-if parameters (policy simulator)
Create **Modeling → New parameter**: `Min Score` (450–750, step 10, default 550) and `Max LTI` (0.5–5.5, step 0.25, default 2).
```dax
Loans Kept = CALCULATE([Funded Loans], FILTER(loans, RELATED(customers[credit_score]) > [Min Score Value]
                       && RELATED(applications[LTI]) <= [Max LTI Value]))
Default Rate Kept = DIVIDE(CALCULATE([Defaults], FILTER(loans, RELATED(customers[credit_score]) > [Min Score Value]
                       && RELATED(applications[LTI]) <= [Max LTI Value])), [Loans Kept])
```

## 6. Pages (match the HTML dashboard)
1. Overview  2. Credit risk (matrix visual: Score Band × LTI Band with Default Rate)  3. Operations & SLA
4. Customers (customer filters only: application filters do not propagate up to customers)  5. Policy simulator.

## 7. Validate
Your cards must match `outputs/kpi_summary.json`: 5,000 applications, 56.6% approval, 2,829 loans,
€108,715,190 principal, 13.4% default, 67.6% SLA breach, 17.9% churn.
