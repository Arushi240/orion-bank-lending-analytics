"""Static PNG charts for the report and presentation (one consistent style)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from .config import CHARTS, SLA_HOURS

NAVY, TEAL, CORAL, GREY = "#1f3b5c", "#2a9d8f", "#e76f51", "#9aa5b1"
plt.rcParams.update({"figure.figsize": (8, 4.2), "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "axes.titlesize": 12, "font.size": 10})


def _save(fig, name):
    fig.tight_layout(); fig.savefig(CHARTS / name, dpi=150); plt.close(fig)


def _bar(df, x, y, title, name, color=NAVY, pct=True, ref=None):
    fig, ax = plt.subplots()
    bars = ax.bar(df[x].astype(str), df[y], color=color)
    if pct:
        ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
        ax.bar_label(bars, labels=[f"{v:.1%}" for v in df[y]], padding=2)
    if ref is not None:
        ax.axhline(ref, color=CORAL if color != CORAL else NAVY, ls="--", lw=1, label=f"Portfolio average {ref:.1%}")
        ax.legend(frameon=False, loc="upper right")
        ax.set_ylim(0, max(df[y].max(), ref) * 1.18)
    ax.set_title(title); ax.set_xlabel("")
    _save(fig, name)


def make_all(d, k, tables, model):
    CHARTS.mkdir(parents=True, exist_ok=True)
    m = tables["monthly"]
    fig, ax = plt.subplots()
    ax.plot(m["month"], m["applications"], color=NAVY, marker="o", ms=3, label="Applications")
    ax.plot(m["month"], m["funded"], color=TEAL, marker="o", ms=3, label="Funded loans")
    ax.set_title("Monthly applications and funded loans"); ax.legend(frameon=False)
    ax.set_xticks(range(0, len(m), 3)); ax.set_xticklabels(m["month"][::3], rotation=45)
    _save(fig, "01_monthly_volume.png")

    _bar(tables["score"], "score_band", "approval_rate", "Approval rate by credit-score band", "02_approval_by_score.png", TEAL, ref=k["approval_rate"])
    _bar(tables["score"], "score_band", "default_rate", "12-month default rate by credit-score band", "03_default_by_score.png", CORAL, ref=k["default_rate"])
    _bar(tables["dti"], "dti_band", "default_rate", "Default rate by loan-to-income multiple", "04_default_by_dti.png", CORAL, ref=k["default_rate"])
    _bar(tables["channel"], "channel", "sla_breach_rate", f"Share of decisions over {SLA_HOURS} hours by channel", "05_sla_by_channel.png", NAVY)

    fig, ax = plt.subplots()
    ax.hist(d.decision_hours, bins=range(0, 150, 6), color=GREY, edgecolor="white")
    ax.axvline(SLA_HOURS, color=CORAL, lw=2); ax.text(SLA_HOURS + 2, ax.get_ylim()[1] * 0.9, f"{SLA_HOURS}h SLA", color=CORAL)
    ax.set_title("Distribution of decision time (hours)"); ax.set_xlabel("Hours from application to decision")
    _save(fig, "06_decision_hours.png")

    _bar(tables["vintage"], "quarter", "default_rate", "Default rate by origination quarter (vintage)", "07_vintage_default.png", NAVY, ref=k["default_rate"])

    fig, ax = plt.subplots(figsize=(5.5, 5))
    for key, lab, col in [("base", "Baseline", GREY), ("improved", "Improved", TEAL)]:
        fpr, tpr = model["roc"][key]; ax.plot(fpr, tpr, color=col, lw=2, label=lab)
    r = model["results"]
    ax.plot([0, 1], [0, 1], ls=":", color="black", lw=1)
    ax.set_title(f"ROC curve on H2-2025 hold-out\nBaseline AUC {r.roc_auc[0]:.3f} | Improved AUC {r.roc_auc[2]:.3f}")
    ax.set_xlabel("False positive rate"); ax.set_ylabel("True positive rate (recall)"); ax.legend(frameon=False)
    _save(fig, "08_roc_curve.png")

    fig, ax = plt.subplots()
    ax.plot(model["capture_base"].reviewed_share, model["capture_base"].defaults_captured, color=GREY, marker="o", label="Baseline")
    ax.plot(model["capture"].reviewed_share, model["capture"].defaults_captured, color=TEAL, marker="o", label="Improved")
    ax.plot([0, 1], [0, 1], ls=":", color="black", lw=1, label="Random")
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(1.0)); ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.set_title("Defaults captured by reviewing the riskiest share of loans"); ax.set_xlabel("Share of loans reviewed")
    ax.legend(frameon=False); _save(fig, "09_capture_curve.png")

    s = tables["sla_scenarios"]
    _bar(s.assign(label=[f"-{v:.0%}" for v in s.hours_reduction]), "label", "breach_rate",
         "SLA breach rate if handling time falls by x%", "10_sla_scenarios.png", NAVY)

    t = model["coefficients"]
    fig, ax = plt.subplots()
    ax.barh(t.feature[::-1], t.coefficient[::-1], color=[CORAL if v > 0 else TEAL for v in t.coefficient[::-1]])
    ax.set_title("What drives predicted default risk (standardised coefficients)"); ax.axvline(0, color="black", lw=0.8)
    _save(fig, "11_model_drivers.png")
