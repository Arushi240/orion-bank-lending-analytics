# Stakeholder analysis, RACI and requirements workshop

## 1. Stakeholder register
| Stakeholder | Interest | Influence | Main concern | Engagement approach |
|---|---|---|---|---|
| Head of Consumer Lending (Sponsor) | High | High | Grow good lending; meet the SLA | Manage closely: fortnightly steering, sign-off |
| Credit-risk lead (CRO delegate) | High | High | Lower defaults; model governance | Manage closely: own KPI definitions, model review |
| Head of Lending Operations | High | Medium | Queue, staffing, review capacity | Keep involved: process workshops, TO-BE pilot owner |
| Finance business partner | Medium | High | Margin, loss, cost of funds assumptions | Keep satisfied: validate economics, business case |
| Compliance & DPO | Medium | High | GDPR, Consumer Protection Code, EU AI Act, fairness | Keep satisfied: governance checkpoints, UAT12 owner |
| Broker-channel manager | High | Medium | Stricter policy may reduce broker volumes | Keep informed and consult: show impact by channel |
| Digital product owner | Medium | Medium | App journey, completeness checks at intake | Keep informed: backlog items for intake validation |
| Data engineering lead | Medium | Medium | Source fixes (missing channel), pipelines | Keep informed: data-quality log, quarantine file |
| Underwriters | High | Low | Workload from referrals; clear reasons | Keep informed: referral reasons, capacity limit |
| Customers | High | Low | Fast, fair, explainable decisions | Represented through complaints, NPS and the Compliance review |

## 2. Power / interest grid
```
 High influence │ Keep satisfied:          │ Manage closely:
                │ Finance, Compliance/DPO  │ Sponsor, Credit-risk lead
                ├──────────────────────────┼──────────────────────────────
 Low influence  │ Monitor:                 │ Keep informed:
                │ (none)                   │ Operations, Broker mgr, Digital PO,
                │                          │ Data eng., Underwriters, Customers
                └──────────────────────────┴──────────────────────────────
                       Low interest                High interest
```

## 3. RACI matrix (R = Responsible, A = Accountable, C = Consulted, I = Informed)
| Deliverable | Sponsor | Credit risk | Operations | Finance | Compliance/DPO | Data eng. | BA | QA |
|---|---|---|---|---|---|---|---|---|
| BRD / FRD | A | C | C | C | C | I | R | I |
| KPI definitions | I | A | C | C | C | I | R | C |
| Data cleaning and data-quality log | I | I | I | I | I | A | R | C |
| Dashboard | A | C | C | C | I | C | R | C |
| Risk model and threshold | I | A | C | I | C | C | R | C |
| Fairness review | I | C | I | I | A | I | R | C |
| Policy back-test and business case | A | R | I | C | C | I | R | I |
| TO-BE process and pilot | A | I | R | I | C | I | R | I |
| UAT execution and sign-off | A | C | C | C | C | I | R | R |

## 4. Mock requirements workshop — notes
**Attendees:** Sponsor, Credit risk, Operations, Broker manager, Compliance, BA (facilitator).
**Technique:** current-state walkthrough, then "5 Whys" on the SLA problem, then MoSCoW prioritisation.

| # | Conflict raised | Positions | Resolution / decision |
|---|---|---|---|
| C1 | **Speed vs. control** | Operations wants faster decisions; Credit risk fears more defaults if checks are cut. | Speed comes from removing *waiting* (rework, queue), not from removing checks. The model refers riskier cases to senior underwriters, so the simple cases move faster. |
| C2 | **Stricter policy vs. broker volume** | Broker manager says a score or loan-to-income cut-off will hurt partners. Credit risk wants the cut-off. | Back-test impact by channel; pilot in one region first; Finance compares net benefit after lost volume. |
| C3 | **Model accuracy vs. fairness** | Credit risk wants the most accurate model. Compliance will not use region and wants parity checks. | Region and channel excluded. Referral-only use. Fairness test (UAT12) must be resolved before go-live. |
| C4 | **Definition of "default rate"** | Finance used defaults ÷ all applications; Risk used defaults ÷ funded loans. | Agreed: funded loans with an observed outcome (FR02). Recorded in the KPI dictionary. |
| C5 | **What counts as an SLA breach?** | Operations counted ≥ 48h; Sponsor's policy says "within 48h". | Agreed: breach only when > 48h; exactly 48h is compliant (UAT07). |

**Actions:** BA to publish the KPI dictionary (done, `06_kpi_definitions.md`). Credit risk to approve the
threshold rule. Operations to confirm review capacity (25%). Compliance to review the fairness results.
