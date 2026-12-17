# Data-quality report

Raw extract `data/applications_raw.csv` cleaned by `src/cleaning.py`.

| rule | issue | rows_affected | action |
|---|---|---|---|
| DQ00 | Rows received in raw extract | 5030 | Profiled |
| DQ01 | Exact duplicate rows | 25 | Removed (kept first) |
| DQ02 | Inconsistent product labels (case/whitespace) | 20 | Standardised to title case |
| DQ03 | Dates in DD/MM/YYYY format | 20 | Parsed and converted to ISO |
| DQ04 | Missing channel | 20 | Labelled 'Unknown' (source cannot be recovered) |
| DQ05 | SLA flag inconsistent with decision hours | 12 | Recalculated: breach = hours > 48 |
| DQ06 | Orphan customer_id (no customer record) | 5 | Quarantined for source-system follow-up |
| DQ07 | Invalid values (product, amount, hours, flag, date) | 0 | Quarantined |
| DQ08 | Rows released to analytics | 5000 | Loaded |

## Reconciliation to system of record

- **clean rows**: 5,000
- **reference rows**: 5,000
- **matched ids**: 5,000
- **rows fully matching**: 5,000
- **channel unknown**: 20

Missing channels cannot be recovered from the extract, so they are labelled `Unknown`; the source-system owner should fix the capture form. Orphan rows are listed in `outputs/quarantine.csv`.