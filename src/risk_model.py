"""Early-warning default model: baseline vs improved, cost-based threshold, explainability, fairness.

The model only REFERS applications to a human underwriter. It never approves or declines anyone
(GDPR Art. 22, EU AI Act high-risk obligations for creditworthiness assessment).
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (roc_auc_score, roc_curve, precision_score, recall_score,
                             confusion_matrix, brier_score_loss)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from .config import MODEL_TEST_START, MODEL_VALID_START, FAIRNESS_MIN_RATIO, REVIEW_CAPACITY

TARGET = "default_12m"
BASELINE_NUM, BASELINE_CAT = ["annual_income", "credit_score", "requested_amount"], ["product"]
NUM = ["credit_score", "dti", "annual_income", "requested_amount", "tenure_years", "term_months"]
CAT = ["product", "segment"]
# Region is excluded (geographic proxy risk); channel is operational, not borrower risk. Interest rate, decision hours, approval and
# 12-month balances are decided after or because of the risk review, so they would leak.
EXCLUDED = ["region", "channel", "interest_rate", "decision_hours", "approved", "outstanding_12m", "default_12m", "churn_12m"]


def _pipe(num, cat, model):
    pre = ColumnTransformer([("num", StandardScaler(), num),
                             ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
    return make_pipeline(pre, model)


def _metrics(y, p, thr):
    pred = (p >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {"threshold": thr, "roc_auc": roc_auc_score(y, p), "precision": precision_score(y, pred, zero_division=0),
            "recall": recall_score(y, pred), "flag_rate": pred.mean(), "tp": int(tp), "fp": int(fp),
            "fn": int(fn), "tn": int(tn), "brier": brier_score_loss(y, p)}


def _economic_value(frame, p, thr):
    """Value if every flagged loan were declined after review: losses avoided minus margin forgone."""
    flag = p >= thr
    x = frame[flag]
    return (x.credit_loss_12m - (x.interest_income_12m - x.funding_cost_12m)).sum()


def capture_curve(y, p):
    """Share of all defaults captured when reviewing the riskiest k% of loans."""
    order = np.argsort(-p); y = np.asarray(y)[order]; total = y.sum()
    return pd.DataFrame([{"reviewed_share": k / 10, "defaults_captured": y[: int(len(y) * k / 10)].sum() / total}
                         for k in range(1, 11)])


def fairness_table(frame, y, flag, by):
    t = pd.DataFrame({"group": frame[by].values, "y": np.asarray(y), "flag": flag.astype(int)})
    out = t.groupby("group").apply(lambda g: pd.Series({
        "loans": len(g), "actual_default_rate": g.y.mean(), "flag_rate": g.flag.mean(),
        "recall": g.flag[g.y == 1].mean() if g.y.sum() else np.nan,
        "false_positive_rate": g.flag[g.y == 0].mean()}), include_groups=False).reset_index()
    out.insert(0, "attribute", by)
    return out


def run(d: pd.DataFrame) -> dict:
    f = d[d.funded == 1].sort_values("application_date").reset_index(drop=True)
    train = f[f.application_date < MODEL_TEST_START]
    test = f[f.application_date >= MODEL_TEST_START]
    fit, valid = train[train.application_date < MODEL_VALID_START], train[train.application_date >= MODEL_VALID_START]

    # 1. Baseline = original project (4 features, unweighted, 0.5 threshold)
    base = _pipe(BASELINE_NUM, BASELINE_CAT, LogisticRegression(max_iter=1000))
    base.fit(train[BASELINE_NUM + BASELINE_CAT], train[TARGET])
    p_base = base.predict_proba(test[BASELINE_NUM + BASELINE_CAT])[:, 1]

    # 2. Improved logistic regression (champion: explainable) and a gradient-boosting challenger
    feats = NUM + CAT
    champ = lambda: _pipe(NUM, CAT, LogisticRegression(max_iter=2000, class_weight="balanced"))
    chall = _pipe(NUM, CAT, HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200,
                                                          class_weight="balanced", random_state=0))
    chall.fit(train[feats], train[TARGET]); p_chall = chall.predict_proba(test[feats])[:, 1]

    # 3. Pick the referral threshold on the validation quarter only (no peeking at the hold-out).
    #    Business constraint from the operations lead: refer no more than REVIEW_CAPACITY of loans,
    #    so take the lowest threshold (= highest recall) whose referral rate fits that capacity.
    m_fit = champ().fit(fit[feats], fit[TARGET]); p_valid = m_fit.predict_proba(valid[feats])[:, 1]
    grid = np.round(np.arange(0.20, 0.91, 0.01), 2)
    curve = pd.DataFrame({"threshold": grid, "economic_value": [_economic_value(valid, p_valid, t) for t in grid],
                          "recall": [recall_score(valid[TARGET], p_valid >= t) for t in grid],
                          "flag_rate": [(p_valid >= t).mean() for t in grid]})
    thr = float(curve.loc[curve.flag_rate <= REVIEW_CAPACITY, "threshold"].min())

    model = champ().fit(train[feats], train[TARGET])
    p = model.predict_proba(test[feats])[:, 1]
    flag = p >= thr

    # 4. Explainability: odds ratio per 1 standard deviation (numeric) or vs. reference category
    names = model[0].get_feature_names_out()
    coefs = pd.DataFrame({"feature": [n.split("__", 1)[1] for n in names], "coefficient": model[-1].coef_[0]})
    coefs["odds_ratio"] = np.exp(coefs.coefficient)
    coefs = coefs.reindex(coefs.coefficient.abs().sort_values(ascending=False).index).reset_index(drop=True)

    fpr_b, tpr_b, _ = roc_curve(test[TARGET], p_base); fpr_c, tpr_c, _ = roc_curve(test[TARGET], p)
    fairness = pd.concat([fairness_table(test, test[TARGET], flag, "region"),
                          fairness_table(test, test[TARGET], flag, "segment")], ignore_index=True)
    ratios = fairness.groupby("attribute").flag_rate.agg(lambda s: s.min() / s.max())

    results = pd.DataFrame([
        {"model": "Baseline (original project)", **_metrics(test[TARGET], p_base, 0.5)},
        {"model": "Improved logistic regression @0.50", **_metrics(test[TARGET], p, 0.5)},
        {"model": f"Improved logistic regression @{thr:.2f} (chosen)", **_metrics(test[TARGET], p, thr)},
        {"model": "Gradient boosting challenger @0.50", **_metrics(test[TARGET], p_chall, 0.5)},
    ])
    return {
        "results": results, "threshold": thr, "threshold_curve": curve, "coefficients": coefs,
        "fairness": fairness, "fairness_ratios": ratios.to_dict(),
        "fairness_pass": bool((ratios >= FAIRNESS_MIN_RATIO).all()),
        "capture_base": capture_curve(test[TARGET], p_base), "capture": capture_curve(test[TARGET], p),
        "roc": {"base": (fpr_b, tpr_b), "improved": (fpr_c, tpr_c)},
        "split": {"train_rows": len(train), "train_from": str(train.application_date.min().date()),
                  "train_to": str(train.application_date.max().date()), "test_rows": len(test),
                  "test_from": str(test.application_date.min().date()), "test_to": str(test.application_date.max().date()),
                  "valid_rows": len(valid), "test_default_rate": test[TARGET].mean()},
        "features": feats, "excluded": EXCLUDED,
        "test_value_at_threshold": float(_economic_value(test, p, thr)),
    }
