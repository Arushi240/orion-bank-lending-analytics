# Data dictionary

All data is synthetic. Amounts are in EUR. Grain: one customer → one application → zero or one loan.

## data/customers.csv (5,000 rows, key `customer_id`)
| Field | Type | Description | Valid values |
|---|---|---|---|
| customer_id | int | Synthetic customer key | 1–5000, unique |
| region | text | Customer's region | Dublin, Munster, Connacht, Leinster & Border |
| segment | text | Employment / customer segment | PAYE Employee, Self-employed, Mass Market |
| tenure_years | int | Years as a bank customer | 1–15 |
| annual_income | int | Gross annual income, EUR | > 0 |
| credit_score | int | Internal bureau-style score (higher = lower risk) | 450–850 |
| churn_12m | 0/1 | 1 = customer closed their relationship within 12 months | 0, 1 |

## data/applications.csv (5,000 rows, key `application_id`) — system-of-record reference
| Field | Type | Description |
|---|---|---|
| application_id | int | Application key (unique) |
| customer_id | int | FK → customers |
| application_date | date | Date received (ISO YYYY-MM-DD), Jan 2024 – Dec 2025 |
| product | text | Personal, Car Finance, Home Improvement |
| requested_amount | int | Amount requested, EUR |
| channel | text | Branch, Digital App, Broker (`Unknown` after cleaning when missing) |
| decision_hours | int | Hours from application to decision |
| approved | 0/1 | 1 = approved and funded |
| sla_breach | 0/1 | 1 = decision_hours > 48 |

## data/applications_raw.csv (5,030 rows) — raw extract used for the cleaning exercise
Same fields as above, with seeded issues: 25 exact duplicates, 20 inconsistent product labels, 20 dates in
DD/MM/YYYY, 20 missing channels, 12 SLA flags inconsistent with hours, 5 orphan customer IDs.

## data/loans.csv (2,829 rows, key `loan_id`)
| Field | Type | Description |
|---|---|---|
| loan_id | int | Loan key |
| application_id | int | FK → applications (one loan per approved application) |
| customer_id | int | FK → customers |
| principal | int | Amount funded, EUR (equals requested amount) |
| interest_rate | decimal | Annual nominal rate (e.g. 0.1263 = 12.63%) |
| term_months | int | 12, 24, 36 or 60 |
| default_12m | 0/1 | 1 = defaulted within 12 months (simulated) |
| outstanding_12m | int | Balance at month 12, EUR (simulated) |

## Derived fields (outputs/analytics_dataset.csv)
| Field | Formula |
|---|---|
| month / quarter / year | From application_date |
| dti (loan-to-income) | requested_amount ÷ annual_income |
| score_band | ≤550, 551–650, 651–750, 751+ |
| dti_band | ≤0.5×, 0.5–1.0×, 1.0–1.5×, >1.5× |
| tenure_band | 0–3, 4–7, 8–11, 12+ years |
| funded | 1 if a loan exists |
| avg_balance_12m | (principal + outstanding_12m) ÷ 2 |
| interest_income_12m | avg_balance_12m × interest_rate |
| funding_cost_12m | avg_balance_12m × 4% |
| credit_loss_12m | 45% × outstanding_12m if defaulted, else 0 |
| net_contribution_12m | interest income − funding cost − credit loss |
