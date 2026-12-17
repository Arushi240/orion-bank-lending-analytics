# Business Requirements Document (BRD) — v2.0

| Item | Detail |
|---|---|
| Project | Lending Performance, Credit Risk & Decision-Speed Analytics |
| Organisation | Orion Bank Ireland (fictional retail bank) |
| Sponsor | Head of Consumer Lending |
| Business Analyst | *your name* |
| Status | Draft for sponsor sign-off — UAT complete, 1 open fairness finding |
| Data | Synthetic: 5,000 applications (Jan 2024 – Dec 2025), 2,829 funded loans, EUR |

## 1. Background and problem statement
Orion Bank Ireland lends unsecured personal loans, car finance and home-improvement loans through branches, a
digital app and broker partners. Lending, Risk and Operations each report from their own spreadsheets, using
different definitions. As a result:

- **Decisions are slow.** About two-thirds of applicants wait more than 48 hours, which loses customers to faster
  lenders and brokers.
- **Default losses are higher than appetite,** and nobody can say which customers drive them.
- **Pricing does not reflect risk,** so low-risk customers effectively subsidise high-risk ones.
- **Churn is reported quarterly with no explanation.**

The bank needs one trusted view of the lending funnel, from application to decision to loan to 12-month
outcome. It also needs evidence-based options to improve speed and credit quality while meeting Irish and EU
consumer-protection obligations.

## 2. Business objectives (SMART; proposed targets, to be validated in a pilot)
| ID | Objective | Baseline | Target | By |
|---|---|---|---|---|
| OBJ1 | Reduce the share of decisions taking over 48h | 67.6% | ≤ 57.6% (−10 pp) | 90 days after the queue redesign |
| OBJ2 | Reduce the 12-month default rate on new lending | 13.4% | ≤ 10.0% | Next 2 origination quarters |
| OBJ3 | Catch more future defaults before funding | 11.5% recall (current model) | ≥ 50% recall, referring ≤ 25–30% of loans | Model go-live |
| OBJ4 | One set of agreed KPI definitions used by every team | 3 versions | 1 signed-off KPI dictionary | Sprint 2 |
| OBJ5 | Explain customer churn | None | Agreed driver data list and collection plan | Phase 2 |

## 3. Scope
**In scope:** application, customer and loan data; data-quality rules; KPI definitions; interactive dashboard
(HTML, Excel, Power BI design); SQL data model; early-warning risk model used for **referral only**; credit-policy
and SLA what-if scenarios; process redesign; UAT.

**Out of scope:** live underwriting system changes; automated approval or decline; collections; real
customer data; regulatory sign-off (Compliance owns that); pricing changes (the project recommends a review only).

## 4. Stakeholders (summary — full register and RACI in `03_stakeholders_and_RACI.md`)
Sponsor (Head of Consumer Lending), Chief Risk Officer delegate (credit-risk lead), Head of Lending Operations,
Finance business partner, Compliance & Data Protection Officer, Broker-channel manager, Digital product owner,
Data engineering lead, QA lead, and customers (represented through complaints and NPS data).

## 5. Business requirements
| ID | Requirement | Owner | Priority (MoSCoW) |
|---|---|---|---|
| BR01 | Application, customer and loan records reconcile, with every data-quality issue logged and explained | Data engineering | Must |
| BR02 | Approval, default, loss and volume KPIs by region, segment, product, channel and month, using agreed denominators | Credit-risk lead | Must |
| BR03 | Identify decisions over 48 hours, show where the queue builds up, and model the effect of process changes | Operations lead | Must |
| BR04 | Report 12-month customer churn by segment, tenure and lending outcome | Sponsor | Should |
| BR05 | Early-warning model that refers high-risk applications to a human underwriter within review capacity | Credit-risk lead | Should |
| BR06 | Production design protects customer data (role-based access, audit logging, encryption, GDPR) | DPO | Must (prod) |
| BR07 | Model and policy outputs are checked for unfair differences between customer groups before go-live | Compliance | Must |
| BR08 | Back-test proposed credit-policy rules (minimum score, maximum loan-to-income) showing benefit and customers affected | Credit-risk lead + Finance | Should |

## 6. Assumptions and constraints
- Synthetic data. Every customer has one application, and every approved application has one funded loan.
- 12-month outcomes are simulated and fully observed. Outcomes exist **only for funded loans**, so declined
  applicants' outcomes are unknown (reject-inference limitation).
- Economic assumptions (owned by Finance): LGD 45%, cost of funds 4%, interest income on average balance.
- Underwriting can manually review about 25% of funded volume (Operations constraint), which sets the model's referral capacity.
- Region and channel must not be used as model inputs (Compliance constraint).

## 7. Success criteria and acceptance
All UAT tests pass, or have an agreed resolution. KPI totals reconcile to source (UAT02, UAT13, UAT15). Every
denominator is documented. No automated declines. Sponsor and Compliance sign off. **Open item:** UAT12
(regional referral-rate parity 0.60 < 0.80) must be investigated before the model goes live.

## 8. Risks (top 5 — full register in `08_risk_register.md`)
Model bias between regions; reject-inference bias; stakeholder resistance to stricter policy (broker volumes);
data-quality issues in source capture (missing channel); over-reliance on synthetic findings.

## 9. Sign-off
| Role | Name | Decision | Date |
|---|---|---|---|
| Sponsor | | | |
| Credit-risk lead | | | |
| Compliance / DPO | | | |
