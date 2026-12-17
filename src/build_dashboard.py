"""Embed compact data into the single-file HTML dashboard (works offline, no libraries)."""
import json
import numpy as np
from .config import OUT, SLA_HOURS, SCORE_LABELS, DTI_LABELS, TENURE_LABELS, ROOT


def _codes(series, labels):
    m = {v: i for i, v in enumerate(labels)}
    return [m[v] for v in series]


def _records(df):
    return json.loads(df.to_json(orient="records"))


def build(d, k, model, dq_log, recon, uat, policy):
    look = {"year": sorted(d.year.unique().tolist()), "region": sorted(d.region.unique()), "segment": sorted(d.segment.unique()),
            "product": sorted(d["product"].unique()), "channel": sorted(d.channel.unique()), "month": sorted(d.month.unique()),
            "quarter": sorted(d.quarter.unique()), "score_band": SCORE_LABELS, "dti_band": DTI_LABELS, "tenure_band": TENURE_LABELS}
    z = lambda s, nd=2: [0 if v != v else round(float(v), nd) for v in s]
    rows = {"app_id": d.application_id.tolist(), "year": _codes(d.year, look["year"]),
            **{c: _codes(d[c], look[c]) for c in ["region", "segment", "product", "channel", "month", "quarter",
                                                   "score_band", "dti_band", "tenure_band"]},
            "score": d.credit_score.tolist(), "dti": z(d.dti, 3), "hours": d.decision_hours.tolist(),
            "sla": d.sla_breach.tolist(), "approved": d.approved.tolist(), "funded": d.funded.tolist(),
            "churn": d.churn_12m.tolist(), "principal": z(d.principal, 0), "rate": z(d.interest_rate, 4),
            "default": [int(v) if v == v else 0 for v in d.default_12m], "outstanding": z(d.outstanding_12m, 0),
            "loss": z(d.credit_loss_12m), "interest": z(d.interest_income_12m), "avgbal": z(d.avg_balance_12m)}
    best = policy.iloc[policy.net_benefit_12m.idxmax()]
    m = model
    data = {
        "rows": rows, "lookups": look,
        "config": {"sla_hours": SLA_HOURS, "sla_target": round(k["sla_breach_rate"] - 0.10, 4)},
        "portfolio": {"approval_rate": k["approval_rate"], "default_rate": k["default_rate"],
                      "avg_rate": float(d.interest_rate.mean())},
        "policy_best": {"score": int(best.min_score.strip(">")), "dti": float(best.max_dti.strip("<=x")),
                        "share_kept": float(best.share_kept), "net": float(best.net_benefit_12m)},
        "model": {"results": _records(m["results"]), "capture": _records(m["capture"]), "capture_base": _records(m["capture_base"]),
                  "coefficients": _records(m["coefficients"]), "fairness": _records(m["fairness"]),
                  "fairness_ratios": m["fairness_ratios"]},
        "dq": _records(dq_log), "recon": recon, "uat": _records(uat),
    }
    html = (ROOT / "src" / "dashboard_template.html").read_text(encoding="utf-8")
    html = html.replace("/*__DATA__*/", "const DATA = " + json.dumps(data, separators=(",", ":"), default=float) + ";")
    path = OUT / "dashboard.html"
    path.write_text(html, encoding="utf-8")
    return path, data
