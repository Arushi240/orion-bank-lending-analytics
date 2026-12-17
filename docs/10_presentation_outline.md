# Five-minute stakeholder presentation (7 slides)

| # | Slide | Talking points (≈40 s each) | Visual |
|---|---|---|---|
| 1 | **The problem** | Slow decisions, rising losses, no single view. Three teams, three definitions. | Headline KPI cards (dashboard Overview) |
| 2 | **What I did** | Requirements workshop, cleaned 5,030 raw rows (6 issue types), one KPI dictionary, SQL model, dashboard, risk model, UAT (13/15 pass). | Simple pipeline diagram |
| 3 | **Finding 1: risk is predictable** | Score ≤550 defaults at 46% vs 5% for 751+. Loans over 1.5× income default at 29%. Pricing is flat (~13.5% for everyone). | `03_default_by_score.png`, risk matrix |
| 4 | **Finding 2: speed is the biggest gap** | 68% of decisions miss 48h in every channel, so the problem is the shared queue. | `06_decision_hours.png` |
| 5 | **Recommendation: pilot policy + TO-BE queue** | Score > 550 and LTI ≤ 2.0× gives ~€662k a year (back-test). Intake validation + 36h escalation; a 20–25% faster process meets the −10 pp target. | Policy simulator live demo, TO-BE map |
| 6 | **Model, used safely** | Recall 12% → 62% within 25% review capacity. Referral only (GDPR Art. 22, EU AI Act). Regional fairness finding open. | `09_capture_curve.png`, fairness table |
| 7 | **Decision and next steps** | Approve an 8-week pilot in one region; Compliance review of UAT12; collect churn drivers; Finance validates assumptions. | Risk register top 3 |

**Likely questions to prepare for:** "Why not decline automatically?" "How do you know the benefit is real?"
(back-test vs pilot). "Why is churn not modelled?" "What happens to the brokers?"
