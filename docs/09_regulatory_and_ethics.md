# Regulatory, data-protection and ethics considerations (Ireland / EU)

> This is a student analysis of how regulation shapes the requirements. It is not legal advice. Check the
> current text and application dates of each regulation before relying on it.

| Framework | Why it matters here | How the design responds |
|---|---|---|
| **GDPR** (EU 2016/679) and the **Data Protection Act 2018** (Ireland) | Customer financial data is personal data. Art. 22 restricts decisions based solely on automated processing that significantly affect people. | Model output is a referral only, with a human decision every time. Data minimisation: no names or addresses in analytics. A DPIA is required before production (D02). Role-based access and audit log (FR06). |
| **EU AI Act** (Regulation 2024/1689) | AI used to evaluate creditworthiness of natural persons is listed as **high-risk**. | Model documentation (`outputs/model_report.md`), data-governance checks, human oversight, logging, accuracy and bias monitoring (FR05, FR07). Confirm the current timetable for high-risk obligations. |
| **Central Bank of Ireland – Consumer Protection Code** (revised Code) | Lenders must assess affordability and suitability, treat customers fairly, and explain decisions. | The LTI cap and score rule support affordability. Referred customers receive a human decision with reason codes. Pricing review must consider fairness. |
| **Consumer Credit Directive / Consumer Credit Act 1995** | Creditworthiness assessment before granting credit; information to consumers. | The model and policy rules are inputs to the creditworthiness assessment, not a replacement for it. |
| **Central Credit Register** (Credit Reporting Act 2013) | Lenders check the CCR for credit applications of €2,000 or more. | The CCR check is part of the TO-BE completeness step. Future feature: CCR arrears flag as a model input. |
| **Equality legislation (Equal Status Acts)** | Must not discriminate on protected grounds. | No protected characteristics in the data. Region and channel are excluded as possible proxies. Fairness test UAT12 (currently failing for region) must be investigated. |

## Ethical position taken in this project
1. **Human in the loop:** no customer is declined by an algorithm.
2. **Explainability:** logistic regression was chosen over gradient boosting. It is more accurate on the
   hold-out (AUC 0.796 vs 0.758) *and* explainable.
3. **Fairness is reported, not hidden:** the failing regional parity test is shown on the dashboard and in UAT.
4. **Honest limits:** synthetic data, no reject inference, associations are not causation.
