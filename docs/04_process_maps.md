# Process analysis: AS-IS, root cause and TO-BE

## 1. SIPOC (loan decision process)
| Suppliers | Inputs | Process | Outputs | Customers |
|---|---|---|---|---|
| Applicant, broker, digital app, branch | Application form, ID, income proof, Central Credit Register check | Capture → completeness check → queue → risk review → decision → notify → fund | Decision and reason, loan agreement, funded loan | Applicant, Lending, Finance, Risk |

## 2. AS-IS process (hypothetical, from the workshop)
```mermaid
flowchart TD
  A[Application received<br/>branch / app / broker] --> B[Manual document check]
  B -->|Missing documents| R[Email customer and wait] --> B
  B --> C[Single FIFO queue<br/>no SLA timer]
  C --> D[Underwriter risk review<br/>all cases treated the same]
  D --> E[Decision]
  E --> F[Notify customer]
  F -->|Approved| G[Fund loan]
```
**Pain points (evidence from the data):** 67.6% of decisions exceed 48h (average 73h). Breach rates are
similar in every channel (66–69%), so the bottleneck is the shared queue and rework, not a single channel.
Low-risk and high-risk cases wait in the same queue.

## 3. Root-cause analysis (fishbone summary)
| Category | Likely cause | Evidence / how to validate |
|---|---|---|
| Process | Incomplete applications go into the queue and come back as rework | Time-and-motion sample; % of cases with "missing documents" |
| People | Senior underwriters review simple cases | Referral model shows ~72% of cases are low risk |
| Technology | No SLA timer or escalation in the workflow tool | System review |
| Policy | No fast track for low-risk, low loan-to-income applications | Policy document review |
| Data | Channel missing on some records, so performance can't be tracked | DQ04: 20 records |

## 4. TO-BE process (proposed)
```mermaid
flowchart TD
  A[Application received] --> B{Automated completeness<br/>validation at intake}
  B -->|Incomplete| C[Request missing items instantly<br/>clock paused] --> A
  B -->|Complete| D[Early-warning score<br/>+ policy rules]
  D -->|Low risk| E[Standard underwriter queue<br/>SLA timer starts]
  D -->|Referred: high risk or<br/>score ≤550 or LTI > 2.0x| F[Senior underwriter review]
  E -->|At 36h without decision| H[Escalate to team lead] --> E
  E --> G[Human decision + reason code]
  F --> G
  G --> I[Notify customer, log decision<br/>and any model override]
  I -->|Approved| J[Fund loan]
  I --> K[Monthly monitoring: SLA, defaults,<br/>referral rate, fairness]
```

## 5. Expected impact (what-if, `outputs/kpi_tables.xlsx → sla_scenarios`)
| Handling-time reduction | Avg hours | Breach rate | Breaches avoided (of 5,000) |
|---|---|---|---|
| 0% (today) | 73.1 | 67.6% | – |
| 10% | 65.8 | 64.2% | 172 |
| 20% | 58.5 | 58.9% | 438 |
| 30% | 51.2 | 53.2% | 723 |
| 40% | 43.9 | 44.2% | 1,169 |

OBJ1 (−10 pp, to ≤57.6%) needs about a **20–25% reduction** in handling time.

## 6. Pilot design
- **Where:** one region (e.g. Munster, which has the highest default rate) for 8 weeks; the other regions are the control.
- **Measure:** breach rate, average hours, approval rate, 3-month arrears as an early proxy for default, complaints.
- **Compare:** pilot vs. control, matched on product and channel mix. Check the result is statistically
  meaningful before scaling. No causal claim from the synthetic back-test alone.
- **Owner:** Head of Lending Operations. **Decision gate:** steering committee at week 9.
