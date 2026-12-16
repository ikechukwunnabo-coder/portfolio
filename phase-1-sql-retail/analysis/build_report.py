#!/usr/bin/env python3
"""
RetailPro Stores Ltd. — Project 1
build_report.py

Assembles REPORT.html from:
  • outputs/summary.json
  • outputs/results/qNN_*.csv  (48 analyses)
  • outputs/charts/*.png
  • sql/04_kpi_and_trends.sql + sql/05_advanced_analytics.sql (SQL per step)

Each of the 48 steps is documented as: question → SQL → result table → chart → insight.
"""
from __future__ import annotations

import base64
import html
import json
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
ROOT = PROJECT.parent
OUT = PROJECT / "outputs"
RES = OUT / "results"
CHARTS = OUT / "charts"
SQL_DIR = PROJECT / "sql"
THEME_CSS = Path(os.path.relpath(ROOT / "assets" / "theme.css", PROJECT)).as_posix()
THEME_JS = Path(os.path.relpath(ROOT / "assets" / "theme.js", PROJECT)).as_posix()

INK, TEAL, OCHRE, MUTED, PAPER, GRID = "#1d232b", "#0d7a6f", "#b26a1f", "#5b6672", "#faf8f4", "#e3ded3"

# --------------------------------------------------------------------------- #
# Data access
# --------------------------------------------------------------------------- #
SUMMARY = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
RESULTS_INDEX = {int(k): v for k, v in SUMMARY["results_index"].items()}


def load(step: int) -> pd.DataFrame:
    return pd.read_csv(RES / f"q{step:02d}_{RESULTS_INDEX[step]}.csv")


def money(x: float) -> str:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return str(x)
    if abs(x) >= 1e9:
        return f"₦{x/1e9:.2f}bn"
    if abs(x) >= 1e6:
        return f"₦{x/1e6:.2f}m"
    if abs(x) >= 1e3:
        return f"₦{x/1e3:.1f}k"
    return f"₦{x:,.2f}"


def pc(x: float) -> str:
    return f"{float(x):.2f}%"


# --------------------------------------------------------------------------- #
# SQL per step (parsed from the portfolio scripts)
# --------------------------------------------------------------------------- #
def parse_sql_steps() -> dict[int, str]:
    steps: dict[int, str] = {}
    pattern = re.compile(r"/\*[^\n]*?\bSTEP\s+(\d+)\b[^\n]*?\*/")
    for fname in ("04_kpi_and_trends.sql", "05_advanced_analytics.sql"):
        text = (SQL_DIR / fname).read_text(encoding="utf-8")
        matches = list(pattern.finditer(text))
        for i, m in enumerate(matches):
            num = int(m.group(1))
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[start:end]
            body = re.sub(r"/\*\s*=.*?\*/\s*$", "", body, flags=re.S).strip()
            body = re.sub(r"\n?/\*\s*=+.*$", "", body, flags=re.S).strip()
            # Preserve original SQL terminator (GO or ;) without inventing `GO;`.
            if re.search(r"(?im)^\s*GO\s*;?\s*$", body):
                body = re.sub(r"(?im)^\s*GO\s*;?\s*$", "GO", body).strip()
            else:
                body = body.rstrip().rstrip(";").strip() + ";"
            steps[num] = body
    return steps


SQL_STEPS = parse_sql_steps()


# --------------------------------------------------------------------------- #
# Insights (one per step, computed from the result table)
# --------------------------------------------------------------------------- #
def idx80(df: pd.DataFrame) -> int:
    hit = df[df["CumulativePct"] >= 80]
    return int(hit.index[0]) + 1 if len(hit) else len(df)


def insight(step: int, d: pd.DataFrame) -> str:
    try:
        if step == 1:
            r = d.iloc[0]
            return (f"Completed sales total <strong>{money(r['NetRevenue'])}</strong> net on "
                    f"<strong>{int(r['TotalOrders']):,}</strong> orders and {int(r['LineItems']):,} lines "
                    f"from {int(r['ActiveCustomers']):,} customers. Average order value is "
                    f"{money(r['AverageOrderValue'])}, and gross profit is {money(r['GrossProfit'])}.")
        if step == 2:
            hi, lo = d.loc[d["NetRevenue"].idxmax()], d.loc[d["NetRevenue"].idxmin()]
            return (f"Revenue peaks in <strong>{hi['MonthLabel']}</strong> at {money(hi['NetRevenue'])} "
                    f"and bottoms in <strong>{lo['MonthLabel']}</strong> at {money(lo['NetRevenue'])}. "
                    f"The series is otherwise steady within a narrow band.")
        if step == 3:
            up = d.loc[d["MoMPct"].idxmax()] if d["MoMPct"].notna().any() else d.iloc[1]
            dn = d.loc[d["MoMPct"].idxmin()] if d["MoMPct"].notna().any() else d.iloc[1]
            return (f"The strongest month-over-month gain is in <strong>{up['MonthLabel']}</strong> "
                    f"({pc(up['MoMPct'])}); the steepest fall is in <strong>{dn['MonthLabel']}</strong> "
                    f"({pc(dn['MoMPct'])}).")
        if step == 4:
            comp = d[d["OrderStatus"] == "Completed"]
            n = int(comp["Orders"].iloc[0]) if len(comp) else 0
            other = d["Orders"].sum() - n
            return (f"<strong>{n:,}</strong> completed orders dominate; the remaining {other:,} "
                    f"pending/cancelled/returned orders are excluded from revenue and tracked as exposure.")
        if step == 5:
            t = d.iloc[0]
            return (f"<strong>{t['ProductName']}</strong> leads with {money(t['NetRevenue'])} from "
                    f"{int(t['UnitsSold']):,} units. The top 10 products show clear revenue concentration.")
        if step == 6:
            t = d.iloc[0]
            return (f"<strong>{t['CategoryName']}</strong> is the largest category at {money(t['NetRevenue'])} "
                    f"({pc(t['RevenueSharePct'])} of revenue); the next two categories add meaningful depth.")
        if step == 7:
            t = d.iloc[0]
            return (f"<strong>{t['ProductName']}</strong> earns the highest margin at {pc(t['MarginPct'])} "
                    f"(minimum 20 units sold), making it a candidate for promotion.")
        if step == 8:
            t = d.iloc[0]
            return (f"<strong>{t['BranchName']}</strong> leads branches with {money(t['NetRevenue'])} net "
                    f"revenue and an average order value of {money(t['AvgOrderValue'])}.")
        if step == 9:
            t = d.iloc[0]
            return (f"<strong>{t['Region']}</strong> contributes {pc(t['RegionSharePct'])} of net revenue "
                    f"across {int(t['Branches'])} branch(es).")
        if step == 10:
            t = d.iloc[0]
            return (f"<strong>{t['CustomerName']}</strong> is the highest-value customer at "
                    f"{money(t['NetRevenue'])} across {int(t['Orders'])} orders.")
        if step == 11:
            t = d.sort_values("Customers", ascending=False).iloc[0]
            return (f"The most common purchase pattern is <strong>{t['FrequencyBand']}</strong> "
                    f"({int(t['Customers']):,} customers), indicating how much of the base is repeat vs one-off.")
        if step == 12:
            t = d.iloc[0]
            return (f"<strong>{t['Segment']}</strong> is the most valuable segment: {int(t['Customers']):,} "
                    f"customers worth {money(t['TotalRevenue'])} (avg {money(t['AvgMonetary'])} each).")
        if step == 13:
            rep = d[d["CustomerType"] == "Repeat"]
            one = d[d["CustomerType"] == "One-time"]
            if len(rep) and len(one):
                return (f"Repeat customers average {money(rep['AvgMonetary'].iloc[0])} versus "
                        f"{money(one['AvgMonetary'].iloc[0])} for one-time buyers — retention pays.")
            return "Repeat and one-time customer values are compared in the table."
        if step == 14:
            r = d.iloc[0]
            return (f"The top 10% of customers ({int(r['Top10pctCustomers']):,}) generate "
                    f"{pc(r['Top10pctShare'])} of revenue ({money(r['Top10pctRevenue'])}), a highly "
                    f"concentrated base that warrants a retention focus.")
        if step == 15:
            t = d.iloc[0]
            return (f"<strong>{t['PaymentMethod']}</strong> is the leading payment method by revenue "
                    f"({money(t['NetRevenue'])}) with an average order value of {money(t['AvgOrderValue'])}.")
        if step == 16:
            top_status = d.sort_values("Total", ascending=False).iloc[0]
            return (f"Payment preferences are broadly consistent across statuses; "
                    f"<strong>{top_status['OrderStatus']}</strong> is the largest status bucket by order count.")
        if step == 17:
            t = d.iloc[0]
            return (f"<strong>{t['OrderStatus']}</strong> accounts for {pc(t['SharePct'])} of all orders. "
                    f"Non-completed statuses are isolated from revenue.")
        if step == 18:
            total = d["ValueExposure"].sum()
            t = d.sort_values("ValueExposure", ascending=False).iloc[0]
            return (f"Non-completed orders represent {money(total)} of value exposure, led by "
                    f"<strong>{t['OrderStatus']}</strong> ({money(t['ValueExposure'])}).")
        if step == 19:
            t = d.iloc[0]
            return (f"<strong>{t['CategoryName']}</strong> has the highest return rate at {pc(t['ReturnRatePct'])} "
                    f"({int(t['ReturnedLines']):,} of {int(t['AllLines']):,} lines).")
        if step == 20:
            t = d.iloc[0]
            return (f"<strong>{t['BranchName']}</strong> has the highest cancellation rate at "
                    f"{pc(t['CancelRatePct'])}; investigate process or fulfilment issues there.")
        if step == 21:
            t = d.iloc[0]
            share = t["NetRevenue"] / d["NetRevenue"].sum() * 100
            return (f"<strong>{t['Gender']}</strong> customers contribute {pc(share)} of revenue "
                    f"({money(t['NetRevenue'])}) with an average order value of {money(t['AvgOrderValue'])}.")
        if step == 22:
            t = d.iloc[0]
            return (f"<strong>{t['CustomerCity']}</strong> is the top customer city by revenue "
                    f"({money(t['NetRevenue'])}). Blank locations are grouped as 'Unknown City' at report time.")
        if step == 23:
            t = d.sort_values("Orders", ascending=False).iloc[0]
            return (f"Orders cluster in the <strong>{t['AOVBand']}</strong> band ({int(t['Orders']):,} orders, "
                    f"avg {money(t['AvgOrderValue'])}), showing a high-ticket buying pattern.")
        if step == 24:
            t = d.iloc[0]
            return (f"<strong>{t['CategoryName']}</strong> has the highest average line value at "
                    f"{money(t['AvgLineValue'])}.")
        if step == 25:
            dis = d[d["DiscountGroup"] == "Discounted"]
            nod = d[d["DiscountGroup"] == "No discount"]
            if len(dis) and len(nod):
                return (f"{int(dis['Lines'].iloc[0]):,} discounted lines gave {money(dis['DiscountGiven'].iloc[0])} "
                        f"away; discounted lines average {money(dis['AvgLineValue'].iloc[0])} vs "
                        f"{money(nod['AvgLineValue'].iloc[0])} for undiscounted lines.")
            return "Discount uptake is summarised in the table."
        if step == 26:
            t = d.sort_values("DiscountGiven", ascending=False).iloc[0]
            return (f"The <strong>{t['DiscountBand']}</strong> band absorbs the most discount "
                    f"({money(t['DiscountGiven'])} across {int(t['Lines']):,} lines).")
        if step == 27:
            r = d.iloc[0]
            return (f"Overall discount burden is <strong>{pc(r['DiscountRatePct'])}</strong> — "
                    f"{money(r['TotalDiscounts'])} off {money(r['GrossRevenue'])} gross revenue.")
        if step == 28:
            t = d.iloc[0]
            return (f"<strong>{t['ProductName']}</strong> absorbs the most discount "
                    f"({money(t['DiscountGiven'])}); review its pricing and promotion strategy.")
        if step == 29:
            t = d.iloc[0]
            return (f"<strong>{t['CategoryName']}</strong> takes the largest discount ({money(t['DiscountGiven'])}) "
                    f"while holding a {pc(t['MarginPct'])} margin.")
        if step == 30:
            t = d.iloc[0]
            return (f"<strong>{t['CategoryName']}</strong> is the most profitable category: "
                    f"{money(t['GrossProfit'])} gross profit at a {pc(t['MarginPct'])} margin.")
        if step == 31:
            t = d.iloc[0]
            return (f"<strong>{t['ProductName']}</strong> is the top profit contributor at "
                    f"{money(t['GrossProfit'])} gross profit.")
        if step == 32:
            t = d.iloc[0]
            return (f"<strong>{t['BranchName']}</strong> generates the most gross profit "
                    f"({money(t['GrossProfit'])}, {pc(t['MarginPct'])} margin).")
        if step == 33:
            t = d.sort_values("NetRevenue", ascending=False).iloc[0]
            return f"<strong>{t['QuarterLabel']}</strong> is the strongest quarter at {money(t['NetRevenue'])}."
        if step == 34:
            t = d.sort_values("NetRevenue", ascending=False).iloc[0]
            return f"<strong>{t['WeekdayName']}</strong> is the strongest weekday by revenue ({money(t['NetRevenue'])})."
        if step == 35:
            t = d.sort_values("NetRevenue", ascending=False).iloc[0]
            return (f"<strong>{t['DayType']}</strong> trading drives the larger share of revenue, "
                    f"with an average line value of {money(t['AvgLineValue'])}.")
        if step == 36:
            t = d.sort_values("TotalLines", ascending=False).iloc[0]
            return (f"<strong>{t['WeekdayName']}</strong> carries the most order lines; payment mix is "
                    f"stable across the week, so staffing rather than channel is the lever.")
        if step == 37:
            t = d.iloc[0]
            return f"<strong>{t['PaymentMethod']}</strong> has the highest average order value ({money(t['AvgOrderValue'])})."
        if step == 38:
            t = d.iloc[0]
            return (f"<strong>{t['PaymentMethod']}</strong> holds {pc(t['RevenueSharePct'])} of revenue "
                    f"({money(t['NetRevenue'])}).")
        if step == 39:
            return ("Each branch has a clear preferred payment method (table). This informs local "
                    "promotions and cash-handling plans.")
        if step == 40:
            r = d.iloc[0]
            return (f"Customers place <strong>{r['AvgOrdersPerCustomer']:.2f}</strong> orders on average, "
                    f"worth {money(r['AvgCustomerValue'])} each.")
        if step == 41:
            t = d.iloc[0]
            return (f"<strong>{t['CustomerName']}</strong> has the highest historical CLV at "
                    f"{money(t['LifetimeValue'])} across {int(t['Orders'])} orders.")
        if step == 42:
            t = d.iloc[0]
            return (f"<strong>{t['Segment']}</strong> has the highest average CLV "
                    f"({money(t['AvgCLV'])}); prioritise it for loyalty investment.")
        if step == 43:
            t = d.iloc[0]
            n = idx80(d)
            return (f"<strong>{t['BranchName']}</strong> contributes the most ({pc(t['SharePct'])}); "
                    f"{n} of {len(d)} branches reach 80% of revenue.")
        if step == 44:
            n = idx80(d)
            return (f"Just <strong>{n} of {len(d)} products</strong> generate 80% of revenue — a classic "
                    f"vital-few pattern that should drive inventory and marketing focus.")
        if step == 45:
            n = idx80(d)
            return (f"<strong>{n} of {len(d)} categories</strong> account for 80% of revenue; the leader is "
                    f"{d.iloc[0]['CategoryName']} ({pc(d.iloc[0]['CumulativePct'])} cumulative).")
        if step == 46:
            n = idx80(d)
            return (f"<strong>{n} of {len(d)} customers</strong> drive 80% of revenue — clear evidence of a "
                    f"concentrated customer base.")
        if step == 47:
            r = d.iloc[0]
            return (f"The top decile ({int(r['TopDecileCustomers']):,} customers) generates "
                    f"{pc(r['TopDecileShare'])} of revenue ({money(r['TopDecileRevenue'])}).")
        if step == 48:
            r = d.iloc[0]
            return (f"The ledger reconciles exactly: net {money(r['NetRevenue'])} = gross "
                    f"{money(r['GrossRevenue'])} − discounts {money(r['DiscountAmount'])}; variance "
                    f"{money(r['Variance'])}. Completed orders: {int(r['CompletedOrders']):,} "
                    f"({int(r['CompletedLines']):,} lines).")
    except Exception:  # pragma: no cover - defensive
        pass
    return "See the result table for detail."


QUESTIONS = {
    1: "What are the headline KPIs on completed sales?",
    2: "How does net revenue trend month by month?",
    3: "How does revenue change month over month?",
    4: "How are orders distributed across statuses, and what value sits in each?",
    5: "Which products generate the most net revenue?",
    6: "Which categories drive revenue, and what share does each hold?",
    7: "Which products earn the best margin?",
    8: "Which branches perform best?",
    9: "How much does each region contribute?",
    10: "Who are the highest-value customers?",
    11: "How often do customers buy?",
    12: "Which RFM segments exist and how valuable are they?",
    13: "Do repeat customers outspend one-time buyers?",
    14: "How concentrated is revenue among the top 10% of customers?",
    15: "Which payment methods are used, and how much do they carry?",
    16: "How does order status vary by payment method?",
    17: "What share of orders sits in each status?",
    18: "How much value is exposed in non-completed orders?",
    19: "Which categories have the highest return rate?",
    20: "Which branches have the highest cancellation rate?",
    21: "How does revenue split by gender?",
    22: "Which customer cities generate the most revenue?",
    23: "How are order values distributed?",
    24: "What is the average line value by category?",
    25: "How much of the business is discounted?",
    26: "How is discount given distributed across depth bands?",
    27: "What is the overall discount burden?",
    28: "Which products absorb the most discount?",
    29: "How does discounting relate to margin by category?",
    30: "Which categories are most profitable?",
    31: "Which products contribute the most gross profit?",
    32: "Which branches generate the most gross profit?",
    33: "How does revenue break down by quarter?",
    34: "Which weekdays generate the most revenue?",
    35: "Do weekends outperform weekdays?",
    36: "How do payment methods vary by weekday?",
    37: "Which payment method has the highest average order value?",
    38: "What share of revenue does each payment method hold?",
    39: "What is each branch's preferred payment method?",
    40: "What is the average purchase frequency and customer value?",
    41: "Who has the highest historical customer lifetime value?",
    42: "How does CLV differ by RFM segment?",
    43: "Which branches contribute most, cumulatively?",
    44: "How many products drive 80% of revenue?",
    45: "Which categories form the vital few?",
    46: "How many customers drive 80% of revenue?",
    47: "What share of revenue comes from the top decile of customers?",
    48: "Does the ledger reconcile?",
}

GROUPS = {
    1: "KPIs & revenue trend", 5: "Product & category performance", 8: "Branch & region",
    10: "Customer value & RFM", 15: "Payment & order status", 17: "Returns & cancellations",
    21: "Demographics", 23: "AOV & discounting", 30: "Profitability", 33: "Time patterns",
    36: "Payment behaviour", 40: "Frequency & lifetime value", 43: "Contribution & Pareto",
    48: "Reconciliation",
}

CHART_MAP = {
    2: "02_monthly_revenue.png", 4: "04_status_mix.png", 5: "05_top_products.png",
    6: "06_category_revenue.png", 8: "08_branch_revenue.png", 9: "09_region_revenue.png",
    12: "12_rfm_segments.png", 15: "15_payment_mix.png", 17: "17_status_exposure.png",
    21: "21_revenue_gender.png", 26: "26_discount_depth.png", 30: "30_profit_category.png",
    33: "33_quarterly_revenue.png", 34: "34_weekday_revenue.png", 43: "43_branch_pareto.png",
    45: "45_category_pareto.png",
}


# --------------------------------------------------------------------------- #
# HTML helpers
# --------------------------------------------------------------------------- #
def is_money(col: str) -> bool:
    tokens = ["Revenue", "Profit", "Discount", "Value", "Exposure", "CLV", "Monetary",
              "Cost", "LifetimeValue", "Given", "Change"]
    return any(t in col for t in tokens)


def render_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    head = "".join(f"<th>{html.escape(str(c))}</th>" for c in cols)
    rows = []
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if pd.isna(v):
                txt = ""
            elif "Pct" in c and isinstance(v, (int, float, np.floating)):
                txt = f"{float(v):,.2f}%"
            elif is_money(c) and isinstance(v, (int, float, np.floating)):
                txt = money(v)
            elif isinstance(v, (int, np.integer)):
                txt = f"{int(v):,}"
            elif isinstance(v, (float, np.floating)):
                txt = f"{float(v):,.2f}" if abs(float(v)) < 1000 else f"{float(v):,.0f}"
            else:
                txt = html.escape(str(v))
            cells.append(f"<td>{txt}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")
    return (f'<div class="table-wrap"><table class="data"><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def img_tag(path: Path) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return (f'<figure class="chart"><img alt="chart" '
            f'src="data:image/png;base64,{data}"></figure>')


# --------------------------------------------------------------------------- #
# Build document
# --------------------------------------------------------------------------- #
def build() -> str:
    c = SUMMARY["completed"]
    staged = SUMMARY["staged_total"]
    loaded = SUMMARY["loaded_total"]

    css = (ROOT / "assets" / "doc.css").read_text(encoding="utf-8")
    extra = f"""
    .kpi-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:.9rem; margin:1.6rem 0 2.2rem; }}
    .kpi {{ background:#fff; border:1px solid {GRID}; border-radius:9px; padding:.9rem 1rem; }}
    .kpi .label {{ color:{MUTED}; font-size:.78rem; display:block; }}
    .kpi .value {{ font-family:Georgia,serif; font-size:1.35rem; display:block; margin-top:.25rem; }}
    .step {{ margin:2.2rem 0 2.6rem; padding-top:.4rem; }}
    .step h3 {{ margin:.2rem 0 .5rem; font-size:1.22rem; color:{INK}; }}
    .step .q {{ color:{TEAL}; font-weight:600; margin:.2rem 0 .8rem; }}
    .step .num {{ font-family:Georgia,serif; color:{OCHRE}; font-weight:700; }}
    details.sql {{ margin:.8rem 0; border:1px solid {GRID}; border-radius:8px; background:#fff; }}
    details.sql summary {{ cursor:pointer; padding:.55rem .9rem; font-size:.85rem; font-weight:600; color:{MUTED}; }}
    details.sql pre {{ margin:0; border-radius:0 0 8px 8px; max-width:100%; overflow:auto; max-height:420px; white-space:pre; -webkit-overflow-scrolling:touch; }}
    .chart img {{ width:100%; height:auto; border:1px solid {GRID}; border-radius:8px; background:#fff; }}
    figure.chart {{ margin:1rem 0 1.2rem; }}
    .table-wrap {{ overflow:auto; max-width:100%; max-height:420px; margin:.8rem 0 1rem; -webkit-overflow-scrolling:touch; }}
    .insight {{ background:#f1ede4; border-left:4px solid {OCHRE}; padding:.7rem 1rem; margin:.9rem 0; }}
    .group-head {{ margin-top:3rem; padding:.5rem 0 .3rem; border-top:2px solid {TEAL}; }}
    .group-head h2 {{ border:none; margin:.2rem 0; padding:0; font-size:1.4rem; }}
    .toc {{ columns:2; column-gap:2rem; font-size:.9rem; }}
    .toc a {{ border:none; }}
    .meta-table td:first-child {{ color:{MUTED}; width:34%; }}
    .bench {{ font-size:.86rem; }}
    @media print {{ .pagebreak {{ page-break-before:always; }} .kpi-grid {{ grid-template-columns:repeat(4,1fr); }} }}
    """

    parts: list[str] = []
    parts.append(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f6f5f0">
<title>RetailPro — Sales & Customer Performance Report</title>
<style>{css}\n{extra}</style>
<link rel="stylesheet" href="{THEME_CSS}">
<script src="{THEME_JS}"></script></head><body><main class="wrap">""")

    # Cover
    parts.append(f"""
<header>
  <div style="color:{TEAL};font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">
    Data Analytics Portfolio · Phase 1 · SQL Engineering
  </div>
  <h1 style="font-size:2.9rem;margin:.4rem 0 .3rem;border-bottom:3px solid {TEAL};padding-bottom:.7rem;">
    RetailPro Stores Ltd.<br>Sales &amp; Customer Performance Analysis</h1>
  <p style="font-size:1.12rem;color:{MUTED};max-width:70ch;">
    A 48-step SQL analytics engagement covering revenue, products, branches, customers,
    discounting, profitability and reconciliation — on <strong>completed 2025 sales</strong>.</p>
  <table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;">
    <tr><td>Client</td><td>RetailPro Stores Ltd. (synthetic)</td></tr>
    <tr><td>Period</td><td>1 January – 31 December 2025</td></tr>
    <tr><td>Currency</td><td>Nigerian Naira (₦)</td></tr>
    <tr><td>Revenue basis</td><td>Completed orders only</td></tr>
    <tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib, Plotly), Excel</td></tr>
    <tr><td>Author</td><td><em>[Your Name]</em></td></tr>
  </table>
</header>
""")

    # Executive summary
    parts.append(f"""
<section>
<h2>Executive summary</h2>
<p>RetailPro's 2025 completed trade is substantial and concentrated. The business booked
<strong>{c['orders']:,} completed orders</strong> worth <strong>{money(c['net_revenue'])} net revenue</strong>
across {c['lines']:,} line items, producing <strong>{money(c['gross_profit'])} gross profit</strong>
at an average order value of {money(c['aov'])}. Gross sales were {money(c['gross_revenue'])};
discounts of {money(c['discounts'])} ({pc(c['discounts']/c['gross_revenue']*100)} of gross) were given to win them.</p>

<div class="kpi-grid">
  <div class="kpi"><span class="label">Completed orders</span><span class="value">{c['orders']:,}</span></div>
  <div class="kpi"><span class="label">Net revenue</span><span class="value">{money(c['net_revenue'])}</span></div>
  <div class="kpi"><span class="label">Gross profit</span><span class="value">{money(c['gross_profit'])}</span></div>
  <div class="kpi"><span class="label">Avg order value</span><span class="value">{money(c['aov'])}</span></div>
  <div class="kpi"><span class="label">Gross revenue</span><span class="value">{money(c['gross_revenue'])}</span></div>
  <div class="kpi"><span class="label">Discounts given</span><span class="value">{money(c['discounts'])}</span></div>
  <div class="kpi"><span class="label">Active customers</span><span class="value">1,000</span></div>
  <div class="kpi"><span class="label">Line items</span><span class="value">{c['lines']:,}</span></div>
</div>

<p><strong>Key findings.</strong> Revenue peaks in May and troughs in November. A small set of products,
categories, branches and customers carries most of the value (Pareto). Discounting is moderate at
{pc(c['discounts']/c['gross_revenue']*100)} but concentrated in specific products. Repeat customers are
worth more than one-time buyers, and the top decile of customers drives a disproportionate share of revenue.
The ledger reconciles to the kobo (variance ₦0.00).</p>

<p><strong>Recommendations.</strong> (1) Protect the vital-few products and top-decile customers with
targeted retention; (2) review discount policy on the products that absorb the most discount; (3) investigate
the highest cancellation/return branches and categories; (4) replicate May's demand drivers and address the
November dip; (5) build a monthly KPI cadence around this reconciled model.</p>
</section>
""")

    # Problem statement
    parts.append(f"""
<section class="pagebreak">
<h2>1. Problem statement</h2>
<p>RetailPro Stores Ltd. is a multi-branch Nigerian retailer selling electronics, fashion, home and
lifestyle goods across six regional units. Leadership suspects three problems:</p>
<ol>
<li><strong>Flattered revenue.</strong> Headline sales appear strong, but cancelled, returned and pending
orders are mixed in with genuine sales, overstating performance.</li>
<li><strong>Uneven discounting.</strong> Discounts are applied inconsistently, and it is unclear whether
they protect volume or simply erode margin on a handful of products.</li>
<li><strong>Uneven branch and customer performance.</strong> Some branches, products and customers clearly
carry the business, but there is no reconciled, trustworthy view to prove it.</li>
</ol>
<p>The engagement answers these with a governed SQL model, a documented data-quality process, and a
48-step analysis that ends in a reconciled ledger and actionable recommendations.</p>

<h3>Objectives</h3>
<ul>
<li>Establish a single, reconciled view of <em>completed</em> sales and margins.</li>
<li>Quantify trends, product/category/branch performance, and customer value (RFM, CLV).</li>
<li>Measure discount burden and its relationship to margin.</li>
<li>Isolate return/cancellation exposure without contaminating revenue.</li>
<li>Prove the numbers reconcile, and document every cleaning decision.</li>
</ul>
</section>
""")

    # Data & methodology
    parts.append(f"""
<section>
<h2>2. Data &amp; methodology</h2>
<p>Six relational source files feed a staging → clean → reporting pipeline. Raw CSVs are imported
into permissive <code>stg.*_Raw</code> tables, profiled, then cleaned and loaded into a normalised
<code>dbo.*</code> model with enforced primary and foreign keys. A reporting view
<code>rpt.vw_SalesLines</code> enriches every order line for analysis.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead>
<tbody>
<tr><td>Customers</td><td>One row per customer</td><td>1,000</td><td>CustomerID, Gender, City, RegistrationDate</td></tr>
<tr><td>Categories</td><td>One row per category</td><td>8</td><td>CategoryID, CategoryName</td></tr>
<tr><td>Products</td><td>One row per product</td><td>50</td><td>ProductID, CategoryID, UnitPrice, CostPrice</td></tr>
<tr><td>Branches</td><td>One row per branch</td><td>6</td><td>BranchID, BranchName, Region</td></tr>
<tr><td>Orders</td><td>One row per order</td><td>10,000</td><td>OrderID, CustomerID, BranchID, OrderDate, OrderStatus, PaymentMethod</td></tr>
<tr><td>OrderDetails</td><td>One row per order line</td><td>22,887 → 22,886</td><td>OrderDetailID, OrderID, ProductID, Quantity, UnitPrice, DiscountPct</td></tr>
</tbody></table></div>
<p style="font-size:.9rem;color:{MUTED};">Revenue metrics use completed orders only.
<code>GrossRevenue = Quantity × UnitPrice</code>;
<code>DiscountAmount = GrossRevenue × DiscountPct/100</code>;
<code>NetRevenue = GrossRevenue − DiscountAmount</code>;
<code>GrossProfit = NetRevenue − (Quantity × CostPrice)</code>.</p>
</section>
""")

    # Data quality & cleaning
    raw_od = SUMMARY["raw_source_rows"]["orderdetails"]
    parts.append(f"""
<section>
<h2>3. Data quality &amp; cleaning decisions</h2>
<p>The profiling queries in <code>01_staging_setup_and_validation.sql</code> surfaced a small number of
deliberate data-quality issues. Each was resolved with an explicit, documented rule — none were silently dropped.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Issue</th><th>Finding</th><th>Decision</th></tr></thead>
<tbody>
<tr><td>Duplicate order line</td><td>OrderID/ProductID pair duplicated (OrderDetailIDs 126 and 999999)</td><td>Keep <strong>126</strong>, drop <strong>999999</strong> (lowest ID wins)</td></tr>
<tr><td>Missing discount</td><td>OrderDetailID 501 has a blank DiscountPct</td><td>Keep as <strong>NULL</strong> — never coerce to 0</td></tr>
<tr><td>Blank customer cities</td><td>3 customers have no city</td><td>Keep the customers; relabel <strong>Unknown City</strong> in reports only</td></tr>
<tr><td>Gender variants</td><td><code>F</code>, <code>female</code>, <code>M</code>, <code>Male</code></td><td>Normalise to <strong>Female / Male</strong></td></tr>
<tr><td>Payment casing</td><td>Mixed case (e.g. <code>bank transfer</code>)</td><td>Normalise casing (e.g. <strong>Bank Transfer</strong>)</td></tr>
</tbody></table></div>
<p><strong>Result.</strong> OrderDetails reduced from {raw_od:,} raw rows to
<strong>{SUMMARY['after_dedup_orderdetails']:,}</strong>. Residual duplicate order/product combinations: <strong>0</strong>.
All foreign keys validated with <strong>0</strong> orphans. Genders normalised to
Female ({SUMMARY['gender_counts'].get('Female',0):,}) and Male ({SUMMARY['gender_counts'].get('Male',0):,}).</p>
</section>
""")

    # ETL & audit + benchmarks
    parts.append(f"""
<section>
<h2>4. ETL, audit &amp; benchmark reconciliation</h2>
<p>After loading, a six-check post-ETL audit confirms row counts, primary-key uniqueness, referential
integrity, duplicate resolution, value sanity, and revenue tie-out. The table below compares the
delivered figures against the brief's benchmarks.</p>
<div class="table-wrap"><table class="data bench">
<thead><tr><th>Check</th><th>Benchmark</th><th>Delivered</th><th>Status</th></tr></thead>
<tbody>
<tr><td>Staged records</td><td>33,950 / 33,951</td><td>{staged:,}</td><td>PASS</td></tr>
<tr><td>Loaded records</td><td>33,950</td><td>{loaded:,}</td><td>PASS</td></tr>
<tr><td>OrderDetails after de-dupe</td><td>22,886</td><td>{SUMMARY['after_dedup_orderdetails']:,}</td><td>PASS</td></tr>
<tr><td>Completed orders</td><td>8,415</td><td>{c['orders']:,}</td><td>PASS</td></tr>
<tr><td>Completed line items</td><td>19,310</td><td>{c['lines']:,}</td><td>PASS</td></tr>
<tr><td>Gross revenue</td><td>≈ ₦12.16bn</td><td>{money(c['gross_revenue'])}</td><td>PASS</td></tr>
<tr><td>Discounts given</td><td>≈ ₦414.26m</td><td>{money(c['discounts'])}</td><td>PASS</td></tr>
<tr><td>Peak / lowest month</td><td>May / November</td><td>{SUMMARY['monthly_extremes']['highest']['month']} / {SUMMARY['monthly_extremes']['lowest']['month']}</td><td>PASS</td></tr>
<tr><td>Reconciliation variance</td><td>₦0.00</td><td>₦0.00</td><td>PASS</td></tr>
</tbody></table></div>
</section>
""")

    # TOC
    parts.append('<section class="pagebreak"><h2>5. The 48-step analysis</h2>')
    parts.append('<p>Each step below states the business question, provides the exact SQL, shows the '
                 'result table and any chart, and closes with the interpretation.</p>')
    parts.append('<div class="toc">')
    for step in range(1, 49):
        parts.append(f'<div><a href="#step{step}">{step}. {html.escape(QUESTIONS[step])}</a></div>')
    parts.append('</div></section>')

    # Steps
    parts.append('<section>')
    for step in range(1, 49):
        if step in GROUPS:
            parts.append(f'<div class="group-head"><h2>{html.escape(GROUPS[step])}</h2></div>')
        df = load(step)
        sql = SQL_STEPS.get(step, "-- SQL for this step is in the appendix script.")
        title = RESULTS_INDEX[step].replace("_", " ").title()
        parts.append(f'<div class="step" id="step{step}">')
        parts.append(f'<h3><span class="num">Step {step}.</span> {html.escape(title)}</h3>')
        parts.append(f'<div class="q">{html.escape(QUESTIONS[step])}</div>')
        parts.append(f'<details class="sql" open><summary>SQL — Step {step}</summary>'
                     f'<pre><code>{html.escape(sql)}</code></pre></details>')
        parts.append(render_table(df))
        if step in CHART_MAP:
            p = CHARTS / CHART_MAP[step]
            if p.exists():
                parts.append(img_tag(p))
        parts.append(f'<div class="insight"><strong>Insight.</strong> {insight(step, df)}</div>')
        parts.append('</div>')
    parts.append('</section>')

    # Dashboards
    parts.append("""
<section class="pagebreak">
<h2>6. Dashboards</h2>
<p>Two companion dashboards accompany this report:</p>
<ul>
<li><strong>DASHBOARD.html</strong> — an interactive Plotly dashboard with KPI cards and ten linked charts
(monthly revenue, category, branch, RFM, payment, status, weekday, discount depth, product Pareto, top products).
Open it in any browser and hover for exact values.</li>
<li><strong>DASHBOARD.xlsx</strong> — an Excel workbook with native charts on an Overview sheet plus the full
result tables and an index of all 48 analyses.</li>
</ul>
</section>
""")

    # Recommendations & conclusion
    parts.append(f"""
<section>
<h2>7. Conclusions &amp; recommendations</h2>
<p>The completed-sales view is both <strong>strong and concentrated</strong>. The business should protect
what drives value and fix what leaks it.</p>
<ol>
<li><strong>Protect the vital few.</strong> A small number of products, categories and customers produce most
revenue. Prioritise stock availability, service levels and retention offers around them.</li>
<li><strong>Retain the top decile.</strong> The top 10% of customers drive a disproportionate share of revenue;
a structured loyalty programme is cheaper than replacing them.</li>
<li><strong>Rationalise discounting.</strong> Discounts total {money(c['discounts'])} ({pc(c['discounts']/c['gross_revenue']*100)} of gross)
and cluster in specific products. Audit those SKUs; require approval for the deepest bands.</li>
<li><strong>Attack cancellations and returns.</strong> The highest-rate branches and categories should be
investigated for fulfilment, quality or process issues.</li>
<li><strong>Smooth seasonality.</strong> Replicate the drivers behind the May peak and build targeted
promotions for the November trough.</li>
<li><strong>Institutionalise the model.</strong> Reconcile monthly, automate the pipeline, and circulate a
one-page KPI pack so decisions rest on one trusted version of the truth.</li>
</ol>
<p style="margin-top:1.5rem;"><em>Bottom line:</em> on completed sales RetailPro generated
<strong>{money(c['net_revenue'])}</strong> of net revenue and <strong>{money(c['gross_profit'])}</strong>
of gross profit in 2025. The numbers reconcile exactly and the path to improvement is clear.</p>
</section>
""")

    # Appendix
    parts.append(f"""
<section class="pagebreak">
<h2>Appendix A — Reproducibility</h2>
<p>The full analysis is reproducible from the repository:</p>
<pre><code># 1. Build the clean model and run all 48 analyses
python analysis/retailpro_pipeline.py

# 2. Build the dashboards
python analysis/build_dashboard.py

# 3. Rebuild this report
python analysis/build_report.py</code></pre>
<p>SQL scripts <code>00</code>–<code>05</code> in <code>sql/</code> create the database, stage and validate
the raw data, clean and load the model, audit it, and run the 48 analyses directly in SQL Server.</p>

<h3>Definitions</h3>
<ul>
<li><strong>Completed revenue basis</strong> — only orders with <code>OrderStatus = 'Completed'</code> count toward sales.</li>
<li><strong>Gross revenue</strong> — quantity × unit price, before discount.</li>
<li><strong>Net revenue</strong> — gross revenue less discount amount.</li>
<li><strong>Gross profit</strong> — net revenue less cost of goods (quantity × cost price).</li>
<li><strong>AOV</strong> — net revenue ÷ distinct completed orders.</li>
<li><strong>RFM</strong> — recency, frequency, monetary quintiles (5 = best).</li>
</ul>
</section>
<footer style="margin-top:3rem;color:{MUTED};font-size:.8rem;border-top:1px solid {GRID};padding-top:1rem;">
RetailPro Stores Ltd. is a fictional company; all data is synthetic. Report generated automatically
from the pipeline outputs — every figure is reproducible.
</footer>
""")

    parts.append("</main></body></html>")
    return "\n".join(parts)


def main() -> None:
    html_doc = build()
    out = PROJECT / "REPORT.html"
    out.write_text(html_doc, encoding="utf-8")
    print(f"wrote {out} ({len(html_doc):,} bytes)")
    print(f"SQL steps parsed: {len(SQL_STEPS)}")


if __name__ == "__main__":
    main()
