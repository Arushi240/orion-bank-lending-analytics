# Risk register (RAID: risks, assumptions, issues, dependencies)

Scoring: Likelihood (L) and Impact (I) from 1 to 5; Score = L × I.

| ID | Type | Description | L | I | Score | Mitigation | Owner | Status |
|---|---|---|---|---|---|---|---|---|
| R01 | Risk | Model referral rates differ by region (ratio 0.60 < 0.80) | 4 | 5 | 20 | Investigate the drivers (score and LTI mix), consider recalibrating per segment, keep human review, monitor monthly | Compliance | **Open** |
| R02 | Risk | Reject-inference bias: outcomes known only for funded loans | 5 | 3 | 15 | State the limitation; pilot with a small randomised approval band; challenger model | Credit risk | Open |
| R03 | Risk | Broker partners push back on the stricter policy | 3 | 4 | 12 | Show impact by channel; refer rather than decline; phased rollout | Broker manager | Open |
| R04 | Risk | Synthetic findings don't hold on real data | 3 | 4 | 12 | Re-run the pipeline on a pseudonymised real extract before decisions | BA | Open |
| R05 | Risk | Underwriter capacity exceeded by referrals | 2 | 3 | 6 | Threshold tied to 25% capacity; weekly volume monitoring | Operations | Mitigated |
| R06 | Risk | Model probabilities mistaken for true PDs (not calibrated) | 3 | 3 | 9 | Label it a "referral score"; recalibrate before any PD use | Credit risk | Mitigated |
| A01 | Assumption | LGD 45%, cost of funds 4% | – | – | – | Finance to validate; sensitivity tested in the simulator | Finance | Open |
| A02 | Assumption | Review capacity is 25% of funded volume | – | – | – | Operations to confirm staffing | Operations | Open |
| I01 | Issue | 20 applications have no channel recorded at source | – | – | – | Make channel mandatory in the capture form | Data eng. | Open |
| I02 | Issue | 5 applications reference customers that don't exist | – | – | – | Quarantined; source-system referential check | Data eng. | Open |
| D01 | Dependency | Workflow tool change for the SLA timer and escalation | – | – | – | IT change request before the pilot | Digital PO | Open |
| D02 | Dependency | Compliance sign-off (GDPR DPIA, AI Act assessment) | – | – | – | Book review at sprint 3 | Compliance | Open |
