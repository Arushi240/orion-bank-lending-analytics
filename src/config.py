"""Central settings and business assumptions. Change an assumption here and re-run run_pipeline.py."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "outputs"
CHARTS = OUT / "charts"
SQL_DIR = ROOT / "sql"

# --- Business rules (agreed definitions; see docs/06_kpi_definitions.md) ---
SLA_HOURS = 48                 # decision within 48h is compliant; 49h+ is a breach
LGD = 0.45                     # loss given default for unsecured retail lending (assumption)
FUNDING_COST = 0.04            # annual cost of funds used for margin (assumption)
MODEL_TEST_START = "2025-07-01"    # chronological hold-out: H2 2025
MODEL_VALID_START = "2025-04-01"   # threshold tuned on Q2 2025, before the hold-out
REVIEW_CAPACITY = 0.25        # underwriting team can manually review ~25% of funded volume
FAIRNESS_MIN_RATIO = 0.80      # "four-fifths" rule of thumb for flag-rate parity

SCORE_BINS = [0, 550, 650, 750, 900]
SCORE_LABELS = ["<=550", "551-650", "651-750", "751+"]
DTI_BINS = [0, 0.5, 1.0, 1.5, 100]
DTI_LABELS = ["<=0.5x", "0.5-1.0x", "1.0-1.5x", ">1.5x"]
TENURE_BINS = [0, 3, 7, 11, 100]
TENURE_LABELS = ["0-3 yrs", "4-7 yrs", "8-11 yrs", "12+ yrs"]
