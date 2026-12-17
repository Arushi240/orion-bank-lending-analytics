# Functional Requirements Document (FRD) — v2.0

Each functional requirement (FR) traces to a business requirement (BR) and to UAT tests (see `traceability_matrix.csv`).

| ID | BR | Functional requirement | Acceptance (UAT) |
|---|---|---|---|
| FR01 | BR01 | Import customers, applications and loans. Apply cleaning rules DQ01–DQ07: remove exact duplicates, standardise product labels, parse DD/MM/YYYY dates, set missing channel to `Unknown`, recalculate the SLA flag from hours, quarantine orphan or invalid rows. Write a data-quality log and reconcile to the system of record. | UAT01–UAT04 |
| FR02 | BR02 | Calculate KPIs with fixed denominators: approval = approved ÷ applications; default = defaults ÷ funded loans; loss = LGD × balance at month 12 for defaulted loans. All KPIs recalculate when filtered by year, region, segment, product and channel. Show blank, not 0%, when a denominator is zero. | UAT05, UAT06, UAT13, UAT15 |
| FR03 | BR03 | Breach = decision hours > 48 (exactly 48 is compliant). Show breach rate, average and distribution of hours by channel and product. Provide a what-if control for % reduction in handling time. | UAT07 |
| FR04 | BR04 | Churn = churned customers ÷ customers. Never count loans as customers. Break down by segment, tenure band, region and lending outcome (declined / repaying / defaulted). | UAT08 |
| FR05 | BR05 | Train a logistic regression on pre-decision features only (credit score, loan-to-income, income, amount, tenure, term, product, segment). Use a chronological split (train to 30 Jun 2025, test H2 2025). Set the threshold on Q2-2025 validation data within the 25% review capacity. Report AUC, precision, recall, referral rate and capture curve, and compare with the original baseline. The output is a **referral flag**, never a decision. | UAT09–UAT11 |
| FR06 | BR06 | The production design specifies role-based access (Risk / Ops / Exec views), an audit log of model scores and overrides, encryption at rest and in transit, 7-year retention aligned to lending records, and pseudonymised analytics extracts. | UAT14 (deferred) |
| FR07 | BR07 | Report referral rate, recall and false-positive rate by region and segment. Flag a group whose ratio of lowest to highest referral rate is below 0.80 for Compliance review. | UAT12 |
| FR08 | BR08 | Policy simulator: inputs are minimum credit score, maximum loan-to-income, LGD and cost of funds. Outputs are loans kept, default rate before and after, defaults avoided, good loans lost, loss avoided, interest forgone, funding saved and net 12-month benefit. The Excel version uses live formulas. | Reconciled: Excel = Python = SQL Q12 |

## Non-functional requirements
| ID | Requirement | Status |
|---|---|---|
| NFR01 | Dashboard opens offline as a single HTML file and responds to a filter change in under 1 second for 5,000 rows | Met (prototype) |
| NFR02 | Accessible: text labels on every chart, colour never the only signal, printable layout | Met (prototype) |
| NFR03 | Reproducible: one command (`python run_pipeline.py`) rebuilds every output from raw data | Met |
| NFR04 | Daily refresh in production; data latency under 24 hours | Production design |
| NFR05 | No personal identifiers in analytics outputs | Met (synthetic IDs only) |

## Dashboard pages
1. **Overview:** KPI cards, monthly trend, approval by region, principal by product, key messages.
2. **Credit risk:** default by score band and loan-to-income band, risk matrix heat map, pricing check, vintage, loss by product.
3. **Operations & SLA:** breach by channel, decision-time distribution, TO-BE what-if, SLA by product.
4. **Customers:** churn by segment, tenure, region and lending outcome.
5. **Policy simulator:** interactive back-test of credit rules.
6. **Model & fairness:** model comparison, capture curve, drivers, fairness table, governance statement.
7. **Data quality & UAT:** cleaning log, reconciliation, acceptance tests.
