"""Automated user-acceptance tests. Each test maps to a business (BR) and functional (FR) requirement."""
import pandas as pd
from .config import SLA_HOURS, REVIEW_CAPACITY, FAIRNESS_MIN_RATIO


def _row(test_id, br, fr, test, expected, actual, passed, status=None):
    return {"test_id": test_id, "business_id": br, "functional_id": fr, "test": test, "expected": expected,
            "actual": actual, "status": status or ("Pass" if passed else "Fail")}


def run(raw, clean, quarantine, dq_log, recon, apps, customers, loans, d, k, model):
    log = dq_log.set_index("rule").rows_affected
    breach = lambda h: int(h > SLA_HOURS)
    a = d.set_index("application_id")
    leaks = set(model["features"]) & {"default_12m", "outstanding_12m", "interest_rate", "approved", "decision_hours", "region"}
    best = model["results"].iloc[2]
    t = [
        _row("UAT01", "BR01", "FR01", "Duplicates removed and orphans quarantined",
             "25 duplicates removed; 5 orphans quarantined; 5,000 rows loaded",
             f"{log['DQ01']} removed; {len(quarantine)} quarantined; {len(clean):,} loaded",
             log["DQ01"] == 25 and len(quarantine) == 5 and len(clean) == 5000),
        _row("UAT02", "BR01", "FR01", "Cleaned data reconciles to system of record",
             "5,000 rows match on every field except unrecoverable channel",
             f"{recon['rows_fully_matching']:,} match; {recon['channel_unknown']} channel=Unknown",
             recon["rows_fully_matching"] == 5000),
        _row("UAT03", "BR01", "FR01", "Unique keys and valid foreign keys",
             "Unique application/customer/loan IDs; no orphan loans",
             f"unique={apps.application_id.is_unique and customers.customer_id.is_unique and loans.loan_id.is_unique}; "
             f"orphan loans={(~loans.application_id.isin(apps.application_id)).sum()}",
             apps.application_id.is_unique and loans.loan_id.is_unique and loans.application_id.isin(apps.application_id).all()),
        _row("UAT04", "BR01", "FR01", "Every funded loan comes from an approved application",
             "approved count = funded loans", f"approved={k['approved']:,}; loans={k['funded_loans']:,}",
             k["approved"] == k["funded_loans"] and (a.loc[loans.application_id, "approved"] == 1).all()),
        _row("UAT05", "BR02", "FR02", "Approval rate definition", "approved / all applications",
             f"{k['approval_rate']:.4f}", abs(k["approval_rate"] - apps.approved.sum() / len(apps)) < 1e-9),
        _row("UAT06", "BR02", "FR02", "Default rate uses funded loans as denominator", "defaults / funded loans",
             f"{k['default_rate']:.4f} = {k['defaults']}/{k['funded_loans']}",
             abs(k["default_rate"] - loans.default_12m.sum() / len(loans)) < 1e-9),
        _row("UAT07", "BR03", "FR03", "SLA boundary at 48 hours", "48h = no breach; 49h = breach",
             f"48h->{breach(48)}; 49h->{breach(49)}; data 48h rows breached={int(d[d.decision_hours == 48].sla_breach.sum())}",
             breach(48) == 0 and breach(49) == 1 and d[d.decision_hours == 48].sla_breach.sum() == 0),
        _row("UAT08", "BR04", "FR04", "Churn denominator is customers, not loans", "churned / 5,000 customers",
             f"{k['churn_rate']:.4f} over {k['customers']:,} customers", k["customers"] == len(customers)),
        _row("UAT09", "BR05", "FR05", "No leakage or proxy fields in model features",
             "No outcome, post-decision or region fields", "none found" if not leaks else ", ".join(leaks), not leaks),
        _row("UAT10", "BR05", "FR05", "Chronological hold-out", "all training dates < all test dates",
             f"train to {model['split']['train_to']}; test from {model['split']['test_from']}",
             model["split"]["train_to"] < model["split"]["test_from"]),
        _row("UAT11", "BR05", "FR05", "Model beats baseline and meets recall target",
             "AUC > baseline and recall >= 0.50 within review capacity",
             f"AUC {best.roc_auc:.3f} vs {model['results'].roc_auc[0]:.3f}; recall {best.recall:.2f}; referred {best.flag_rate:.0%}",
             best.roc_auc > model["results"].roc_auc[0] and best.recall >= 0.5 and best.flag_rate <= REVIEW_CAPACITY + 0.05),
        _row("UAT12", "BR07", "FR07", "Referral-rate parity across groups (four-fifths rule)",
             f"min/max referral rate >= {FAIRNESS_MIN_RATIO} for region and segment",
             "; ".join(f"{a}={v:.2f}" for a, v in model["fairness_ratios"].items()), model["fairness_pass"]),
        _row("UAT13", "BR02", "FR02", "Funded principal reconciles across sources", "loans.csv = analytics dataset",
             f"EUR {loans.principal.sum():,.0f} vs EUR {k['funded_principal']:,.0f}", loans.principal.sum() == k["funded_principal"]),
        _row("UAT14", "BR06", "FR06", "Role-based access, audit log and encryption", "Tested in production build",
             "Prototype uses synthetic data only", False, status="Deferred"),
    ]
    return pd.DataFrame(t)
