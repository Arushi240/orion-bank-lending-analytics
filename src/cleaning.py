"""Clean the raw application extract with documented, repeatable rules and a data-quality log."""
import pandas as pd
from .config import SLA_HOURS

VALID_PRODUCTS = {"Home Improvement", "Car Finance", "Personal"}


def clean_applications(raw: pd.DataFrame, customers: pd.DataFrame):
    """Return (clean, quarantine, log). Every rule writes one log line with the rows it touched."""
    log, df = [], raw.copy()

    def note(rule, issue, rows, action):
        log.append({"rule": rule, "issue": issue, "rows_affected": int(rows), "action": action})

    note("DQ00", "Rows received in raw extract", len(df), "Profiled")

    dup = df.duplicated()
    note("DQ01", "Exact duplicate rows", dup.sum(), "Removed (kept first)")
    df = df[~dup].copy()

    tidy = df["product"].str.strip().str.title()
    note("DQ02", "Inconsistent product labels (case/whitespace)", (tidy != df["product"]).sum(), "Standardised to title case")
    df["product"] = tidy

    iso = pd.to_datetime(df["application_date"], format="%Y-%m-%d", errors="coerce")
    irish = pd.to_datetime(df["application_date"], format="%d/%m/%Y", errors="coerce")
    note("DQ03", "Dates in DD/MM/YYYY format", (iso.isna() & irish.notna()).sum(), "Parsed and converted to ISO")
    df["application_date"] = iso.fillna(irish)
    bad_date = df["application_date"].isna()

    miss = df["channel"].isna()
    note("DQ04", "Missing channel", miss.sum(), "Labelled 'Unknown' (source cannot be recovered)")
    df["channel"] = df["channel"].fillna("Unknown")

    expected = (df["decision_hours"] > SLA_HOURS).astype(int)
    note("DQ05", "SLA flag inconsistent with decision hours", (expected != df["sla_breach"]).sum(),
         f"Recalculated: breach = hours > {SLA_HOURS}")
    df["sla_breach"] = expected

    orphan = ~df["customer_id"].isin(customers["customer_id"])
    invalid = (~df["product"].isin(VALID_PRODUCTS)) | (df["requested_amount"] <= 0) | \
              (df["decision_hours"] < 0) | (~df["approved"].isin([0, 1])) | bad_date
    note("DQ06", "Orphan customer_id (no customer record)", orphan.sum(), "Quarantined for source-system follow-up")
    note("DQ07", "Invalid values (product, amount, hours, flag, date)", (invalid & ~orphan).sum(), "Quarantined")
    quarantine = df[orphan | invalid].copy()
    quarantine["reason"] = orphan[orphan | invalid].map({True: "orphan customer_id", False: "invalid value"})
    df = df[~(orphan | invalid)].copy()

    assert df["application_id"].is_unique, "application_id must be unique after cleaning"
    note("DQ08", "Rows released to analytics", len(df), "Loaded")
    return df.reset_index(drop=True), quarantine.reset_index(drop=True), pd.DataFrame(log)


def reconcile(clean: pd.DataFrame, reference: pd.DataFrame) -> dict:
    """Compare cleaned rows with the system-of-record extract (ignoring unrecoverable channels)."""
    ref = reference.copy()
    ref["application_date"] = pd.to_datetime(ref["application_date"])
    m = clean.merge(ref, on="application_id", suffixes=("", "_ref"))
    cols = [c for c in reference.columns if c not in ("application_id", "channel")]
    match = pd.concat([(m[c] == m[c + "_ref"]) for c in cols], axis=1).all(axis=1)
    unknown = (m["channel"] == "Unknown").sum()
    return {"clean_rows": len(clean), "reference_rows": len(ref), "matched_ids": len(m),
            "rows_fully_matching": int(match.sum()), "channel_unknown": int(unknown)}
