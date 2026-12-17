# Orion Bank Ireland — Lending Performance, Credit Risk & Decision-Speed Analytics
**Business Analyst capstone project** · fictional Irish retail bank · synthetic data · EUR

An end-to-end business-analysis project. It runs from stakeholder requirements through data cleaning, SQL,
KPIs, an interactive dashboard, an explainable risk model with fairness checks, process redesign and a
business case, to automated user-acceptance testing.

## Quick start
```
pip install -r requirements.txt
python run_pipeline.py
```
Then open **`outputs/dashboard.html`** in any browser. It works offline, as a single file.

## What's inside
| Folder / file | Contents |
|---|---|
| `docs/` | BRD, FRD, stakeholders & RACI (with workshop conflicts), process maps (AS-IS/TO-BE, SIPOC, root cause, pilot), data dictionary, KPI dictionary, business case, risk register (RAID), Irish/EU regulation & ethics, presentation outline, agile backlog, traceability matrix, Power BI guide |
| `data/` | `customers.csv`, `applications.csv` (system of record), `loans.csv`, `applications_raw.csv` (5,030 rows with 6 seeded data-quality issues) |
| `src/` | Python modules: `cleaning`, `analytics`, `risk_model`, `charts`, `uat`, `build_excel`, `build_sql`, `build_dashboard`, `reports`, `config` (all business assumptions in one place) |
| `sql/` | `01_schema_and_data.sql` (MySQL 8, constraints + view), `02_data_quality_checks.sql`, `03_analysis_queries.sql` (13 queries: CTEs, window functions, risk matrix, vintage, policy back-test) |
| `outputs/` | `presentation_deck.pptx` (8-slide, 5-minute stakeholder deck with speaker notes), `dashboard.html` (7-tab interactive dashboard), `orion_lending_dashboard.xlsx` (live formulas + policy simulator), `executive_summary.md`, `model_report.md`, `data_quality_report.md`, `uat_results.csv`, `kpi_tables.xlsx`, `charts/` (11 PNGs), cleaned and analytics datasets |

## Headline results
| Metric | Value |
|---|---|
| Applications / approval rate | 5,000 / 56.6% |
| Funded loans / principal | 2,829 / €108.7m |
| 12-month default rate / credit loss | 13.4% / €4.32m |
| Decisions over the 48h SLA | 67.6% (average 73h) |
| Model recall (baseline → improved) | 11.5% → 62.5% (AUC 0.777 → 0.796), referring 27.6% of loans |
| Best credit policy (back-test) | Score > 550 and loan-to-income ≤ 2.0× → default 8.5%, ≈ +€662k a year |
| UAT | 13 pass · 1 fail (regional fairness, an open finding) · 1 deferred (production security) |

## What changed from the original Project 2
| Area | Original | This version |
|---|---|---|
| Context | Generic bank, INR, North/South/East/West | **Irish retail bank**, EUR, Irish regions, broker channel, Irish/EU regulation (GDPR, EU AI Act, CBI Consumer Protection Code, Central Credit Register) |
| Data cleaning | 2 issues (duplicates, missing channel) | **6 issue types** with a rule-by-rule log, quarantine file and reconciliation to the system of record |
| Model | 4 features; recall **10%**; no threshold logic | Loan-to-income and more features, class weighting, **threshold set by underwriting capacity** on a separate validation quarter, challenger model, capture curve, odds ratios; recall **62.5%** |
| Fairness | Not tested | Referral rate, recall and false-positive rate by region and segment; four-fifths rule; reported honestly |
| New analysis | – | Risk matrix (score × loan-to-income), **pricing check** (rates are not risk-based), vintage analysis, expected loss, 12-month profitability, churn by outcome |
| Decision support | – | **Credit policy simulator** (HTML and live Excel formulas), **SLA what-if**, options analysis and business case |
| Dashboard | Basic | 7 tabs, 5 filters, offline single file, interactive simulators, model and UAT tabs |
| Excel | Static | Live COUNTIFS/AVERAGEIFS/SUMIFS formulas, Python check column, charts, input-driven simulator |
| SQL | 5 simple queries | Constraints, view, data-quality checks, 13 analytical queries (CTEs, window functions), validated against Python |
| UAT | 8 tests "Not run" | **15 automated tests** with expected vs. actual, linked to BR/FR in a traceability matrix |
| BA documents | BRD, FRD, short process map | Plus stakeholder register, power/interest grid, RACI, workshop conflicts, SIPOC, root cause, pilot design, KPI dictionary, business case, RAID log, regulatory analysis, presentation plan |

## Business assumptions
These are set in `src/config.py`: LGD 45%, cost of funds 4%, SLA 48h, review capacity 25%, fairness ratio
0.80. Change one and re-run to see the effect on every output.

## Limitations
The data is synthetic. Outcomes are observed only for funded loans, so there is no reject inference. The
12-month economics are simplified. The findings are associations, not causes, and the targets are proposals to
test in a pilot. The model is for referral only and must never make credit decisions on its own.
