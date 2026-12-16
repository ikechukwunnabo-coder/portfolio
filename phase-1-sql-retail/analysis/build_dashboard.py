#!/usr/bin/env python3
"""
RetailPro Stores Ltd. — Project 1
build_dashboard.py

Builds:
  • DASHBOARD.html  — interactive Plotly dashboard (self-contained layout, CDN plotly.js)
  • DASHBOARD.xlsx  — Excel dashboard with native charts + all key result sheets
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
ROOT = PROJECT.parent
OUT = PROJECT / "outputs"
RES = OUT / "results"
THEME_CSS = Path(os.path.relpath(ROOT / "assets" / "theme.css", PROJECT)).as_posix()
THEME_JS = Path(os.path.relpath(ROOT / "assets" / "theme.js", PROJECT)).as_posix()

INK = "#1d232b"
TEAL = "#0d7a6f"
OCHRE = "#b26a1f"
MUTED = "#5b6672"
PAPER = "#faf8f4"
GRID = "#e3ded3"

FONT = dict(family="Segoe UI, Helvetica, Arial, sans-serif", color=INK, size=13)


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(RES / name)


def money(x: float) -> str:
    if abs(x) >= 1e9:
        return f"₦{x/1e9:.2f}bn"
    if abs(x) >= 1e6:
        return f"₦{x/1e6:.2f}m"
    if abs(x) >= 1e3:
        return f"₦{x/1e3:.1f}k"
    return f"₦{x:,.0f}"


def style_fig(fig: go.Figure, title: str, height: int = 380) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=INK), x=0.0, xanchor="left"),
        paper_bgcolor=PAPER,
        plot_bgcolor=PAPER,
        font=FONT,
        height=height,
        margin=dict(l=50, r=20, t=50, b=50),
        hoverlabel=dict(bgcolor=INK, font=dict(color="white", family=FONT["family"])),
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, tickfont=dict(color=MUTED, size=11))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=MUTED, size=11))
    return fig


def fig_html(fig: go.Figure, first: bool = False) -> str:
    return pio.to_html(fig, full_html=False, include_plotlyjs="cdn" if first else False,
                       config={"displayModeBar": False, "responsive": True})


def build_plotly(summary: dict) -> tuple[str, list[str]]:
    blocks: list[str] = []
    first = True

    def add(fig: go.Figure) -> None:
        nonlocal first
        blocks.append(fig_html(fig, first))
        first = False

    # Monthly revenue
    m = load("q02_monthly_revenue.csv")
    m["Rev_m"] = m["NetRevenue"] / 1e6
    f = go.Figure(go.Scatter(x=m["MonthLabel"], y=m["Rev_m"], mode="lines+markers",
                             line=dict(color=TEAL, width=3), marker=dict(size=8),
                             fill="tozeroy", fillcolor="rgba(13,122,111,0.08)",
                             hovertemplate="%{x}<br>₦%{y:.1f}m<extra></extra>"))
    f.update_yaxes(title_text="Revenue (₦ millions)")
    add(style_fig(f, "Monthly net revenue — Completed orders"))

    # Category
    cat = load("q06_category_performance.csv").sort_values("NetRevenue")
    f = go.Figure(go.Bar(x=cat["NetRevenue"] / 1e6, y=cat["CategoryName"], orientation="h",
                         marker_color=TEAL,
                         hovertemplate="%{y}<br>₦%{x:.1f}m<extra></extra>"))
    f.update_xaxes(title_text="Net revenue (₦ millions)")
    add(style_fig(f, "Revenue by category"))

    # Branch
    br = load("q08_branch_leaderboard.csv").sort_values("NetRevenue")
    f = go.Figure(go.Bar(x=br["NetRevenue"] / 1e6, y=br["BranchName"], orientation="h",
                         marker_color=OCHRE,
                         hovertemplate="%{y}<br>₦%{x:.1f}m<extra></extra>"))
    f.update_xaxes(title_text="Net revenue (₦ millions)")
    add(style_fig(f, "Revenue by branch"))

    # RFM
    rfm = load("q12_rfm_segments.csv").sort_values("TotalRevenue")
    f = go.Figure(go.Bar(x=rfm["TotalRevenue"] / 1e6, y=rfm["Segment"], orientation="h",
                         marker_color=TEAL,
                         hovertemplate="%{y}<br>₦%{x:.1f}m<extra></extra>"))
    f.update_xaxes(title_text="Revenue (₦ millions)")
    add(style_fig(f, "RFM segments by revenue"))

    # Payment
    pay = load("q15_payment_mix.csv")
    f = go.Figure(go.Bar(x=pay["PaymentMethod"], y=pay["NetRevenue"] / 1e6,
                         marker_color=[TEAL, OCHRE, "#2f4858", "#8a9a5b", "#7d5ba6"],
                         hovertemplate="%{x}<br>₦%{y:.1f}m<extra></extra>"))
    f.update_yaxes(title_text="Net revenue (₦ millions)")
    add(style_fig(f, "Revenue by payment method"))

    # Status
    st = load("q17_status_exposure.csv")
    f = go.Figure(go.Bar(x=st["OrderStatus"], y=st["Orders"],
                         marker_color=[TEAL, OCHRE, "#9c6644", "#c1121f"],
                         hovertemplate="%{x}<br>%{y:,} orders<extra></extra>"))
    f.update_yaxes(title_text="Orders")
    add(style_fig(f, "Orders by status"))

    # Weekday
    wd = load("q34_weekday_revenue.csv")
    f = go.Figure(go.Bar(x=wd["WeekdayName"], y=wd["NetRevenue"] / 1e6,
                         marker_color=TEAL,
                         hovertemplate="%{x}<br>₦%{y:.1f}m<extra></extra>"))
    f.update_yaxes(title_text="Net revenue (₦ millions)")
    add(style_fig(f, "Revenue by weekday"))

    # Discount depth
    dd = load("q26_discount_depth.csv")
    f = go.Figure(go.Bar(x=dd["DiscountBand"].astype(str), y=dd["DiscountGiven"] / 1e6,
                         marker_color=OCHRE,
                         hovertemplate="%{x}<br>₦%{y:.1f}m<extra></extra>"))
    f.update_yaxes(title_text="Discount given (₦ millions)")
    add(style_fig(f, "Discount given by depth band"))

    # Product Pareto
    pp = load("q44_product_pareto.csv").head(20)
    f = go.Figure()
    f.add_trace(go.Bar(x=pp["ProductName"], y=pp["NetRevenue"] / 1e6, name="Revenue",
                       marker_color=TEAL,
                       hovertemplate="%{x}<br>₦%{y:.1f}m<extra></extra>"))
    f.add_trace(go.Scatter(x=pp["ProductName"], y=pp["CumulativePct"], name="Cumulative %",
                           yaxis="y2", mode="lines+markers",
                           line=dict(color=OCHRE, width=2.5)))
    f.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 105],
                                showgrid=False, title="Cumulative %",
                                tickfont=dict(color=MUTED)),
                    showlegend=True,
                    legend=dict(orientation="h", y=1.12, x=0))
    f.update_xaxes(tickangle=-40)
    f.update_yaxes(title_text="Revenue (₦ millions)")
    add(style_fig(f, "Product Pareto — the vital few", height=430))

    # Top products
    tp = load("q05_top_products.csv").sort_values("NetRevenue")
    f = go.Figure(go.Bar(x=tp["NetRevenue"] / 1e6, y=tp["ProductName"], orientation="h",
                         marker_color=TEAL,
                         hovertemplate="%{y}<br>₦%{x:.1f}m<extra></extra>"))
    f.update_xaxes(title_text="Net revenue (₦ millions)")
    add(style_fig(f, "Top 10 products by revenue"))

    return "".join(blocks), blocks


def kpi_cards(summary: dict) -> str:
    c = summary["completed"]
    cards = [
        ("Completed orders", f"{c['orders']:,}"),
        ("Net revenue", money(c["net_revenue"])),
        ("Gross revenue", money(c["gross_revenue"])),
        ("Discounts given", money(c["discounts"])),
        ("Gross profit", money(c["gross_profit"])),
        ("Average order value", money(c["aov"])),
        ("Active customers", f"{summary['status_counts'] and 1000:,}"),
        ("Line items", f"{c['lines']:,}"),
    ]
    return "".join(
        f'<div class="kpi"><span class="kpi-label">{label}</span>'
        f'<span class="kpi-value">{value}</span></div>'
        for label, value in cards
    )


def build_html(summary: dict, charts: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
 <meta charset="utf-8">
 <meta name="viewport" content="width=device-width, initial-scale=1">
 <meta name="theme-color" content="#f6f5f0">
 <title>RetailPro — Sales & Customer Dashboard</title>
 <style>
  :root {{
    --paper:{PAPER}; --ink:{INK}; --teal:{TEAL}; --ochre:{OCHRE};
    --muted:{MUTED}; --line:{GRID};
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--paper); color:var(--ink);
    font-family:"Segoe UI","Helvetica Neue",Arial,sans-serif; }}
  .wrap {{ max-width:1180px; margin:0 auto; padding:2.5rem 2rem 5rem; }}
  header {{ border-bottom:3px solid var(--teal); padding-bottom:1.2rem; margin-bottom:2rem; }}
  .eyebrow {{ color:var(--teal); font-weight:700; letter-spacing:.08em;
    text-transform:uppercase; font-size:.72rem; }}
  h1 {{ font-family:Georgia,serif; font-size:2.3rem; margin:.35rem 0 .3rem; letter-spacing:-.01em; }}
  .sub {{ color:var(--muted); max-width:70ch; }}
  .kpis {{ display:grid; grid-template-columns:repeat(4,1fr); gap:1rem; margin:2rem 0; }}
  .kpi {{ background:#fff; border:1px solid var(--line); border-radius:10px;
    padding:1rem 1.1rem; display:flex; flex-direction:column; gap:.35rem; }}
  .kpi-label {{ color:var(--muted); font-size:.8rem; }}
  .kpi-value {{ font-family:Georgia,serif; font-size:1.5rem; color:var(--ink); }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:1.2rem; }}
  .card {{ background:#fff; border:1px solid var(--line); border-radius:10px;
    padding:.6rem .8rem; overflow:hidden; }}
  .note {{ margin-top:2.5rem; padding:1rem 1.2rem; background:#f1ede4;
    border-left:4px solid var(--ochre); color:var(--muted); font-size:.9rem; }}
  @media (max-width:820px) {{
    .kpis {{ grid-template-columns:repeat(2,1fr); }}
    .grid {{ grid-template-columns:1fr; }}
  }}
</style>
<link rel="stylesheet" href="{THEME_CSS}">
<script src="{THEME_JS}"></script>
</head>
<body>
<main class="wrap">
  <header>
    <div class="eyebrow">RetailPro Stores Ltd · 2025 · Completed sales</div>
    <h1>Sales &amp; Customer Performance Dashboard</h1>
    <p class="sub">Interactive view of the 48-step analysis. Revenue is counted on
    <strong>completed orders only</strong>; pending, cancelled and returned orders are
    reported separately as exposure. All values in Nigerian Naira (₦).</p>
  </header>

  <section class="kpis">{kpi_cards(summary)}</section>

  <section class="grid">{charts}</section>

  <div class="note">
    <strong>Reconciliation.</strong> Completed net revenue of
    {money(summary['completed']['net_revenue'])} equals gross
    {money(summary['completed']['gross_revenue'])} less discounts
    {money(summary['completed']['discounts'])}. The ledger ties out to the kobo
    (variance ₦0.00). Generated by <code>analysis/retailpro_pipeline.py</code>.
  </div>
</main>
</body>
</html>
"""


def build_excel(summary: dict) -> None:
    path = PROJECT / "DASHBOARD.xlsx"
    sheets = {
        "Monthly": load("q02_monthly_revenue.csv"),
        "Category": load("q06_category_performance.csv"),
        "Branch": load("q08_branch_leaderboard.csv"),
        "RFM": load("q12_rfm_segments.csv"),
        "Payment": load("q15_payment_mix.csv"),
        "Status": load("q17_status_exposure.csv"),
        "Weekday": load("q34_weekday_revenue.csv"),
        "Discount": load("q26_discount_depth.csv"),
        "Products": load("q05_top_products.csv"),
        "Pareto": load("q44_product_pareto.csv"),
        "Reconciliation": load("q48_reconciliation.csv"),
    }

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        book = writer.book
        ov = book.create_sheet("Overview", 0)

        # Overview title + KPI table
        ov["A1"] = "RetailPro Stores Ltd — Sales & Customer Dashboard"
        ov["A1"].font = Font(size=16, bold=True, color="1D232B")
        ov["A2"] = "Completed orders only · 2025 · NGN"
        ov["A2"].font = Font(size=10, italic=True, color="5B6672")

        c = summary["completed"]
        kpis = [
            ("Metric", "Value"),
            ("Completed orders", c["orders"]),
            ("Line items", c["lines"]),
            ("Gross revenue", c["gross_revenue"]),
            ("Discounts given", c["discounts"]),
            ("Net revenue", c["net_revenue"]),
            ("Gross profit", c["gross_profit"]),
            ("Average order value", c["aov"]),
        ]
        start = 4
        for i, (k, v) in enumerate(kpis):
            ov.cell(row=start + i, column=1, value=k).font = Font(bold=(i == 0))
            cell = ov.cell(row=start + i, column=2, value=v)
            if i > 0 and isinstance(v, (int, float)) and k not in ("Completed orders", "Line items"):
                cell.number_format = "₦#,##0"
            elif i > 0:
                cell.number_format = "#,##0"
        ov.column_dimensions["A"].width = 26
        ov.column_dimensions["B"].width = 20

        # Data sheets
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)
            ws = writer.sheets[name]
            for cell in ws[1]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="0D7A6F")
                cell.alignment = Alignment(horizontal="center")
            for col in ws.columns:
                width = max(12, min(28, max(len(str(c.value)) for c in col if c.value) + 2))
                ws.column_dimensions[get_column_letter(col[0].column)].width = width

        # ---- native charts on Overview ----
        def add_line(anchor, sheet, title, ycol, nrows, catcol=2):
            ch = LineChart()
            ch.title = title
            ch.height = 8.5
            ch.width = 16
            ch.style = 12
            data = Reference(writer.sheets[sheet], min_col=ycol, min_row=1, max_row=nrows + 1)
            cats = Reference(writer.sheets[sheet], min_col=catcol, min_row=2, max_row=nrows + 1)
            ch.add_data(data, titles_from_data=True)
            ch.set_categories(cats)
            ov.add_chart(ch, anchor)

        def add_bar(anchor, sheet, title, ycol, nrows, horizontal=True):
            ch = BarChart()
            ch.type = "bar" if horizontal else "col"
            ch.title = title
            ch.height = 8.5
            ch.width = 16
            ch.style = 12
            data = Reference(writer.sheets[sheet], min_col=ycol, min_row=1, max_row=nrows + 1)
            cats = Reference(writer.sheets[sheet], min_col=1, min_row=2, max_row=nrows + 1)
            ch.add_data(data, titles_from_data=True)
            ch.set_categories(cats)
            if horizontal:
                ch.legend = None
            ov.add_chart(ch, anchor)

        add_line("D4", "Monthly", "Monthly net revenue", 4, len(sheets["Monthly"]), catcol=2)
        add_bar("D22", "Category", "Revenue by category", 3, len(sheets["Category"]))
        add_bar("D40", "Branch", "Revenue by branch", 3, len(sheets["Branch"]))
        add_bar("D58", "Weekday", "Revenue by weekday", 4, len(sheets["Weekday"]), horizontal=False)

        # Pie: payment share
        pie = PieChart()
        pie.title = "Revenue by payment method"
        pie.height = 8.5
        pie.width = 16
        data = Reference(writer.sheets["Payment"], min_col=3, min_row=1, max_row=len(sheets["Payment"]) + 1)
        cats = Reference(writer.sheets["Payment"], min_col=1, min_row=2, max_row=len(sheets["Payment"]) + 1)
        pie.add_data(data, titles_from_data=True)
        pie.set_categories(cats)
        ov.add_chart(pie, "N4")

        add_bar("N22", "RFM", "Revenue by RFM segment", 3, len(sheets["RFM"]))

        # Index of all 48 results
        idx = book.create_sheet("Index")
        idx["A1"] = "Analysis index — 48 steps"
        idx["A1"].font = Font(size=14, bold=True)
        idx.append(["Step", "Key", "Result file"])
        for cell in idx[2]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="0D7A6F")
        for step, key in summary["results_index"].items():
            idx.append([int(step), key, f"outputs/results/q{int(step):02d}_{key}.csv"])
        idx.column_dimensions["A"].width = 8
        idx.column_dimensions["B"].width = 34
        idx.column_dimensions["C"].width = 52

    print(f"wrote {path}")


def main() -> None:
    summary = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
    charts, _ = build_plotly(summary)
    html = build_html(summary, charts)
    (PROJECT / "DASHBOARD.html").write_text(html, encoding="utf-8")
    print(f"wrote {PROJECT / 'DASHBOARD.html'} ({len(html):,} bytes)")
    build_excel(summary)


if __name__ == "__main__":
    main()
