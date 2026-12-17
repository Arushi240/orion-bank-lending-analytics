"""Build the analytics dataset and every KPI table used by the dashboard, Excel and reports."""
import numpy as np
import pandas as pd
from .config import (SLA_HOURS, LGD, FUNDING_COST, SCORE_BINS, SCORE_LABELS,
                     DTI_BINS, DTI_LABELS, TENURE_BINS, TENURE_LABELS)


def build_dataset(apps, customers, loans) -> pd.DataFrame:
    """One row per application (customer 1:1 application, application 1:0..1 loan)."""
    d = apps.merge(customers, on="customer_id", how="left", validate="one_to_one")
    d = d.merge(loans, on=["application_id", "customer_id"], how="left", validate="one_to_one")
    d["application_date"] = pd.to_datetime(d["application_date"])
    d["month"] = d["application_date"].dt.strftime("%Y-%m")
    d["quarter"] = d["application_date"].dt.to_period("Q").astype(str)
    d["year"] = d["application_date"].dt.year
    d["dti"] = (d["requested_amount"] / d["annual_income"]).round(3)   # loan-to-income multiple
    d["score_band"] = pd.cut(d["credit_score"], SCORE_BINS, labels=SCORE_LABELS).astype(str)
    d["dti_band"] = pd.cut(d["dti"], DTI_BINS, labels=DTI_LABELS).astype(str)
    d["tenure_band"] = pd.cut(d["tenure_years"], TENURE_BINS, labels=TENURE_LABELS, include_lowest=True).astype(str)
    d["funded"] = d["loan_id"].notna().astype(int)
    # 12-month economics for funded loans (simple, documented approximations)
    d["avg_balance_12m"] = ((d["principal"] + d["outstanding_12m"]) / 2).round(2)
    d["interest_income_12m"] = (d["avg_balance_12m"] * d["interest_rate"]).round(2)
    d["funding_cost_12m"] = (d["avg_balance_12m"] * FUNDING_COST).round(2)
    d["credit_loss_12m"] = np.where(d["default_12m"] == 1, LGD * d["outstanding_12m"], 0.0)
    d.loc[d["funded"] == 0, "credit_loss_12m"] = np.nan
    d["net_contribution_12m"] = (d["interest_income_12m"] - d["funding_cost_12m"] - d["credit_loss_12m"]).round(2)
    return d


def headline_kpis(d) -> dict:
    f = d[d.funded == 1]
    return {
        "applications": int(len(d)),
        "approved": int(d.approved.sum()),
        "approval_rate": d.approved.mean(),
        "funded_loans": int(len(f)),
        "funded_principal": float(f.principal.sum()),
        "avg_loan": float(f.principal.mean()),
        "defaults": int(f.default_12m.sum()),
        "default_rate": f.default_12m.mean(),
        "credit_loss_12m": float(f.credit_loss_12m.sum()),
        "loss_rate": f.credit_loss_12m.sum() / f.principal.sum(),
        "net_contribution_12m": float(f.net_contribution_12m.sum()),
        "sla_breach_rate": d.sla_breach.mean(),
        "avg_decision_hours": d.decision_hours.mean(),
        "median_decision_hours": float(d.decision_hours.median()),
        "churn_rate": d.churn_12m.mean(),
        "customers": int(d.customer_id.nunique()),
    }


def _rates(g):
    f = g[g.funded == 1]
    return pd.Series({
        "applications": len(g), "approval_rate": g.approved.mean(),
        "funded": len(f), "principal": f.principal.sum(),
        "default_rate": f.default_12m.mean() if len(f) else np.nan,
        "loss_rate": f.credit_loss_12m.sum() / f.principal.sum() if len(f) else np.nan,
        "sla_breach_rate": g.sla_breach.mean(), "avg_hours": g.decision_hours.mean(),
        "churn_rate": g.churn_12m.mean(),
    })


def breakdown(d, by) -> pd.DataFrame:
    return d.groupby(by, observed=True).apply(_rates, include_groups=False).reset_index()


def risk_matrix(d) -> pd.DataFrame:
    f = d[d.funded == 1]
    rate = f.pivot_table(index="score_band", columns="dti_band", values="default_12m", aggfunc="mean")
    n = f.pivot_table(index="score_band", columns="dti_band", values="default_12m", aggfunc="size")
    return rate.reindex(index=SCORE_LABELS, columns=DTI_LABELS), n.reindex(index=SCORE_LABELS, columns=DTI_LABELS)


def pricing_check(d) -> dict:
    """Is the interest rate risk-based? Compare rate with credit score and with outcomes."""
    f = d[d.funded == 1].copy()
    f["rate_quartile"] = pd.qcut(f.interest_rate, 4, labels=["Q1 lowest", "Q2", "Q3", "Q4 highest"])
    by_band = f.groupby("score_band", observed=True).agg(avg_rate=("interest_rate", "mean"),
                                                         default_rate=("default_12m", "mean"), loans=("loan_id", "size"))
    by_rate = f.groupby("rate_quartile", observed=True).agg(avg_rate=("interest_rate", "mean"),
                                                            default_rate=("default_12m", "mean"), loans=("loan_id", "size"))
    return {"corr_rate_score": f.interest_rate.corr(f.credit_score),
            "by_band": by_band.reindex(SCORE_LABELS).reset_index(), "by_rate": by_rate.reset_index()}


def expected_loss_by_band(d) -> pd.DataFrame:
    """Expected loss = PD x LGD x EAD, with PD = observed 12m default rate of the band."""
    f = d[d.funded == 1]
    t = f.groupby("score_band", observed=True).agg(loans=("loan_id", "size"), pd_12m=("default_12m", "mean"),
                                                   ead=("principal", "sum")).reindex(SCORE_LABELS)
    t["lgd"] = LGD
    t["expected_loss"] = t.pd_12m * t.lgd * t.ead
    t["el_rate"] = t.expected_loss / t.ead
    return t.reset_index()


def sla_scenarios(d, reductions=(0, 0.10, 0.20, 0.30, 0.40, 0.50)) -> pd.DataFrame:
    """TO-BE what-if: triage + completeness checks cut handling hours by a uniform percentage."""
    rows = []
    for r in reductions:
        h = d.decision_hours * (1 - r)
        rows.append({"hours_reduction": r, "avg_hours": h.mean(), "breach_rate": (h > SLA_HOURS).mean(),
                     "breaches": int((h > SLA_HOURS).sum())})
    return pd.DataFrame(rows)


def credit_policy_scenarios(d, cutoffs=(None, 550, 600, 650), dti_caps=(None, 2.0, 1.5, 1.25)) -> pd.DataFrame:
    """Back-test stricter approval rules on funded loans (the only loans with observed outcomes)."""
    f = d[d.funded == 1]
    base_contrib = f.net_contribution_12m.sum()
    rows = []
    for cut in cutoffs:
        for cap in dti_caps:
            keep = pd.Series(True, index=f.index)
            if cut is not None:
                keep &= f.credit_score > cut
            if cap is not None:
                keep &= f.dti <= cap
            k, x = f[keep], f[~keep]
            rows.append({
                "min_score": "none" if cut is None else f">{cut}", "max_dti": "none" if cap is None else f"<={cap}x",
                "loans_kept": len(k), "share_kept": len(k) / len(f), "default_rate_kept": k.default_12m.mean(),
                "defaults_avoided": int(x.default_12m.sum()), "good_loans_lost": int((x.default_12m == 0).sum()),
                "loss_avoided": x.credit_loss_12m.sum(),
                "margin_forgone": (x.interest_income_12m - x.funding_cost_12m)[x.default_12m == 0].sum(),
                "net_benefit_12m": k.net_contribution_12m.sum() - base_contrib,
            })
    return pd.DataFrame(rows)
