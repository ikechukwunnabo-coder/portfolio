#!/usr/bin/env python3
"""
Phase 5 — Meridian Advisory Partners
finance_pipeline.py

Executable equivalent of the T-SQL financial model in ../sql/.
Cleans the raw finance data, builds the monthly P&L, cash flow, contract/client
profitability, budget variance, forecast, ROI/break-even and market views, then
writes result tables, charts and summary.json.

SQL-first project: ../sql/00-05 hold the portable T-SQL model. This harness
reproduces and reconciles every figure because SQL Server is not installed locally.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
DATA = PROJECT / "data"
OUT = PROJECT / "outputs"
CLEAN, RES, CHARTS = OUT / "cleaned", OUT / "results", OUT / "charts"
for d in (CLEAN, RES, CHARTS):
    d.mkdir(parents=True, exist_ok=True)

OPENING_CASH = 650_000_000
INVESTMENT = 120_000_000
INCREMENTAL_REVENUE = 180_000_000
INCREMENTAL_GM = 0.42

INK, TEAL, OCHRE, MUTED, GRID, RED = "#1d232b", "#0d7a6f", "#b26a1f", "#5b6672", "#e3ded3", "#b23b3b"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID,
                     "axes.labelcolor": INK, "axes.titlecolor": INK,
                     "axes.titlesize": 12, "axes.titleweight": "bold",
                     "font.size": 9, "figure.facecolor": "white"})

MONTHS = pd.period_range("2024-01", "2025-12", freq="M")
MONTH_LABELS = [str(m) for m in MONTHS]


def inr(x: float) -> str:
    return f"₦{x:,.0f}"


def pct(x: float) -> str:
    return f"{x*100:,.1f}%"


def save(df: pd.DataFrame, name: str) -> None:
    df.to_csv(RES / name, index=False)


def load_clean() -> dict:
    log = {}
    clients = pd.read_csv(DATA / "Clients.csv")
    clients["Industry"] = clients["Industry"].astype(str).str.strip().str.title()

    contracts = pd.read_csv(DATA / "Contracts.csv")
    contracts["StartDate"] = pd.to_datetime(contracts["StartDate"], errors="coerce")
    contracts["EndDate"] = pd.to_datetime(contracts["EndDate"], errors="coerce")
    for c in ["ContractValue", "DiscountPct", "ClientSatisfaction"]:
        contracts[c] = pd.to_numeric(contracts[c], errors="coerce")
    contracts["NetValue"] = (contracts["ContractValue"] * (1 - contracts["DiscountPct"])).round(0)
    log["zero_value_contracts"] = int((contracts["ContractValue"].fillna(0) <= 0).sum())
    contracts["IsValid"] = contracts["ContractValue"].fillna(0) > 0

    invoices = pd.read_csv(DATA / "Invoices.csv")
    log["invoices_raw"] = len(invoices)
    invoices["InvoiceDate"] = pd.to_datetime(invoices["InvoiceDate"], format="mixed", dayfirst=True, errors="coerce")
    invoices["PaidDate"] = pd.to_datetime(invoices["PaidDate"], format="mixed", dayfirst=True, errors="coerce")
    invoices["Amount"] = pd.to_numeric(invoices["Amount"], errors="coerce").fillna(0)
    before = len(invoices)
    invoices = invoices.drop_duplicates(subset=["ContractID", "InvoiceDate", "Amount", "Status"], keep="first")
    log["duplicate_invoices_removed"] = before - len(invoices)
    neg = int((invoices["Amount"] < 0).sum())
    log["negative_invoices_removed"] = neg
    invoices = invoices[invoices["Amount"] >= 0].copy()
    invoices["IsPaid"] = invoices["Status"].eq("Paid") & invoices["PaidDate"].notna()
    log["invoices_clean"] = len(invoices)

    costs = pd.read_csv(DATA / "ContractCosts.csv")
    costs["Month"] = pd.to_datetime(costs["Month"].astype(str) + "-01", errors="coerce")
    for c in ["DirectLabor", "Subcontractor", "Expenses", "TotalDirectCost"]:
        costs[c] = pd.to_numeric(costs[c], errors="coerce").fillna(0)

    span = ((contracts["EndDate"].dt.year - contracts["StartDate"].dt.year) * 12
            + (contracts["EndDate"].dt.month - contracts["StartDate"].dt.month) + 1).clip(lower=1)
    contracts["DurationMonths"] = span
    cmap = contracts.set_index("ContractID")[["NetValue", "DurationMonths"]]
    costs = costs.join(cmap, on="ContractID")
    costs["ExpectedMonthly"] = (costs["NetValue"].fillna(0) * 0.60 / costs["DurationMonths"].clip(lower=1))
    costs["Outlier"] = costs["TotalDirectCost"] > 4 * costs["ExpectedMonthly"].replace(0, np.nan)
    log["cost_outliers_flagged"] = int(costs["Outlier"].fillna(False).sum())
    log["costs_raw"] = len(costs)

    opex = pd.read_csv(DATA / "Opex.csv")
    opex["Month"] = pd.to_datetime(opex["Month"].astype(str) + "-01", errors="coerce")
    opex["Actual"] = pd.to_numeric(opex["Actual"], errors="coerce")
    opex["Budget"] = pd.to_numeric(opex["Budget"], errors="coerce")

    budget = pd.read_csv(DATA / "BudgetRevenue.csv")
    budget["Month"] = pd.to_datetime(budget["Month"].astype(str) + "-01", errors="coerce")
    budget["BudgetRevenue"] = pd.to_numeric(budget["BudgetRevenue"], errors="coerce")

    market = pd.read_csv(DATA / "Market.csv")
    competitors = pd.read_csv(DATA / "Competitors.csv")

    return {"clients": clients, "contracts": contracts, "invoices": invoices, "costs": costs,
            "opex": opex, "budget": budget, "market": market, "competitors": competitors,
            "log": log}


def monthly_model(c: dict) -> dict:
    inv, costs, opex = c["invoices"], c["costs"], c["opex"]

    pnl = pd.DataFrame(index=MONTHS)
    pnl["Revenue"] = inv.groupby(inv["InvoiceDate"].dt.to_period("M"))["Amount"].sum().reindex(MONTHS, fill_value=0)
    pnl["BadDebt"] = (inv[inv["Status"] == "WrittenOff"].groupby(inv["InvoiceDate"].dt.to_period("M"))["Amount"]
                      .sum().reindex(MONTHS, fill_value=0))
    pnl["DirectCost"] = (costs[~costs["Outlier"].fillna(False)].groupby(costs["Month"].dt.to_period("M"))["TotalDirectCost"]
                         .sum().reindex(MONTHS, fill_value=0))
    pnl["OpEx"] = opex.groupby(opex["Month"].dt.to_period("M"))["Actual"].sum().reindex(MONTHS, fill_value=0)
    pnl["GrossProfit"] = pnl["Revenue"] - pnl["DirectCost"]
    pnl["EBITDA"] = pnl["GrossProfit"] - pnl["OpEx"] - pnl["BadDebt"]
    pnl["GrossMargin"] = np.where(pnl["Revenue"] > 0, pnl["GrossProfit"] / pnl["Revenue"], 0)
    pnl["EBITDAMargin"] = np.where(pnl["Revenue"] > 0, pnl["EBITDA"] / pnl["Revenue"], 0)

    cash = pd.DataFrame(index=MONTHS)
    paid = inv[inv["IsPaid"]]
    cash["Collections"] = paid.groupby(paid["PaidDate"].dt.to_period("M"))["Amount"].sum().reindex(MONTHS, fill_value=0)
    cash["DirectCostPaid"] = pnl["DirectCost"]
    cash["OpExPaid"] = pnl["OpEx"]
    cash["NetCashFlow"] = cash["Collections"] - cash["DirectCostPaid"] - cash["OpExPaid"]
    cash["CashBalance"] = OPENING_CASH + cash["NetCashFlow"].cumsum()

    return {"pnl": pnl, "cash": cash}


def contract_models(c: dict) -> dict:
    inv, costs, contracts, clients = c["invoices"], c["costs"], c["contracts"], c["clients"]
    valid = contracts[contracts["IsValid"]].copy()

    rev = inv.groupby("ContractID")["Amount"].sum().rename("Revenue")
    cost = costs[~costs["Outlier"].fillna(False)].groupby("ContractID")["TotalDirectCost"].sum().rename("DirectCost")
    cp = valid.merge(rev, on="ContractID", how="left").merge(cost, on="ContractID", how="left")
    cp[["Revenue", "DirectCost"]] = cp[["Revenue", "DirectCost"]].fillna(0)
    cp["GrossProfit"] = cp["Revenue"] - cp["DirectCost"]
    cp["Margin"] = np.where(cp["Revenue"] > 0, cp["GrossProfit"] / cp["Revenue"], np.nan)
    cp["ContractROI"] = np.where(cp["DirectCost"] > 0, cp["GrossProfit"] / cp["DirectCost"], np.nan)
    cp = cp.merge(clients, on="ClientID", how="left", suffixes=("", "_client"))
    cp["LowMargin"] = cp["Margin"] < 0.15
    cp = cp.sort_values("GrossProfit", ascending=False).reset_index(drop=True)
    cp["Rank"] = cp.index + 1

    # Client profitability
    cl = (cp.groupby("ClientID")
          .agg(ClientName=("ClientName", "first"), Industry=("Industry", "first"),
               Segment=("Segment", "first"), Region=("Region", "first"),
               Contracts=("ContractID", "count"), Revenue=("Revenue", "sum"),
               DirectCost=("DirectCost", "sum"), GrossProfit=("GrossProfit", "sum"))
          .reset_index())
    cl["Margin"] = np.where(cl["Revenue"] > 0, cl["GrossProfit"] / cl["Revenue"], np.nan)
    cutoff = pd.Timestamp("2025-12-31")
    open_inv = inv[(inv["InvoiceDate"] <= cutoff)
                   & (inv["PaidDate"].isna() | (inv["PaidDate"] > cutoff))
                   & (inv["Status"] != "WrittenOff")]
    ar = open_inv.groupby("ClientID")["Amount"].sum().rename("AROutstanding")
    cl = cl.merge(ar, on="ClientID", how="left").fillna({"AROutstanding": 0})
    cl = cl.sort_values("Revenue", ascending=False).reset_index(drop=True)
    cl["RevenueShare"] = cl["Revenue"] / cl["Revenue"].sum()
    cl["CumulativeShare"] = cl["RevenueShare"].cumsum()
    cl["Rank"] = cl.index + 1

    # Dimensional cuts
    def cut(by):
        g = (cp.groupby(by).agg(Contracts=("ContractID", "count"), Revenue=("Revenue", "sum"),
                                DirectCost=("DirectCost", "sum"), GrossProfit=("GrossProfit", "sum"))
             .reset_index())
        g["Margin"] = np.where(g["Revenue"] > 0, g["GrossProfit"] / g["Revenue"], np.nan)
        return g.sort_values("Revenue", ascending=False)

    return {"contract_pnl": cp, "client_pnl": cl, "service_pnl": cut("ServiceLine"),
            "segment_pnl": cut("Segment"), "region_pnl": cut("Region"),
            "industry_pnl": cut("Industry"), "billing_pnl": cut("BillingModel")}


def ar_dso(c: dict, pnl: pd.DataFrame) -> dict:
    inv = c["invoices"]
    paid = inv[inv["IsPaid"]].copy()
    paid["DaysToPay"] = (paid["PaidDate"] - paid["InvoiceDate"]).dt.days
    dso = float(paid["DaysToPay"].clip(lower=0).mean())

    cutoff = pd.Timestamp("2025-12-31")
    open_inv = inv[(inv["InvoiceDate"] <= cutoff)
                   & (inv["PaidDate"].isna() | (inv["PaidDate"] > cutoff))
                   & (inv["Status"] != "WrittenOff")].copy()
    open_inv["DueDate"] = open_inv["InvoiceDate"] + pd.to_timedelta(open_inv["PaymentTermsDays"], unit="D")
    open_inv["OverdueDays"] = (cutoff - open_inv["DueDate"]).dt.days.clip(lower=0)
    open_inv["Bucket"] = pd.cut(open_inv["OverdueDays"], [-1, 0, 30, 60, 90, 10**6],
                                labels=["Current", "1-30", "31-60", "61-90", "90+"])
    aging = open_inv.groupby("Bucket", observed=False)["Amount"].agg(["count", "sum"]).reset_index()
    aging.columns = ["Bucket", "Invoices", "Amount"]
    ar_total = float(open_inv["Amount"].sum())
    ttm_rev = float(pnl["Revenue"].tail(12).sum())
    ar_days = ar_total / (ttm_rev / 365) if ttm_rev else 0
    return {"dso": dso, "ar_total": ar_total, "ar_days": ar_days,
            "overdue_total": float(open_inv.loc[open_inv["OverdueDays"] > 0, "Amount"].sum()),
            "aging": aging, "open_inv": open_inv}


def budget_models(c: dict, pnl: pd.DataFrame) -> dict:
    opex, budget = c["opex"], c["budget"]
    b = budget.set_index("Month")["BudgetRevenue"].reindex(pnl.index.to_timestamp(), fill_value=0)
    rev_budget = pd.DataFrame({"Month": pnl.index, "Actual": pnl["Revenue"].values,
                               "Budget": b.values})
    rev_budget["Variance"] = rev_budget["Actual"] - rev_budget["Budget"]
    rev_budget["VariancePct"] = np.where(rev_budget["Budget"] > 0, rev_budget["Variance"] / rev_budget["Budget"], np.nan)

    ov = opex.groupby("Category").agg(Actual=("Actual", "sum"), Budget=("Budget", "sum")).reset_index()
    ov["Variance"] = ov["Actual"] - ov["Budget"]
    ov["VariancePct"] = np.where(ov["Budget"] > 0, ov["Variance"] / ov["Budget"], np.nan)
    ov["Favourable"] = ov["Variance"] <= 0
    ov = ov.sort_values("Actual", ascending=False)

    ob = opex.groupby(opex["Month"].dt.to_period("M")).agg(Actual=("Actual", "sum"), Budget=("Budget", "sum"))
    ob["Variance"] = ob["Actual"] - ob["Budget"]
    return {"revenue_budget": rev_budget, "opex_variance": ov, "opex_monthly": ob.reset_index()}


def forecast_models(c: dict, m: dict) -> dict:
    pnl, cash = m["pnl"], m["cash"]
    last3 = float(pnl["Revenue"].tail(3).mean())
    y2025 = pnl.loc[pnl.index.year == 2025, "Revenue"]
    seasonal = (y2025 / y2025.mean()).reindex(pd.period_range("2025-01", "2025-12", freq="M"))
    seasonal = seasonal / seasonal.mean()
    dc_ratio = float(pnl["DirectCost"].tail(6).sum() / pnl["Revenue"].tail(6).sum())
    bad_rate = float(pnl["BadDebt"].tail(6).sum() / pnl["Revenue"].tail(6).sum())
    opex_last = float(pnl["OpEx"].iloc[-1])
    start_cash = float(cash["CashBalance"].iloc[-1])

    def scen(name, growth, collection):
        rows, cash_bal = [], start_cash
        for i in range(1, 13):
            month_period = pd.Period(f"2026-{i:02d}", freq="M")
            season = float(seasonal.iloc[i - 1])
            rev = last3 * ((1 + growth) ** i) * season
            dc = rev * dc_ratio
            gp = rev - dc
            op = opex_last * ((1.004) ** i)
            bad = rev * bad_rate
            ebitda = gp - op - bad
            coll = rev * collection
            net = coll - dc - op
            cash_bal += net
            rows.append({"Scenario": name, "Month": month_period, "Revenue": rev, "DirectCost": dc,
                         "GrossProfit": gp, "OpEx": op, "BadDebt": bad, "EBITDA": ebitda,
                         "Collections": coll, "NetCashFlow": net, "CashBalance": cash_bal})
        return pd.DataFrame(rows)

    base = scen("Base", 0.007, 0.92)
    best = scen("Best", 0.013, 0.95)
    worst = scen("Worst", -0.004, 0.85)
    return {"scenarios": pd.concat([base, best, worst], ignore_index=True),
            "base": base, "best": best, "worst": worst,
            "drivers": {"last3_revenue": last3, "dc_ratio": dc_ratio, "bad_rate": bad_rate,
                        "opex_last": opex_last, "start_cash": start_cash}}


def breakeven_roi(m: dict, f: dict) -> dict:
    pnl = m["pnl"]
    ttm = pnl.tail(12)
    fixed = float(ttm["OpEx"].sum() + ttm["BadDebt"].sum())
    gm = float(ttm["GrossProfit"].sum() / ttm["Revenue"].sum())
    be_annual = fixed / gm if gm else float("nan")
    be_monthly = be_annual / 12
    actual = float(ttm["Revenue"].sum())
    safety = (actual - be_annual) / actual if actual else float("nan")

    annual_gp = INCREMENTAL_REVENUE * INCREMENTAL_GM
    payback = INVESTMENT / annual_gp * 12
    roi3 = (3 * annual_gp - INVESTMENT) / INVESTMENT
    flows = [-INVESTMENT, annual_gp, annual_gp, annual_gp]
    npv = sum(cf / ((1 + 0.18) ** i) for i, cf in enumerate(flows))

    def npv_at(r):
        return sum(cf / ((1 + r) ** i) for i, cf in enumerate(flows))

    lo, hi = 0.0, 2.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv_at(mid) > 0:
            lo = mid
        else:
            hi = mid
    irr = (lo + hi) / 2

    be = pd.DataFrame({
        "Metric": ["Annual fixed costs", "Gross margin %", "Break-even revenue (annual)",
                   "Break-even revenue (monthly)", "Actual TTM revenue", "Margin of safety %",
                   "Forecast 2026 fixed costs", "Forecast break-even revenue"],
        "Value": [fixed, gm, be_annual, be_monthly, actual, safety,
                  float(f["base"]["OpEx"].sum()), float(f["base"]["OpEx"].sum()) / gm if gm else np.nan],
    })
    roi = pd.DataFrame({
        "Metric": ["Investment", "Incremental revenue", "Incremental gross margin %",
                   "Annual incremental gross profit", "Payback (months)", "3-year ROI %",
                   "NPV @ 18%", "IRR %", "Cash flow Y0", "Cash flow Y1-3"],
        "Value": [INVESTMENT, INCREMENTAL_REVENUE, INCREMENTAL_GM, annual_gp, payback, roi3,
                  npv, irr, -INVESTMENT, annual_gp],
    })
    return {"breakeven": be, "roi": roi, "gm": gm, "fixed": fixed, "be_annual": be_annual,
            "be_monthly": be_monthly, "safety": safety, "annual_gp": annual_gp,
            "payback": payback, "roi3": roi3, "npv": npv, "irr": irr}


def market_model(c: dict, cm: dict) -> dict:
    market = c["market"].copy()
    inv, contracts = c["invoices"], c["contracts"]
    rev25 = (inv[inv["InvoiceDate"].dt.year == 2025]
             .merge(contracts[["ContractID", "ServiceLine"]], on="ContractID", how="left")
             .groupby("ServiceLine")["Amount"].sum())
    market["OurRevenue2025"] = market["ServiceLine"].map(rev25).fillna(0)
    market["SharePct"] = market["OurRevenue2025"] / market["MarketSize2025"] * 100
    market = market.sort_values("OurRevenue2025", ascending=False)

    total_tam = float(market["MarketSize2025"].sum())
    our_total = float(market["OurRevenue2025"].sum())
    overall_share = our_total / total_tam * 100
    wgrowth = float((market["MarketSize2025"] * market["GrowthPct"]).sum() / total_tam)

    comp = c["competitors"].copy()
    comp.loc[len(comp)] = ["Meridian Advisory Partners", overall_share, 100,
                           "Boutique advisory", "Data & analytics, sector depth", "Scale"]
    comp = comp.sort_values("MarketSharePct", ascending=False).reset_index(drop=True)
    comp["Rank"] = comp.index + 1
    hhi = float((comp["MarketSharePct"] ** 2).sum())
    return {"market": market, "competitors": comp, "total_tam": total_tam,
            "our_total": our_total, "overall_share": overall_share,
            "weighted_growth": wgrowth, "hhi": hhi}


def charts(m: dict, cm: dict, bm: dict, fm: dict, br: dict, mk: dict) -> None:
    pnl, cash = m["pnl"], m["cash"]
    x = [str(p) for p in pnl.index]
    ticks = range(0, 24, 3)

    # 1 revenue vs budget
    fig, ax = plt.subplots(figsize=(11, 4.2))
    rb = bm["revenue_budget"]
    ax.bar(x, rb["Actual"] / 1e6, color=TEAL, label="Actual billings")
    ax.plot(x, rb["Budget"] / 1e6, color=OCHRE, linewidth=2.2, label="Budget")
    ax.set_title("Monthly billings vs budget (₦m)")
    ax.set_xticks(list(ticks)); ax.set_xticklabels([x[i] for i in ticks], rotation=0)
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.legend(frameon=False); [ax.spines[s].set_visible(False) for s in ("top", "right")]
    fig.tight_layout(); fig.savefig(CHARTS / "revenue_vs_budget.png", dpi=140); plt.close(fig)

    # 2 margin trend
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.plot(x, pnl["GrossMargin"] * 100, color=TEAL, linewidth=2.4, label="Gross margin %")
    ax.plot(x, pnl["EBITDAMargin"] * 100, color=OCHRE, linewidth=2.4, label="EBITDA margin %")
    ax.axhline(0, color=MUTED, linewidth=0.8)
    ax.set_title("Margin trend (%)")
    ax.set_xticks(list(ticks)); ax.set_xticklabels([x[i] for i in ticks])
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.legend(frameon=False); [ax.spines[s].set_visible(False) for s in ("top", "right")]
    fig.tight_layout(); fig.savefig(CHARTS / "margin_trend.png", dpi=140); plt.close(fig)

    # 3 cash flow
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.bar(x, cash["NetCashFlow"] / 1e6, color=[TEAL if v >= 0 else RED for v in cash["NetCashFlow"]])
    ax2 = ax.twinx()
    ax2.plot(x, cash["CashBalance"] / 1e6, color=INK, linewidth=2.2)
    ax.set_title("Net operating cash flow (bars) and cash balance (line, ₦m)")
    ax.set_xticks(list(ticks)); ax.set_xticklabels([x[i] for i in ticks])
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    [ax.spines[s].set_visible(False) for s in ("top", "right")]
    [ax2.spines[s].set_visible(False) for s in ("top", "left")]
    fig.tight_layout(); fig.savefig(CHARTS / "cash_flow.png", dpi=140); plt.close(fig)

    # 4 contract margin distribution
    fig, ax = plt.subplots(figsize=(10, 4))
    margins = cm["contract_pnl"]["Margin"].dropna() * 100
    ax.hist(margins, bins=24, color=TEAL, edgecolor="white")
    ax.axvline(15, color=OCHRE, linestyle="--", linewidth=1.6, label="15% floor")
    ax.set_title("Contract gross-margin distribution (%)")
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.legend(frameon=False); [ax.spines[s].set_visible(False) for s in ("top", "right")]
    fig.tight_layout(); fig.savefig(CHARTS / "contract_margin_hist.png", dpi=140); plt.close(fig)

    # 5 client Pareto
    fig, ax = plt.subplots(figsize=(11, 4.2))
    cl = cm["client_pnl"].head(20)
    ax.bar(cl["ClientName"], cl["Revenue"] / 1e6, color=TEAL)
    ax.set_title("Top-20 clients by revenue (₦m)")
    ax.tick_params(axis="x", rotation=70, labelsize=7)
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    [ax.spines[s].set_visible(False) for s in ("top", "right")]
    fig.tight_layout(); fig.savefig(CHARTS / "client_top20.png", dpi=140); plt.close(fig)

    # 6 opex variance
    fig, ax = plt.subplots(figsize=(10, 4))
    ov = bm["opex_variance"].sort_values("Variance")
    ax.barh(ov["Category"], ov["Variance"] / 1e6,
            color=[RED if v > 0 else TEAL for v in ov["Variance"]])
    ax.axvline(0, color=MUTED, linewidth=0.8)
    ax.set_title("OPEX variance vs budget (₦m; positive = overspend)")
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    [ax.spines[s].set_visible(False) for s in ("top", "right")]
    fig.tight_layout(); fig.savefig(CHARTS / "opex_variance.png", dpi=140); plt.close(fig)

    # 7 forecast scenarios
    fig, ax = plt.subplots(figsize=(11, 4.2))
    for name, color in (("Best", TEAL), ("Base", OCHRE), ("Worst", RED)):
        df = fm["scenarios"][fm["scenarios"]["Scenario"] == name]
        ax.plot([str(p) for p in df["Month"]], df["Revenue"] / 1e6, linewidth=2.4, color=color, label=name)
    ax.set_title("2026 revenue forecast by scenario (₦m)")
    ax.tick_params(axis="x", rotation=45, labelsize=7)
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.legend(frameon=False); [ax.spines[s].set_visible(False) for s in ("top", "right")]
    fig.tight_layout(); fig.savefig(CHARTS / "forecast_scenarios.png", dpi=140); plt.close(fig)

    # 8 break-even
    fig, ax = plt.subplots(figsize=(10, 4))
    revs = np.linspace(0, br["be_annual"] * 1.6, 100)
    ax.plot(revs / 1e6, revs / 1e6 * br["gm"] / 1e6, color=TEAL, linewidth=2.4, label="Gross profit")
    ax.plot(revs / 1e6, np.full_like(revs, br["fixed"]) / 1e6, color=OCHRE, linewidth=2.4, label="Fixed costs")
    ax.axvline(br["be_annual"] / 1e6, color=MUTED, linestyle="--", linewidth=1.2)
    ax.set_title("Break-even chart (₦m)")
    ax.set_xlabel("Revenue"); ax.grid(color=GRID); ax.set_axisbelow(True)
    ax.legend(frameon=False); [ax.spines[s].set_visible(False) for s in ("top", "right")]
    fig.tight_layout(); fig.savefig(CHARTS / "breakeven.png", dpi=140); plt.close(fig)

    # 9 market share by service line
    fig, ax = plt.subplots(figsize=(10, 4))
    mk["market"].sort_values("SharePct").plot.barh(x="ServiceLine", y="SharePct", ax=ax,
                                                  color=TEAL, legend=False)
    ax.set_title("Our market share by service line (%)")
    ax.set_xlabel("Share of TAM (%)")
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    [ax.spines[s].set_visible(False) for s in ("top", "right")]
    fig.tight_layout(); fig.savefig(CHARTS / "market_share.png", dpi=140); plt.close(fig)

    # 10 service mix
    fig, ax = plt.subplots(figsize=(10, 4))
    sp = cm["service_pnl"]
    ax.pie(sp["Revenue"], labels=sp["ServiceLine"], autopct="%1.0f%%", startangle=90,
           colors=[TEAL, OCHRE, "#2f4858", "#7d5ba6", "#8a9a5b", "#c98b5e"],
           wedgeprops=dict(width=0.42, edgecolor="white"), textprops=dict(fontsize=8))
    ax.set_title("Revenue mix by service line")
    fig.tight_layout(); fig.savefig(CHARTS / "service_mix.png", dpi=140); plt.close(fig)


def main() -> None:
    c = load_clean()
    m = monthly_model(c)
    cm = contract_models(c)
    ar = ar_dso(c, m["pnl"])
    bm = budget_models(c, m["pnl"])
    fm = forecast_models(c, m)
    br = breakeven_roi(m, fm)
    mk = market_model(c, cm)

    pnl, cash = m["pnl"], m["cash"]
    ttm = pnl.tail(12)

    kpis = {
        "Revenue2024": float(pnl.loc[pnl.index.year == 2024, "Revenue"].sum()),
        "Revenue2025": float(pnl.loc[pnl.index.year == 2025, "Revenue"].sum()),
        "RevenueTTM": float(ttm["Revenue"].sum()),
        "GrossProfitTTM": float(ttm["GrossProfit"].sum()),
        "GrossMarginTTM": float(ttm["GrossProfit"].sum() / ttm["Revenue"].sum()),
        "EBITDATTM": float(ttm["EBITDA"].sum()),
        "EBITDAMarginTTM": float(ttm["EBITDA"].sum() / ttm["Revenue"].sum()),
        "OpExTTM": float(ttm["OpEx"].sum()),
        "BadDebtTTM": float(ttm["BadDebt"].sum()),
        "CashBalanceDec2025": float(cash["CashBalance"].iloc[-1]),
        "DSO": ar["dso"],
        "ARTOTAL": ar["ar_total"],
        "ARDays": ar["ar_days"],
        "OverdueTotal": ar["overdue_total"],
        "Contracts": int(c["contracts"]["IsValid"].sum()),
        "Clients": int(cm["client_pnl"]["ClientID"].nunique()),
        "AvgContractMargin": float(cm["contract_pnl"]["Margin"].mean()),
        "LowMarginContracts": int(cm["contract_pnl"]["LowMargin"].sum()),
        "Top20PctClientRevenueShare": float(cm["client_pnl"]["RevenueShare"].head(int(np.ceil(len(cm["client_pnl"]) * 0.2))).sum()),
        "ClientCount80Pct": int((cm["client_pnl"]["CumulativeShare"] < 0.8).sum() + 1),
        "RevenueBudgetVariance": float(bm["revenue_budget"]["Variance"].sum()),
        "OpExBudgetVariance": float(bm["opex_variance"]["Variance"].sum()),
        "BreakEvenAnnual": br["be_annual"],
        "MarginOfSafety": br["safety"],
        "InvestmentPaybackMonths": br["payback"],
        "InvestmentROI3yr": br["roi3"],
        "InvestmentNPV": br["npv"],
        "InvestmentIRR": br["irr"],
        "Forecast2026RevenueBase": float(fm["base"]["Revenue"].sum()),
        "Forecast2026EBITDABase": float(fm["base"]["EBITDA"].sum()),
        "Forecast2026CashBase": float(fm["base"]["CashBalance"].iloc[-1]),
        "TAM": mk["total_tam"],
        "OurRevenue2025": mk["our_total"],
        "OverallMarketShare": mk["overall_share"],
        "WeightedMarketGrowth": mk["weighted_growth"],
        "HHI": mk["hhi"],
    }

    # Write result tables
    pnl_out = pnl.reset_index().rename(columns={"index": "Month"})
    pnl_out["Month"] = pnl_out["Month"].astype(str)
    save(pnl_out, "monthly_pnl.csv")
    cash_out = cash.reset_index().rename(columns={"index": "Month"})
    cash_out["Month"] = cash_out["Month"].astype(str)
    save(cash_out, "cash_flow.csv")
    save(ar["aging"], "ar_aging.csv")
    cm["contract_pnl"].drop(columns=["StartDate", "EndDate"], errors="ignore").to_csv(RES / "contract_pnl.csv", index=False)
    cm["client_pnl"].to_csv(RES / "client_pnl.csv", index=False)
    cm["service_pnl"].to_csv(RES / "service_pnl.csv", index=False)
    cm["segment_pnl"].to_csv(RES / "segment_pnl.csv", index=False)
    cm["region_pnl"].to_csv(RES / "region_pnl.csv", index=False)
    rb = bm["revenue_budget"].copy(); rb["Month"] = rb["Month"].astype(str); rb.to_csv(RES / "revenue_budget.csv", index=False)
    bm["opex_variance"].to_csv(RES / "opex_variance.csv", index=False)
    sc = fm["scenarios"].copy(); sc["Month"] = sc["Month"].astype(str); sc.to_csv(RES / "forecast_scenarios.csv", index=False)
    br["breakeven"].to_csv(RES / "breakeven.csv", index=False)
    br["roi"].to_csv(RES / "roi.csv", index=False)
    mk["market"].to_csv(RES / "market_share.csv", index=False)
    mk["competitors"].to_csv(RES / "competitor_benchmark.csv", index=False)

    # Cleaned datasets for Excel / Power BI
    c["invoices"].to_csv(CLEAN / "Invoices_Clean.csv", index=False)
    cm["contract_pnl"].to_csv(CLEAN / "Contract_PnL.csv", index=False)
    cm["client_pnl"].to_csv(CLEAN / "Client_PnL.csv", index=False)

    summary = {"kpis": kpis, "log": c["log"], "drivers": fm["drivers"]}
    (PROJECT / "outputs" / "summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")

    charts(m, cm, bm, fm, br, mk)

    print("=== MERIDIAN ADVISORY — FINANCIAL MODEL ===")
    for k, v in kpis.items():
        print(f"{k:32s} {v:,.4f}" if isinstance(v, float) else f"{k:32s} {v}")
    print("\nlog:", c["log"])
    print(f"\nwrote {len(list(RES.glob('*.csv')))} result tables, {len(list(CHARTS.glob('*.png')))} charts")


if __name__ == "__main__":
    main()
