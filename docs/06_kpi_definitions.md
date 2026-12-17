# KPI dictionary (agreed definitions)

Signed off in the requirements workshop (conflicts C4 and C5). Every tool (Python, SQL, Excel, HTML, Power BI) uses these formulas.

| KPI | Definition | Numerator | Denominator | Owner | Baseline |
|---|---|---|---|---|---|
| Applications | Count of cleaned applications | – | – | Operations | 5,000 |
| Approval rate | Share of applications approved | approved = 1 | All applications | Credit risk | 56.6% |
| Funded principal | Sum of principal on funded loans | – | – | Finance | €108.7m |
| 12-month default rate | Share of funded loans that defaulted within 12 months | default_12m = 1 | Funded loans | Credit risk | 13.4% |
| Credit loss (12m) | LGD × balance at month 12, for defaulted loans | – | – | Finance | €4.32m |
| Loss rate | Credit loss ÷ funded principal | Credit loss | Funded principal | Finance | 4.0% |
| SLA breach rate | Share of decisions taking more than 48 hours (exactly 48h is compliant) | decision_hours > 48 | All applications | Operations | 67.6% |
| Average decision hours | Mean hours from application to decision | – | – | Operations | 73.1h |
| Churn rate | Share of customers who left within 12 months | churn_12m = 1 | Customers (not loans) | Sponsor | 17.9% |
| Referral rate | Share of funded loans flagged by the model for senior review | flag = 1 | Scored loans | Credit risk | 27.6% (hold-out) |
| Model recall | Share of actual defaults that the model flagged | flagged and defaulted | All defaults | Credit risk | 62.5% (hold-out) |
| Referral-rate parity | Lowest group referral rate ÷ highest group referral rate | – | – | Compliance | Region 0.60 / Segment 0.83 |
| Net 12-month benefit (policy) | Loss avoided − interest forgone + funding cost saved | – | – | Finance | +€662k (score > 550, LTI ≤ 2.0×) |

## Rules
- A rate whose denominator is zero shows blank, not 0%.
- Filters on application attributes (region, product, channel) apply to every KPI. Churn is a customer
  attribute, which is safe here because customer to application is 1:1.
- Default, loss and margin KPIs only exist for funded loans.
