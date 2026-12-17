"""Excel workbook with LIVE formulas (COUNTIFS/AVERAGEIFS/SUMIFS) so markers can audit every number."""
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from .config import OUT, LGD, FUNDING_COST, SCORE_LABELS, DTI_LABELS

NAVY = "1F3B5C"; LIGHT = "E8EEF4"; INPUT = "FFF2CC"
H = Font(bold=True, color="FFFFFF"); B = Font(bold=True); T = Font(bold=True, size=16, color=NAVY)
FILL = PatternFill("solid", fgColor=NAVY); LFILL = PatternFill("solid", fgColor=LIGHT); IFILL = PatternFill("solid", fgColor=INPUT)
THIN = Border(*(Side(style="thin", color="C8D1DC"),) * 4)
PCT, EUR, NUM = "0.0%", '"€"#,##0', "#,##0"

COLS = ["application_id", "customer_id", "application_date", "month", "year", "region", "segment", "product", "channel",
        "requested_amount", "annual_income", "credit_score", "score_band", "dti", "dti_band", "tenure_years",
        "decision_hours", "sla_breach", "approved", "funded", "principal", "interest_rate", "term_months",
        "default_12m", "outstanding_12m", "avg_balance_12m", "interest_income_12m", "credit_loss_12m", "churn_12m"]


def _header(ws, row, values, col=1):
    for i, v in enumerate(values):
        c = ws.cell(row, col + i, v); c.font = H; c.fill = FILL; c.alignment = Alignment(horizontal="center", wrap_text=True)


def _widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _static(ws, df, row=1, fmt=None):
    _header(ws, row, list(df.columns))
    for r, rec in enumerate(df.itertuples(index=False), row + 1):
        for c, v in enumerate(rec, 1):
            cell = ws.cell(r, c, v.item() if hasattr(v, "item") else v); cell.border = THIN
            if fmt and df.columns[c - 1] in fmt:
                cell.number_format = fmt[df.columns[c - 1]]
    _widths(ws, [max(12, min(60, len(str(h)) + 4)) for h in df.columns])


def build(d, k, tables, model, dq_log, uat, policy):
    wb = Workbook()
    n = len(d)
    rng = {c: f"Analytics!${get_column_letter(i)}$2:${get_column_letter(i)}${n + 1}" for i, c in enumerate(COLS, 1)}

    # ---------- Read me ----------
    ws = wb.active; ws.title = "Read Me"
    lines = [("Orion Bank Ireland (fictional) | Lending performance & credit-risk workbook", T), ("", None),
             ("All figures on 'KPI Dashboard' and 'Policy Simulator' are live formulas over the 'Analytics' sheet.", None),
             ("Yellow cells on 'Policy Simulator' are inputs: change them to test a credit policy.", None),
             ("Synthetic data only. Amounts in EUR. Outcomes are simulated 12-month results.", None), ("", None),
             ("Sheet guide", B), ("KPI Dashboard - headline KPIs, breakdowns and charts", None),
             ("Policy Simulator - back-test a minimum credit score and maximum loan-to-income multiple", None),
             ("Data Quality - every cleaning rule and the rows it touched", None),
             ("Model - early-warning model results and fairness checks", None),
             ("UAT - automated acceptance tests mapped to requirements", None),
             ("Analytics - one row per application (cleaned, joined)", None), ("", None),
             ("Assumptions", B), (f"Loss given default (LGD) = {LGD:.0%}; cost of funds = {FUNDING_COST:.0%} a year.", None),
             ("12-month interest income = average balance x rate; credit loss = LGD x balance at month 12 for defaults.", None)]
    for i, (txt, f) in enumerate(lines, 1):
        c = ws.cell(i, 1, txt)
        if f: c.font = f
    ws.column_dimensions["A"].width = 110

    # ---------- Analytics data ----------
    wa = wb.create_sheet("Analytics")
    wa.append(COLS)
    for rec in d[COLS].itertuples(index=False):
        wa.append([None if (isinstance(v, float) and v != v) else (v.item() if hasattr(v, "item") else v) for v in rec])
    for r in range(2, n + 2):
        wa.cell(r, 3).number_format = "yyyy-mm-dd"
    tab = Table(displayName="Analytics", ref=f"A1:{get_column_letter(len(COLS))}{n + 1}")
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    wa.add_table(tab); wa.freeze_panes = "A2"; _widths(wa, [14] * len(COLS))

    # ---------- KPI dashboard ----------
    ws = wb.create_sheet("KPI Dashboard", 1)
    ws["A1"] = "Lending performance dashboard (live formulas)"; ws["A1"].font = T
    kpis = [("Applications", f"=COUNTA({rng['application_id']})", NUM),
            ("Approved", f"=SUM({rng['approved']})", NUM),
            ("Approval rate", "=B5/B4", PCT),
            ("Funded loans", f"=SUM({rng['funded']})", NUM),
            ("Funded principal", f"=SUM({rng['principal']})", EUR),
            ("Defaults (12m)", f"=SUM({rng['default_12m']})", NUM),
            ("Default rate", "=B9/B7", PCT),
            ("Credit loss (12m)", f"=SUM({rng['credit_loss_12m']})", EUR),
            ("Loss rate", "=B11/B8", PCT),
            ("SLA breach rate (>48h)", f"=AVERAGE({rng['sla_breach']})", PCT),
            ("Average decision hours", f"=AVERAGE({rng['decision_hours']})", "0.0"),
            ("Customer churn rate", f"=AVERAGE({rng['churn_12m']})", PCT)]
    _header(ws, 3, ["KPI", "Value", "Python check"])
    checks = [k["applications"], k["approved"], k["approval_rate"], k["funded_loans"], k["funded_principal"], k["defaults"],
              k["default_rate"], k["credit_loss_12m"], k["loss_rate"], k["sla_breach_rate"], k["avg_decision_hours"], k["churn_rate"]]
    for i, ((name, f, fmt), chk) in enumerate(zip(kpis, checks), 4):
        ws.cell(i, 1, name).font = B
        for col, v in ((2, f), (3, float(chk))):
            c = ws.cell(i, col, v); c.number_format = fmt; c.border = THIN
        ws.cell(i, 2).fill = LFILL

    def block(top, left, title, field, values):
        L = get_column_letter
        ws.cell(top, left, title).font = Font(bold=True, size=12, color=NAVY)
        _header(ws, top + 1, [field.replace("_", " ").title(), "Applications", "Approval rate", "Funded", "Default rate",
                              "SLA breach", "Churn"], left)
        for j, v in enumerate(values):
            r = top + 2 + j; key = f'"="&{L(left)}{r}'
            ws.cell(r, left, v).border = THIN
            fs = [f"=COUNTIFS({rng[field]},{key})", f"=AVERAGEIFS({rng['approved']},{rng[field]},{key})",
                  f"=SUMIFS({rng['funded']},{rng[field]},{key})", f"=AVERAGEIFS({rng['default_12m']},{rng[field]},{key})",
                  f"=AVERAGEIFS({rng['sla_breach']},{rng[field]},{key})", f"=AVERAGEIFS({rng['churn_12m']},{rng[field]},{key})"]
            for m, (f, fmt) in enumerate(zip(fs, [NUM, PCT, NUM, PCT, PCT, PCT]), 1):
                c = ws.cell(r, left + m, f); c.number_format = fmt; c.border = THIN
        return top + 1, top + 1 + len(values)

    blocks = {}
    top = 18
    for title, field, vals in [("By region", "region", sorted(d.region.unique())),
                               ("By customer segment", "segment", sorted(d.segment.unique())),
                               ("By product", "product", sorted(d["product"].unique())),
                               ("By channel", "channel", sorted(d.channel.unique())),
                               ("By credit-score band", "score_band", SCORE_LABELS),
                               ("By loan-to-income band", "dti_band", DTI_LABELS)]:
        blocks[field] = block(top, 1, title, field, vals); top += len(vals) + 4

    ws.cell(top, 1, "Monthly volume").font = Font(bold=True, size=12, color=NAVY)
    _header(ws, top + 1, ["Month", "Applications", "Funded"])
    months = sorted(d.month.unique())
    for j, mth in enumerate(months):
        r = top + 2 + j
        ws.cell(r, 1, mth)
        ws.cell(r, 2, f'=COUNTIFS({rng["month"]},"="&A{r})').number_format = NUM
        ws.cell(r, 3, f'=SUMIFS({rng["funded"]},{rng["month"]},"="&A{r})').number_format = NUM
    mtop, mend = top + 1, top + 1 + len(months)
    _widths(ws, [26, 14, 14, 12, 13, 12, 10])

    def chart(kind, title, ref_col, rows, anchor, fmt="0%"):
        ch = BarChart() if kind == "bar" else LineChart()
        ch.title, ch.height, ch.width, ch.legend = title, 7, 14, None
        ch.add_data(Reference(ws, min_col=ref_col, min_row=rows[0], max_row=rows[1]), titles_from_data=True)
        ch.set_categories(Reference(ws, min_col=1, min_row=rows[0] + 1, max_row=rows[1]))
        ch.y_axis.numFmt = fmt; ch.y_axis.delete = False; ch.x_axis.delete = False
        ws.add_chart(ch, anchor)
    chart("bar", "Approval rate by region", 3, blocks["region"], "I3")
    chart("bar", "Default rate by credit-score band", 5, blocks["score_band"], "I18")
    chart("bar", "Default rate by loan-to-income band", 5, blocks["dti_band"], "I33")
    chart("bar", "SLA breach rate by channel", 6, blocks["channel"], "I48")
    chart("line", "Monthly applications", 2, (mtop, mend), "I63", "#,##0")

    # ---------- Policy simulator ----------
    wp = wb.create_sheet("Policy Simulator", 2)
    wp["A1"] = "Credit policy simulator - back-test on funded loans"; wp["A1"].font = T
    wp["A2"] = "Change the yellow inputs. A loan is KEPT if credit score > minimum AND loan-to-income <= maximum."
    inputs = [("Minimum credit score (exclusive)", 550, "0"), ("Maximum loan-to-income multiple", 2.0, "0.00"),
              ("Loss given default (LGD)", LGD, PCT), ("Cost of funds (annual)", FUNDING_COST, PCT)]
    for i, (lab, v, fmt) in enumerate(inputs, 4):
        wp.cell(i, 1, lab).font = B; c = wp.cell(i, 2, v); c.fill = IFILL; c.number_format = fmt; c.border = THIN
    keep = f'{rng["funded"]},1,{rng["credit_score"]},">"&$B$4,{rng["dti"]},"<="&$B$5'
    out = [("Funded loans (all)", f"=SUM({rng['funded']})", NUM),
           ("Loans kept under policy", f"=COUNTIFS({keep})", NUM),
           ("Share of loans kept", "=B11/B10", PCT),
           ("Default rate - current", f"=SUM({rng['default_12m']})/B10", PCT),
           ("Default rate - under policy", f"=COUNTIFS({keep},{rng['default_12m']},1)/B11", PCT),
           ("Defaults avoided", f"=SUM({rng['default_12m']})-COUNTIFS({keep},{rng['default_12m']},1)", NUM),
           ("Credit loss avoided", f"=$B$6*(SUMIFS({rng['outstanding_12m']},{rng['default_12m']},1)-SUMIFS({rng['outstanding_12m']},{keep},{rng['default_12m']},1))", EUR),
           ("Interest income forgone", f"=SUM({rng['interest_income_12m']})-SUMIFS({rng['interest_income_12m']},{keep})", EUR),
           ("Funding cost saved", f"=$B$7*(SUM({rng['avg_balance_12m']})-SUMIFS({rng['avg_balance_12m']},{keep}))", EUR),
           ("Net 12-month benefit", "=B16-B17+B18", EUR)]
    _header(wp, 9, ["Output", "Value", "Python check (550 / 2.0x)"])
    p = policy[(policy.min_score == ">550") & (policy.max_dti == "<=2.0x")].iloc[0]
    pchk = [k["funded_loans"], p.loans_kept, p.share_kept, k["default_rate"], p.default_rate_kept, p.defaults_avoided,
            p.loss_avoided, None, None, p.net_benefit_12m]
    for i, ((lab, f, fmt), chk) in enumerate(zip(out, pchk), 10):
        wp.cell(i, 1, lab).font = B
        c = wp.cell(i, 2, f); c.number_format = fmt; c.border = THIN; c.fill = LFILL
        if chk is not None:
            c = wp.cell(i, 3, float(chk)); c.number_format = fmt
    wp.cell(19, 1).font = Font(bold=True, color=NAVY)
    wp["A22"] = "Pre-computed scenario grid (Python)"; wp["A22"].font = Font(bold=True, size=12, color=NAVY)
    grid = policy.copy()
    for col_i, row in enumerate([list(grid.columns)] + grid.values.tolist()):
        for j, v in enumerate(row, 1):
            c = wp.cell(23 + col_i, j, v.item() if hasattr(v, "item") else v)
            if col_i == 0: c.font = H; c.fill = FILL
            elif grid.columns[j - 1] in ("share_kept", "default_rate_kept"): c.number_format = PCT
            elif grid.columns[j - 1] in ("loss_avoided", "margin_forgone", "net_benefit_12m"): c.number_format = EUR
    _widths(wp, [34, 16, 26, 14, 16, 16, 16, 16, 16, 16])

    # ---------- Static evidence sheets ----------
    _static(wb.create_sheet("Data Quality"), dq_log)
    wm = wb.create_sheet("Model")
    res = model["results"].drop(columns=["brier"])
    _static(wm, res, 1, {c: "0.000" for c in ["roc_auc", "precision", "recall"]} | {"flag_rate": PCT})
    fr = model["fairness"]; start = len(res) + 4
    wm.cell(start - 1, 1, "Fairness on hold-out (referral = flagged for human review)").font = B
    _header(wm, start, list(fr.columns))
    for r, rec in enumerate(fr.itertuples(index=False), start + 1):
        for c, v in enumerate(rec, 1):
            cell = wm.cell(r, c, v.item() if hasattr(v, "item") else v)
            if c > 4: cell.number_format = PCT
    _static(wb.create_sheet("UAT"), uat)
    wb.calculation.fullCalcOnLoad = True
    path = OUT / "orion_lending_dashboard.xlsx"
    wb.save(path)
    return path
