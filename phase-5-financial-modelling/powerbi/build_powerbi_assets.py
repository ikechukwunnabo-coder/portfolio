#!/usr/bin/env python3
"""
Phase 5 — Meridian Advisory Partners
build_powerbi_assets.py

Writes the Power BI–ready star schema to powerbi/data/, then renders:
  • star_schema.png       — dimensional model diagram
  • dashboard_mockup.png  — target report layout
  • summary.json          — KPI values used in the docs
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT / "analysis"))
import finance_pipeline as fp

DATA = HERE / "data"
DATA.mkdir(parents=True, exist_ok=True)

INK, TEAL, OCHRE, MUTED, PAPER, GRID = "#1d232b", "#0d7a6f", "#b26a1f", "#5b6672", "#faf8f4", "#e3ded3"
PURPLE, SLATE, OLIVE, RED, GREEN = "#7d5ba6", "#2f4858", "#8a9a5b", "#b23b3b", "#2f7d4f"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID,
                     "axes.labelcolor": INK, "axes.titlecolor": INK, "font.size": 10})


def write_csv(df: pd.DataFrame, name: str) -> None:
    df.to_csv(DATA / name, index=False)


def build_star_schema() -> dict:
    c = fp.load_clean()
    m = fp.monthly_model(c)
    cm = fp.contract_models(c)
    bm = fp.budget_models(c, m["pnl"])
    fm = fp.forecast_models(c, m)
    mk = fp.market_model(c, cm)

    clients = c["clients"][["ClientID", "ClientName", "Industry", "Segment", "Region",
                            "AcquisitionYear", "CreditTermsDays", "AccountManager"]].copy()
    write_csv(clients, "DimClients.csv")

    contracts = c["contracts"][["ContractID", "ClientID", "ServiceLine", "BillingModel",
                               "StartDate", "EndDate", "NetValue", "DurationMonths",
                               "Status", "DeliveryLead", "ClientSatisfaction", "IsValid"]].copy()
    contracts["StartDate"] = contracts["StartDate"].dt.strftime("%Y-%m-%d")
    contracts["EndDate"] = contracts["EndDate"].dt.strftime("%Y-%m-%d")
    contracts["IsValid"] = contracts["IsValid"].astype(int)
    write_csv(contracts, "DimContracts.csv")

    dates = pd.DataFrame({"Date": pd.date_range("2024-01-01", "2026-12-31", freq="D")})
    dates["Year"] = dates["Date"].dt.year
    dates["Quarter"] = "Q" + dates["Date"].dt.quarter.astype(str)
    dates["Month"] = dates["Date"].dt.month
    dates["MonthName"] = dates["Date"].dt.strftime("%b")
    dates["YearMonth"] = dates["Date"].dt.strftime("%Y-%m")
    dates["Date"] = dates["Date"].dt.strftime("%Y-%m-%d")
    dates["MonthIndex"] = (pd.to_datetime(dates["Date"]).dt.year - 2024) * 12 + dates["Month"]
    dates["IsForecast"] = (dates["Year"] == 2026).astype(int)
    write_csv(dates, "DimDate.csv")

    service = mk["market"][["ServiceLine", "MarketSize2025", "GrowthPct"]].copy()
    write_csv(service, "DimServiceLine.csv")

    comp = mk["competitors"].copy()
    comp["IsUs"] = comp["Competitor"].eq("Meridian Advisory Partners").astype(int)
    write_csv(comp, "DimCompetitor.csv")

    scen = fm["scenarios"][["Scenario"]].drop_duplicates().copy()
    scen["Growth"] = scen["Scenario"].map({"Base": 0.007, "Best": 0.013, "Worst": -0.004})
    scen["CollectionRate"] = scen["Scenario"].map({"Base": 0.92, "Best": 0.95, "Worst": 0.85})
    scen["ScenarioID"] = range(1, len(scen) + 1)
    write_csv(scen[["ScenarioID", "Scenario", "Growth", "CollectionRate"]], "DimScenario.csv")

    inv = c["invoices"].copy()
    inv["InvoiceDate"] = inv["InvoiceDate"].dt.strftime("%Y-%m-%d")
    inv["PaidDate"] = inv["PaidDate"].dt.strftime("%Y-%m-%d")
    inv["IsPaid"] = inv["IsPaid"].astype(int)
    inv["DaysToPay"] = (pd.to_datetime(inv["PaidDate"]) - pd.to_datetime(inv["InvoiceDate"])).dt.days
    inv["PaymentTermsDays"] = inv["PaymentTermsDays"].astype(int)
    inv = inv[["InvoiceID", "ContractID", "ClientID", "InvoiceDate", "Amount", "Status",
               "PaidDate", "PaymentTermsDays", "IsPaid", "DaysToPay"]]
    write_csv(inv, "FactInvoices.csv")

    costs = c["costs"].copy()
    costs["CostID"] = range(1, len(costs) + 1)
    costs["MonthDate"] = costs["Month"].dt.strftime("%Y-%m-%d")
    costs["CostOutlier"] = costs["Outlier"].fillna(False).astype(int)
    costs = costs[["CostID", "ContractID", "MonthDate", "DirectLabor", "Subcontractor",
                   "Expenses", "TotalDirectCost", "CostOutlier"]]
    write_csv(costs, "FactContractCosts.csv")

    opex = c["opex"].copy()
    opex["OpexID"] = range(1, len(opex) + 1)
    opex["MonthDate"] = opex["Month"].dt.strftime("%Y-%m-%d")
    opex = opex[["OpexID", "MonthDate", "Category", "Actual", "Budget"]]
    write_csv(opex, "FactOpex.csv")

    budget = c["budget"].copy()
    budget["MonthDate"] = budget["Month"].dt.strftime("%Y-%m-%d")
    budget = budget[["MonthDate", "BudgetRevenue"]]
    write_csv(budget, "FactBudget.csv")

    cash = m["cash"].reset_index()
    cash.columns = ["MonthDate", "Collections", "DirectCostPaid", "OpExPaid",
                    "NetCashFlow", "CashBalance"]
    cash["MonthDate"] = cash["MonthDate"].astype(str) + "-01"
    cash.insert(0, "CashFlowID", range(1, len(cash) + 1))
    write_csv(cash, "FactCashFlow.csv")

    fc = fm["scenarios"].copy()
    fc["MonthDate"] = fc["Month"].astype(str) + "-01"
    fc = fc[["Scenario", "MonthDate", "Revenue", "DirectCost", "GrossProfit", "OpEx",
             "BadDebt", "EBITDA", "Collections", "NetCashFlow", "CashBalance"]]
    fc.insert(0, "ForecastID", range(1, len(fc) + 1))
    write_csv(fc, "FactForecast.csv")

    return {"c": c, "m": m, "cm": cm, "bm": bm, "fm": fm, "mk": mk}


def draw_star_schema() -> None:
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_title("Meridian Advisory Partners — Star Schema", fontsize=18, color=INK,
                 fontweight="bold", pad=14)

    def box(x, y, w, h, title, fields, color, fs=6.8):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.0",
                                    linewidth=0, facecolor=color, alpha=0.96, zorder=2))
        ax.text(x + w / 2, y + h - 1.8, title, ha="center", va="top", fontsize=9.6,
                fontweight="bold", color="white", zorder=3)
        ax.text(x + w / 2, y + h - 4.2, "\n".join(fields), ha="center", va="top",
                fontsize=fs, color="white", zorder=3, linespacing=1.35)

    box(2, 70, 23, 24, "DimClients", ["ClientID (PK)", "ClientName", "Industry",
                                     "Segment", "Region"], TEAL)
    box(2, 40, 23, 25, "DimContracts", ["ContractID (PK)", "ClientID (FK)",
                                       "ServiceLine (FK)", "BillingModel", "Status", "NetValue"], TEAL)
    box(2, 12, 23, 23, "DimServiceLine", ["ServiceLine (PK)", "TAM 2025", "Growth %"], TEAL)
    box(2, 84, 23, 11, "DimCompetitor", ["Competitor (PK)", "Share %", "Pricing index"], TEAL)

    box(36, 62, 26, 30, "FactInvoices", ["InvoiceID (PK)", "ContractID (FK)",
                                        "ClientID (FK)", "InvoiceDate (FK)", "Amount", "Status",
                                        "PaidDate", "IsPaid", "DaysToPay"], OCHRE)
    box(36, 25, 26, 31, "FactContractCosts", ["CostID (PK)", "ContractID (FK)",
                                             "MonthDate (FK)", "DirectLabor", "Subcontractor",
                                             "Expenses", "TotalDirectCost", "CostOutlier"], PURPLE)
    box(36, 2, 26, 17, "FactOpex", ["OpexID (PK)", "MonthDate (FK)", "Category",
                                   "Actual", "Budget"], SLATE)

    box(70, 86, 27, 12, "DimDate", ["Date (PK)", "Year", "Quarter", "Month", "YearMonth"], "#2f4858")
    box(70, 66, 27, 16, "FactBudget", ["MonthDate (FK)", "BudgetRevenue"], SLATE)
    box(70, 44, 27, 18, "FactCashFlow", ["CashFlowID (PK)", "MonthDate (FK)", "Collections",
                                        "NetCashFlow", "CashBalance"], SLATE)
    box(70, 20, 27, 20, "FactForecast", ["ForecastID (PK)", "Scenario (FK)",
                                        "MonthDate (FK)", "Revenue", "EBITDA",
                                        "Collections", "CashBalance"], OLIVE)
    box(70, 2, 27, 14, "DimScenario", ["ScenarioID (PK)", "Scenario", "Growth",
                                     "CollectionRate"], "#2f4858")

    def arrow(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14,
                                     linewidth=1.4, color=MUTED, zorder=1,
                                     connectionstyle="arc3,rad=0.0"))

    arrow(25, 82, 36, 78)
    arrow(25, 54, 36, 70)
    arrow(25, 62, 36, 50)
    arrow(25, 30, 36, 44)
    arrow(34, 66, 36, 60)
    arrow(70, 92, 62, 88)
    arrow(70, 74, 62, 74)
    arrow(70, 53, 62, 40)
    arrow(70, 30, 62, 34)
    arrow(70, 9, 62, 12)
    arrow(62, 88, 70, 92)
    arrow(62, 55, 70, 53)
    arrow(62, 30, 70, 30)

    fig.tight_layout()
    out = HERE / "star_schema.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white", dpi=150)
    plt.close(fig)
    print(f"wrote {out}")


def draw_mockup(t: dict) -> None:
    k = t["kpis"]
    pnl = t["m"]["pnl"]
    rb = t["bm"]["revenue_budget"]
    cash = t["m"]["cash"]
    sp = t["cm"]["service_pnl"]
    cl = t["cm"]["client_pnl"].head(10)

    fig = plt.figure(figsize=(16, 10.5), facecolor=PAPER)
    gs = fig.add_gridspec(4, 4, height_ratios=[0.75, 1.9, 1.9, 1.9], hspace=0.5, wspace=0.32,
                          left=0.04, right=0.97, top=0.88, bottom=0.05)
    fig.suptitle("Meridian Advisory Partners — FP&A Dashboard",
                 x=0.04, y=0.965, ha="left", fontsize=22, fontweight="bold", color=INK)
    fig.text(0.04, 0.922, "Power BI report · target layout · 2024-2025 actuals · 2026 forecast · NGN",
             ha="left", fontsize=10.5, color=MUTED)

    cards = [
        ("Revenue 2025", f"NGN {k['Revenue2025']/1e9:,.2f}bn", "vs budget −5.0%"),
        ("Gross margin", f"{k['GrossMarginTTM']*100:,.1f}%", "TTM"),
        ("EBITDA", f"NGN {k['EBITDATTM']/1e6:,.0f}m", f"{k['EBITDAMarginTTM']*100:,.1f}% margin"),
        ("Cash, Dec 2025", f"NGN {k['CashBalanceDec2025']/1e6:,.0f}m", f"DSO {k['DSO']:.0f} days"),
    ]
    for i, (label, value, foot) in enumerate(cards):
        ax = fig.add_subplot(gs[0, i])
        ax.set_facecolor("white")
        for s in ax.spines.values():
            s.set_color(GRID)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.text(0.06, 0.76, label, fontsize=10, color=MUTED, transform=ax.transAxes)
        ax.text(0.06, 0.40, value, fontsize=18, fontweight="bold", color=INK,
                transform=ax.transAxes, family="DejaVu Serif")
        ax.text(0.06, 0.12, foot, fontsize=9, color=MUTED, transform=ax.transAxes)

    ax1 = fig.add_subplot(gs[1, :2])
    ax1.set_facecolor("white")
    x = [str(p) for p in pnl.index]
    ax1.bar(x, rb["Actual"] / 1e6, color=TEAL, label="Actual")
    ax1.plot(x, rb["Budget"] / 1e6, color=OCHRE, linewidth=2.2, label="Budget")
    ax1.set_title("Monthly billings vs budget (NGN m)", loc="left", fontweight="bold")
    ax1.set_xticks(range(0, 24, 3))
    ax1.set_xticklabels([x[i] for i in range(0, 24, 3)], fontsize=8)
    ax1.grid(axis="y", color=GRID)
    ax1.set_axisbelow(True)
    ax1.legend(frameon=False, fontsize=8)
    for s in ["top", "right"]:
        ax1.spines[s].set_visible(False)

    ax2 = fig.add_subplot(gs[1, 2:])
    ax2.set_facecolor("white")
    ax2.plot(x, pnl["GrossMargin"] * 100, color=TEAL, linewidth=2.4, label="Gross margin")
    ax2.plot(x, pnl["EBITDAMargin"] * 100, color=OCHRE, linewidth=2.4, label="EBITDA margin")
    ax2.axhline(0, color=MUTED, linewidth=0.8)
    ax2.set_title("Margin trend (%)", loc="left", fontweight="bold")
    ax2.set_xticks(range(0, 24, 3))
    ax2.set_xticklabels([x[i] for i in range(0, 24, 3)], fontsize=8)
    ax2.grid(axis="y", color=GRID)
    ax2.set_axisbelow(True)
    ax2.legend(frameon=False, fontsize=8)
    for s in ["top", "right"]:
        ax2.spines[s].set_visible(False)

    ax3 = fig.add_subplot(gs[2, :2])
    ax3.set_facecolor("white")
    ax3.bar(x, cash["NetCashFlow"] / 1e6, color=[TEAL if v >= 0 else RED for v in cash["NetCashFlow"]])
    ax3.plot(x, cash["CashBalance"] / 1e6, color=INK, linewidth=2.0)
    ax3.set_title("Net cash flow (bars) and cash balance (line, NGN m)", loc="left", fontweight="bold")
    ax3.set_xticks(range(0, 24, 3))
    ax3.set_xticklabels([x[i] for i in range(0, 24, 3)], fontsize=8)
    ax3.grid(axis="y", color=GRID)
    ax3.set_axisbelow(True)
    for s in ["top", "right"]:
        ax3.spines[s].set_visible(False)

    ax4 = fig.add_subplot(gs[2, 2:])
    ax4.set_facecolor("white")
    colors = [TEAL, OCHRE, "#2f4858", PURPLE, OLIVE, "#c98b5e"]
    ax4.pie(sp["Revenue"], labels=sp["ServiceLine"], colors=colors, autopct="%1.0f%%",
            startangle=90, wedgeprops=dict(width=0.42, edgecolor="white"),
            textprops=dict(color=INK, fontsize=8))
    ax4.set_title("Revenue mix by service line", loc="left", fontweight="bold")

    ax5 = fig.add_subplot(gs[3, :])
    ax5.set_facecolor("white")
    cc = cl.sort_values("Revenue")
    ax5.barh(cc["ClientName"], cc["Revenue"] / 1e6, color=TEAL)
    ax5.set_title("Top-10 clients by revenue (NGN m)", loc="left", fontweight="bold")
    ax5.tick_params(axis="y", labelsize=8)
    ax5.grid(axis="x", color=GRID)
    ax5.set_axisbelow(True)
    for s in ["top", "right"]:
        ax5.spines[s].set_visible(False)

    fig.text(0.04, 0.012, "Mockup of the intended Power BI page — .pbix authored in Power BI Desktop using the CSVs in powerbi/data/",
             fontsize=8.5, color=MUTED)
    out = HERE / "dashboard_mockup.png"
    fig.savefig(out, facecolor=fig.get_facecolor(), dpi=140)
    plt.close(fig)
    print(f"wrote {out}")


def main() -> None:
    t = build_star_schema()
    c, m, cm, bm, fm, mk = t["c"], t["m"], t["cm"], t["bm"], t["fm"], t["mk"]
    pnl, cash = m["pnl"], m["cash"]
    ttm = pnl.tail(12)

    kpis = {
        "Revenue2024": float(pnl.loc[pnl.index.year == 2024, "Revenue"].sum()),
        "Revenue2025": float(pnl.loc[pnl.index.year == 2025, "Revenue"].sum()),
        "GrossProfitTTM": float(ttm["GrossProfit"].sum()),
        "GrossMarginTTM": float(ttm["GrossProfit"].sum() / ttm["Revenue"].sum()),
        "EBITDATTM": float(ttm["EBITDA"].sum()),
        "EBITDAMarginTTM": float(ttm["EBITDA"].sum() / ttm["Revenue"].sum()),
        "OpExTTM": float(ttm["OpEx"].sum()),
        "BadDebtTTM": float(ttm["BadDebt"].sum()),
        "CashBalanceDec2025": float(cash["CashBalance"].iloc[-1]),
        "DSO": float(c["invoices"].loc[c["invoices"]["IsPaid"]].assign(
            days=lambda d: (d["PaidDate"] - d["InvoiceDate"]).dt.days.clip(lower=0))["days"].mean()),
        "ARTOTAL": float(c["invoices"][(c["invoices"]["InvoiceDate"] <= "2025-12-31")
                                       & ((c["invoices"]["PaidDate"].isna())
                                          | (c["invoices"]["PaidDate"] > "2025-12-31"))
                                       & (c["invoices"]["Status"] != "WrittenOff")]["Amount"].sum()),
        "Contracts": int(c["contracts"]["IsValid"].sum()),
        "Clients": int(cm["client_pnl"]["ClientID"].nunique()),
        "LowMarginContracts": int(cm["contract_pnl"]["LowMargin"].sum()),
        "Top20PctClientRevenueShare": float(cm["client_pnl"]["RevenueShare"].head(12).sum()),
        "RevenueBudgetVariance": float(bm["revenue_budget"]["Variance"].sum()),
        "BreakEvenAnnual": float(fp.breakeven_roi(m, fm)["be_annual"]),
        "MarginOfSafety": float(fp.breakeven_roi(m, fm)["safety"]),
        "Forecast2026RevenueBase": float(fm["base"]["Revenue"].sum()),
        "Forecast2026EBITDABase": float(fm["base"]["EBITDA"].sum()),
        "Forecast2026CashBase": float(fm["base"]["CashBalance"].iloc[-1]),
        "OverallMarketShare": float(mk["overall_share"]),
        "TAM": float(mk["total_tam"]),
        "HHI": float(mk["hhi"]),
    }

    draw_star_schema()
    draw_mockup({"kpis": kpis, "m": m, "bm": bm, "cm": cm})

    summary = {
        "kpis": kpis,
        "monthly": [{"Month": str(p), "Revenue": float(r["Revenue"]),
                     "GrossMargin": float(r["GrossMargin"]), "EBITDA": float(r["EBITDA"])}
                    for p, r in pnl.iterrows()],
        "service_lines": cm["service_pnl"].to_dict(orient="records"),
        "segments": cm["segment_pnl"].to_dict(orient="records"),
        "regions": cm["region_pnl"].to_dict(orient="records"),
        "top_clients": cm["client_pnl"].head(10)[
            ["ClientName", "Revenue", "GrossProfit", "Margin", "AROutstanding"]
        ].to_dict(orient="records"),
        "market": mk["market"].to_dict(orient="records"),
        "competitors": mk["competitors"].to_dict(orient="records"),
        "scenarios": fm["scenarios"].groupby("Scenario").agg(
            Revenue=("Revenue", "sum"), EBITDA=("EBITDA", "sum"),
            Cash=("CashBalance", "last")).reset_index().to_dict(orient="records"),
        "tables": sorted(p.name for p in DATA.glob("*.csv")),
        "row_counts": {p.stem: int(sum(1 for _ in p.open(encoding="utf-8")) - 1)
                       for p in DATA.glob("*.csv")},
    }
    (HERE / "summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    print(json.dumps({"tables": summary["tables"], "rows": summary["row_counts"]}, indent=2))
    print(json.dumps(kpis, indent=2, default=str))


if __name__ == "__main__":
    main()
