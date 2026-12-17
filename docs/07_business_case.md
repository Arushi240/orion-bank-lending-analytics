# Business case and options analysis

All figures are from a back-test on synthetic data (`outputs/kpi_tables.xlsx → policy_scenarios`). Cost figures
are **assumptions for discussion** and must be validated by Finance.

## 1. Options considered
| Option | Description | 12-month financial effect (back-test) | Customers affected | Risk | Recommendation |
|---|---|---|---|---|---|
| 0. Do nothing | Keep current policy and process | €0 | – | Losses and SLA unchanged | Reject |
| A. Score cut-off only (> 550) | Refer or decline score ≤ 550 | +€416k | 6.4% of loans | Low | Possible |
| B. LTI cap only (≤ 2.0×) | Refer or decline loan > 2× income | +€388k | 10.3% of loans | Low–medium (affordability benefit) | Possible |
| **C. Score > 550 AND LTI ≤ 2.0×** | Combined rule | **+€662k** | 16.2% of loans | Medium (broker volume) | **Recommended for pilot** |
| D. Strict (score > 650 AND LTI ≤ 1.5×) | Aggressive tightening | −€177k | 38.9% of loans | High: loses too many good customers | Reject |

Option C cuts the default rate from 13.4% to 8.5% and avoids 179 defaults. It loses 278 loans that would have
repaid. Because it is a pilot, those applicants are **referred to an underwriter**, not automatically declined.
So part of the good business can be kept, and the true net benefit is likely to sit between the back-test figure
and zero lost volume.

## 2. Process change (decision queue)
| Item | Assumption |
|---|---|
| One-off cost | Workflow configuration (SLA timer, escalation, intake validation): ~€60k; training: ~€10k |
| Running cost | Model monitoring and governance: ~0.3 FTE analyst |
| Benefit | Breach rate 67.6% → ~53% with a 30% handling-time cut. Fewer applicants lost to faster competitors (conversion uplift to be measured in the pilot, not assumed) |

## 3. Early-warning model
At its threshold, the model catches 62.5% of defaults while referring 27.6% of loans, within the review capacity
agreed with Operations. The original model caught 11.5%. Reviewing the riskiest 20% of loans captures 55% of
defaults (baseline 48%; random 20%).

## 4. Summary
| | Year-1 estimate |
|---|---|
| Benefit (Option C, back-test) | ~€0.66m |
| Costs (assumed) | ~€0.10m |
| Net | ~€0.56m, before any conversion benefit from faster decisions |

**Sensitivity.** If LGD is 35% instead of 45%, Option C's benefit falls, because less loss is avoided. Test this
live in the Policy Simulator (dashboard tab or the Excel sheet).

**Decision requested.** Approve an 8-week pilot of Option C plus the TO-BE queue in one region, with Compliance
review of the fairness finding (UAT12) before the model is switched on.
