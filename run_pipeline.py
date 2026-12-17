"""Run the whole project end to end:  python run_pipeline.py

raw data -> cleaning + data-quality log -> analytics dataset -> KPIs -> risk model -> charts
-> UAT -> Excel workbook -> MySQL script -> HTML dashboard -> markdown reports
"""
import pandas as pd
from src import cleaning, analytics, risk_model, charts, uat as uat_mod, build_excel, build_sql, build_dashboard, reports
from src.config import DATA, OUT


def main():
    OUT.mkdir(exist_ok=True)
    customers = pd.read_csv(DATA / "customers.csv")
    loans = pd.read_csv(DATA / "loans.csv")
    reference = pd.read_csv(DATA / "applications.csv")
    raw = pd.read_csv(DATA / "applications_raw.csv")

    print("1/8 Cleaning raw extract ...")
    apps, quarantine, dq_log = cleaning.clean_applications(raw, customers)
    recon = cleaning.reconcile(apps, reference)
    apps.to_csv(OUT / "applications_cleaned.csv", index=False)
    quarantine.to_csv(OUT / "quarantine.csv", index=False)

    print("2/8 Building analytics dataset and KPIs ...")
    d = analytics.build_dataset(apps, customers, loans)
    d.to_csv(OUT / "analytics_dataset.csv", index=False)
    k = analytics.headline_kpis(d)
    tables = {"monthly": analytics.breakdown(d, "month"), "region": analytics.breakdown(d, "region"),
              "segment": analytics.breakdown(d, "segment"), "product": analytics.breakdown(d, "product"),
              "channel": analytics.breakdown(d, "channel"), "score": analytics.breakdown(d, "score_band"),
              "dti": analytics.breakdown(d, "dti_band"), "vintage": analytics.breakdown(d[d.funded == 1], "quarter"),
              "tenure": analytics.breakdown(d, "tenure_band"), "sla_scenarios": analytics.sla_scenarios(d)}
    tables["score"] = tables["score"].set_index("score_band").reindex(["<=550", "551-650", "651-750", "751+"]).reset_index()
    tables["dti"] = tables["dti"].set_index("dti_band").reindex(["<=0.5x", "0.5-1.0x", "1.0-1.5x", ">1.5x"]).reset_index()
    policy = analytics.credit_policy_scenarios(d)
    pricing = analytics.pricing_check(d)
    with pd.ExcelWriter(OUT / "kpi_tables.xlsx") as xw:
        for name, t in tables.items():
            t.to_excel(xw, sheet_name=name, index=False)
        policy.to_excel(xw, sheet_name="policy_scenarios", index=False)
        analytics.expected_loss_by_band(d).to_excel(xw, sheet_name="expected_loss", index=False)
        pricing["by_band"].to_excel(xw, sheet_name="pricing_by_band", index=False)
        rate, n = analytics.risk_matrix(d); rate.to_excel(xw, sheet_name="risk_matrix_rate"); n.to_excel(xw, sheet_name="risk_matrix_count")

    print("3/8 Training and evaluating the risk model ...")
    model = risk_model.run(d)

    print("4/8 Drawing charts ...")
    charts.make_all(d, k, tables, model)

    print("5/8 Running user-acceptance tests ...")
    uat = uat_mod.run(raw, apps, quarantine, dq_log, recon, apps, customers, loans, d, k, model)

    print("6/8 Building HTML dashboard ...")
    path, data = build_dashboard.build(d, k, model, dq_log, recon, uat, policy)
    ok = len(data["rows"]["app_id"]) == k["applications"] and sum(data["rows"]["approved"]) == k["approved"] \
        and abs(sum(data["rows"]["principal"]) - k["funded_principal"]) < 1
    uat.loc[len(uat)] = {"test_id": "UAT15", "business_id": "BR02", "functional_id": "FR02",
                         "test": "Dashboard data reconciles to KPI totals", "expected": "rows, approvals and principal equal",
                         "actual": f"{len(data['rows']['app_id']):,} rows; {sum(data['rows']['approved']):,} approved",
                         "status": "Pass" if ok else "Fail"}
    path, _ = build_dashboard.build(d, k, model, dq_log, recon, uat, policy)   # rebuild so the UAT tab includes UAT15
    uat.to_csv(OUT / "uat_results.csv", index=False)

    print("7/8 Building Excel workbook and MySQL script ...")
    build_excel.build(d, k, tables, model, dq_log, uat, policy)
    build_sql.build(customers, apps, loans, raw)

    print("8/8 Writing reports ...")
    model["results"].to_csv(OUT / "model_results.csv", index=False)
    model["fairness"].to_csv(OUT / "fairness_results.csv", index=False)
    reports.write_all(k, tables, model, dq_log, recon, uat, policy, pricing)

    print("\nDone. Key results")
    print(f"  Applications {k['applications']:,} | approval {k['approval_rate']:.1%} | default {k['default_rate']:.1%} | "
          f"SLA breach {k['sla_breach_rate']:.1%} | churn {k['churn_rate']:.1%}")
    r = model["results"]
    print(f"  Model recall {r.recall[0]:.1%} -> {r.recall[2]:.1%} | AUC {r.roc_auc[0]:.3f} -> {r.roc_auc[2]:.3f}")
    print(f"  UAT: {(uat.status == 'Pass').sum()} pass, {(uat.status == 'Fail').sum()} fail, {(uat.status == 'Deferred').sum()} deferred")
    print(f"  Open outputs/dashboard.html in a browser.")


if __name__ == "__main__":
    main()
