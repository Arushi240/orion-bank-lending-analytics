<div align="center">

# 🏦 Orion Bank Ireland — Lending Performance, Credit Risk & Decision-Speed Analytics

**An end-to-end Business Analyst capstone: from stakeholder workshop to tested, decision-ready evidence**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-data-150458?logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-model-F7931E?logo=scikitlearn&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)
![Excel](https://img.shields.io/badge/Excel-live%20formulas-217346?logo=microsoftexcel&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-guide-F2C811?logo=powerbi&logoColor=black)
![UAT](https://img.shields.io/badge/UAT-13%2F15%20pass-2a9d8f)
![Data](https://img.shields.io/badge/data-synthetic-9aa5b1)

*Fictional Irish retail bank · 5,000 loan applications · Jan 2024 – Dec 2025 · EUR*

</div>

---

## 📊 The dashboard

A single-file, offline HTML dashboard with **7 tabs, 5 filters and two interactive simulators**. To use it, open `outputs/dashboard.html` in any browser.

![Dashboard overview](outputs/charts/00_dashboard_overview.png)

<table>
<tr>
<td width="50%"><img src="outputs/charts/00_dashboard_risk.png" alt="Credit risk tab"><br><sub><b>Credit risk tab:</b> score and loan-to-income risk matrix, pricing check and vintage analysis</sub></td>
<td width="50%"><img src="outputs/charts/00_dashboard_simulator.png" alt="Policy simulator tab"><br><sub><b>Policy simulator tab:</b> back-test a minimum score and a maximum loan-to-income rule live</sub></td>
</tr>
</table>

---

## 🎯 The business problem

| ⏱️ Slow decisions | 📉 High losses | 🧩 No single view |
|:---:|:---:|:---:|
| **67.6%** of applicants wait longer than the **48-hour SLA** (average 73 h) | **13.4%** of funded loans default within 12 months (**€4.3m** loss) | Lending, Risk and Operations use **3 different KPI definitions** |

**Goal:** give the bank one trusted view of the lending funnel and evidence-based options to make decisions **faster and safer**, within Irish and EU consumer-protection rules.

---

## 🔄 How the project works

```mermaid
flowchart LR
    A[📥 Raw extract<br/>5,030 rows] --> B[🧹 Cleaning<br/>6 issue types logged]
    B --> C[🔗 Analytics dataset<br/>customers + apps + loans]
    C --> D[📐 KPIs & SQL<br/>one KPI dictionary]
    C --> E[🤖 Risk model<br/>referral only]
    D --> F[📊 HTML dashboard]
    D --> G[📗 Excel workbook]
    E --> F
    D --> H[✅ 15 automated UAT tests]
    E --> H
    H --> I[📝 Reports & deck]
```

One command, `python run_pipeline.py`, rebuilds **every** output from the raw data. Python, SQL, the Excel formulas and the dashboard all return the same figures.

---

## 💡 Key findings

### 1. Risk is predictable, but pricing ignores it

<table>
<tr>
<td width="50%"><img src="outputs/charts/03_default_by_score.png" alt="Default rate by credit score"></td>
<td width="50%"><img src="outputs/charts/04_default_by_dti.png" alt="Default rate by loan-to-income"></td>
</tr>
</table>

- Borrowers scoring **≤550 default at 46.2%**, against **5.1%** for 751+.
- Loans above **1.5× annual income default at 28.7%**.
- The average interest rate is **13.1–13.7% in every score band** (correlation with score: 0.01), so **low-risk customers subsidise high-risk ones**.

### 2. Speed is the biggest gap, and the cause is the shared queue

<table>
<tr>
<td width="50%"><img src="outputs/charts/06_decision_hours.png" alt="Decision time distribution"></td>
<td width="50%"><img src="outputs/charts/05_sla_by_channel.png" alt="SLA breach by channel"></td>
</tr>
</table>

Breach rates are almost identical across **Branch (66%), Broker (68%) and Digital app (69%)**. That points to a process-wide queue problem, not one weak channel.

### 3. A better early-warning model, used safely

<table>
<tr>
<td width="50%"><img src="outputs/charts/09_capture_curve.png" alt="Capture curve"></td>
<td width="50%"><img src="outputs/charts/11_model_drivers.png" alt="Model drivers"></td>
</tr>
</table>

| Model | AUC | Recall (defaults caught) | Loans referred |
|---|:---:|:---:|:---:|
| Original project | 0.777 | 11.5% | 2.4% |
| **Improved (chosen)** | **0.796** | **62.5%** | **27.6%** |

The referral threshold is set by the underwriting team's **review capacity (~25%)** on a separate validation quarter. The model **only refers** applications to a human underwriter and never declines anyone (GDPR Art. 22; credit scoring is high-risk under the **EU AI Act**).

> ⚠️ **Open finding, reported rather than hidden:** referral rates differ by region (ratio **0.60** against the 0.80 four-fifths guideline). Compliance must review this before go-live. It is UAT12, the one failing test.

---

## ✅ Recommendations

<table>
<tr>
<th width="50%">1️⃣ Tighter credit policy (pilot)</th>
<th width="50%">2️⃣ TO-BE decision queue</th>
</tr>
<tr>
<td>

Refer applications with **score ≤ 550** or a **loan > 2.0× income**.

| | Back-test result |
|---|---|
| Default rate | **13.4% → 8.5%** |
| Net benefit | **≈ +€662k / year** |
| Loans kept | **83.8%** |

</td>
<td>

Completeness check at intake → risk-based routing → **escalation at 36 h**.

<img src="outputs/charts/10_sla_scenarios.png" alt="SLA scenarios">

A **20–25% faster** process meets the target of **10 points fewer breaches**.

</td>
</tr>
</table>

```mermaid
flowchart TD
  A[Application received] --> B{Complete at intake?}
  B -->|No| C[Request missing items<br/>clock paused] --> A
  B -->|Yes| D[Early-warning score + policy rules]
  D -->|Low risk| E[Standard queue · SLA timer]
  D -->|Referred| F[Senior underwriter review]
  E -->|36 h, no decision| H[Escalate to team lead] --> E
  E --> G[Human decision + reason code]
  F --> G
  G --> I[Notify · log · monthly monitoring]
```

**Decision requested:** an **8-week pilot in Munster** (the highest default rate, 16.3%), with the other regions as a matched control group.

---

## 📁 What's inside

```
├── run_pipeline.py          ← one command rebuilds everything
├── data/                    ← customers, applications, loans + raw extract with seeded errors
├── src/                     ← cleaning · analytics · risk_model · charts · uat · builders · config
├── sql/                     ← MySQL schema, data-quality checks, 13 analytical queries
├── docs/                    ← all business-analysis deliverables (below)
└── outputs/
    ├── dashboard.html               ← 7-tab interactive dashboard
    ├── orion_lending_dashboard.xlsx ← live formulas + policy simulator
    ├── presentation_deck.pptx       ← 8-slide, 5-minute stakeholder deck with speaker notes
    ├── executive_summary.md · model_report.md · data_quality_report.md
    ├── uat_results.csv · kpi_tables.xlsx · charts/
    └── analytics_dataset.csv · applications_cleaned.csv · quarantine.csv
```

### 📚 Business-analysis deliverables

| | Document | What it shows |
|:---:|---|---|
| 📋 | [BRD](docs/01_business_requirements_BRD.md) | Problem, SMART objectives, scope, 8 business requirements (MoSCoW) |
| ⚙️ | [FRD](docs/02_functional_requirements_FRD.md) | Functional and non-functional requirements, dashboard pages |
| 👥 | [Stakeholders & RACI](docs/03_stakeholders_and_RACI.md) | Register, power/interest grid, RACI, workshop with 5 resolved conflicts |
| 🔀 | [Process maps](docs/04_process_maps.md) | SIPOC, AS-IS/TO-BE, root-cause analysis, pilot design |
| 📖 | [Data dictionary](docs/05_data_dictionary.md) · [KPI dictionary](docs/06_kpi_definitions.md) | Every field and every agreed KPI formula |
| 💶 | [Business case](docs/07_business_case.md) | Five options compared, costs, benefits, sensitivity |
| ⚠️ | [Risk register](docs/08_risk_register.md) | RAID log with scores, owners and mitigations |
| ⚖️ | [Regulation & ethics](docs/09_regulatory_and_ethics.md) | GDPR, EU AI Act, CBI Consumer Protection Code, Central Credit Register |
| 🎤 | [Presentation outline](docs/10_presentation_outline.md) | 5-minute talk plan and likely questions |
| 🗂️ | [Agile backlog](docs/agile_backlog.csv) · [Traceability matrix](docs/traceability_matrix.csv) | User stories → requirements → UAT tests |
| 📈 | [Power BI guide](docs/powerbi_guide.md) | Star schema, DAX measures, what-if parameters |

---

## 🚀 Run it yourself

```bash
pip install -r requirements.txt
python run_pipeline.py
```

Then open **`outputs/dashboard.html`**. To open a tab directly, add a link ending, for example `dashboard.html#tab-sim` or `#tab-risk`.

**SQL (optional):** run `sql/01_schema_and_data.sql`, then `02_data_quality_checks.sql` and `03_analysis_queries.sql` in MySQL 8.

**Assumptions** live in [`src/config.py`](src/config.py): LGD 45%, cost of funds 4%, SLA 48 h, review capacity 25%, fairness ratio 0.80. Change one and re-run to see its effect everywhere.

---

## 🧪 Quality: automated UAT

| Area | Tests | Result |
|---|---|:---:|
| Data cleaning and reconciliation | Duplicates, orphans, keys, approved = funded, totals | ✅ 5 / 5 |
| KPI definitions | Approval, default denominator, 48 h boundary, churn denominator | ✅ 4 / 4 |
| Risk model | No leakage, chronological split, beats baseline | ✅ 3 / 3 |
| Dashboard reconciliation | Embedded data = KPI totals | ✅ 1 / 1 |
| Fairness | Referral-rate parity by region / segment | ❌ open finding |
| Production security | Access control, audit log, encryption | ⏸️ deferred |

<details>
<summary><b>🔧 What was improved from the original project</b></summary>

| Area | Original | This version |
|---|---|---|
| Context | Generic bank, INR | Irish retail bank, EUR, Irish regions, broker channel, Irish/EU regulation |
| Data cleaning | 2 issue types | 6 issue types, rule-by-rule log, quarantine, reconciliation |
| Model | Recall 10%, no threshold logic | Recall 62.5%, capacity-based threshold, challenger model, odds ratios |
| Fairness | Not tested | Referral rate, recall and FPR by region and segment |
| New analysis | – | Risk matrix, pricing check, vintage, expected loss, profitability |
| Decision support | – | Policy simulator (HTML + Excel), SLA what-if, business case |
| Excel | Static | Live formulas with a Python check column |
| SQL | 5 queries | Constraints, view, data-quality checks, 13 queries (CTEs, window functions) |
| UAT | 8 tests, "Not run" | 15 automated tests linked to requirements |

</details>

---

## ⚠️ Limitations

Synthetic data. Outcomes are observed **only for funded loans** (no reject inference). The 12-month economics are simplified. The findings are **associations, not causes**, and the targets are proposals to test in a pilot. The model is for **referral only** and must never make credit decisions on its own.

<div align="center">
<sub>Built as a Business Analyst capstone project · data is synthetic and for education only · Orion Bank Ireland is fictional</sub>
</div>
