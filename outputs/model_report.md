# Model report — early-warning default model

**Purpose:** rank funded-loan applications by 12-month default risk and refer the riskiest to a senior underwriter. The model never approves or declines.

**Data:** 2,091 funded loans for training (2024-01-01 to 2025-06-30); 738 for the hold-out test (2025-07-01 to 2025-12-31); hold-out default rate 14.1%.

**Features:** credit_score, dti, annual_income, requested_amount, tenure_years, term_months, product, segment.  
**Excluded:** region, channel, interest_rate, decision_hours, approved, outstanding_12m, default_12m, churn_12m (leakage or proxy risk).

## Results on the hold-out

| model | threshold | roc_auc | precision | recall | flag_rate | tp | fp | fn | tn | brier |
|---|---|---|---|---|---|---|---|---|---|---|
| Baseline (original project) | 0.50 | 0.777 | 0.667 | 0.115 | 2.4% | 12 | 6 | 92 | 628 | 0.106 |
| Improved logistic regression @0.50 | 0.50 | 0.796 | 0.305 | 0.731 | 33.7% | 76 | 173 | 28 | 461 | 0.182 |
| Improved logistic regression @0.56 (chosen) | 0.56 | 0.796 | 0.319 | 0.625 | 27.6% | 65 | 139 | 39 | 495 | 0.182 |
| Gradient boosting challenger @0.50 | 0.50 | 0.758 | 0.299 | 0.606 | 28.6% | 63 | 148 | 41 | 486 | 0.168 |

The referral threshold (0.56) was chosen on Q2-2025 validation data as the lowest threshold that keeps referrals within the underwriting team's capacity (25% of loans).

**Improvement:** recall rose from 11.5% (baseline) to 62.5%, and AUC from 0.777 to 0.796. Reviewing the riskiest 20% of loans captures 55% of defaults (baseline 48%).

The class-weighted model ranks well but its probabilities are not calibrated (higher Brier score). Use the score for ranking/referral only, or recalibrate before using it as a probability of default.

## Drivers

| feature | coefficient | odds_ratio |
|---|---|---|
| credit_score | -1.016 | 0.36 |
| dti | 0.807 | 2.24 |
| segment_Self-employed | -0.248 | 0.78 |
| requested_amount | -0.205 | 0.81 |
| product_Personal | -0.185 | 0.83 |
| product_Home Improvement | -0.147 | 0.86 |
| term_months | 0.124 | 1.13 |
| segment_Mass Market | -0.120 | 0.89 |
| segment_PAYE Employee | 0.075 | 1.08 |
| annual_income | 0.059 | 1.06 |
| product_Car Finance | 0.038 | 1.04 |
| tenure_years | 0.022 | 1.02 |

## Fairness

| attribute | group | loans | actual_default_rate | flag_rate | recall | false_positive_rate |
|---|---|---|---|---|---|---|
| region | Connacht | 169 | 11.8% | 19.5% | 45.0% | 16.1% |
| region | Dublin | 171 | 14.0% | 32.7% | 70.8% | 26.5% |
| region | Leinster & Border | 191 | 11.0% | 28.8% | 71.4% | 23.5% |
| region | Munster | 207 | 18.8% | 29.0% | 61.5% | 21.4% |
| segment | Mass Market | 227 | 13.2% | 24.7% | 60.0% | 19.3% |
| segment | PAYE Employee | 245 | 13.5% | 29.8% | 54.5% | 25.9% |
| segment | Self-employed | 266 | 15.4% | 28.2% | 70.7% | 20.4% |

Referral-rate ratio (lowest ÷ highest group): region 0.60, segment 0.83. A ratio below 0.80 does not prove unfair treatment (region is not a model input), but it must be investigated: differences come from score and loan-to-income mix between groups. Monitor monthly and review with Compliance.