#!/usr/bin/env python3
"""
RetailPro Stores Ltd. — Project 1
retailpro_pipeline.py

End-to-end reproducible pipeline:
  load -> clean (locked rules) -> model -> 48 analyses -> charts -> JSON summary.

Revenue basis: Completed orders only.
Currency: NGN.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent                       # phase-1-sql-retail
ROOT = PROJECT.parent                       # portfolio
PACKAGED_SRC = ROOT / "data" / "raw"
LEGACY_SRC = ROOT.parent / "RetailPro_Project1_Dataset"
SRC = Path(os.environ.get("RETAILPRO_DATA_DIR", str(PACKAGED_SRC if PACKAGED_SRC.exists() else LEGACY_SRC)))
OUT = PROJECT / "outputs"
CLEAN = OUT / "cleaned"
RESULTS_DIR = OUT / "results"
CHARTS = OUT / "charts"
for d in (CLEAN, RESULTS_DIR, CHARTS):
    d.mkdir(parents=True, exist_ok=True)

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 40)

# --------------------------------------------------------------------------- #
# Branding / chart defaults
# --------------------------------------------------------------------------- #
INK = "#1d232b"
TEAL = "#0d7a6f"
OCHRE = "#b26a1f"
MUTED = "#5b6672"
GRID = "#e3ded3"

plt.rcParams.update({
    "figure.figsize": (10, 5.6),
    "figure.dpi": 130,
    "axes.edgecolor": GRID,
    "axes.labelcolor": INK,
    "axes.titlecolor": INK,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.7,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "font.size": 10,
})


def ngn_millions(x, _pos=None):
    if abs(x) >= 1e9:
        return f"NGN {x/1e9:.1f}bn"
    if abs(x) >= 1e6:
        return f"NGN {x/1e6:.0f}m"
    if abs(x) >= 1e3:
        return f"NGN {x/1e3:.0f}k"
    return f"{x:.0f}"


# --------------------------------------------------------------------------- #
# Load & clean
# --------------------------------------------------------------------------- #


REQUIRED_RAW_FILES = [
    "Customers_Raw.csv",
    "Categories.csv",
    "Products.csv",
    "Branches.csv",
    "Orders_Raw.csv",
    "OrderDetails_Raw.csv",
]


def resolve_source_dir() -> Path:
    if not SRC.exists():
        raise FileNotFoundError(
            f"RetailPro raw data directory not found: {SRC}. "
            "Set RETAILPRO_DATA_DIR or place the 6 required CSVs in phase-1-sql-retail/data/raw/."
        )
    missing = [name for name in REQUIRED_RAW_FILES if not (SRC / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing required RetailPro raw files in {SRC}: {', '.join(missing)}")
    checksum_file = SRC / "SHA256SUMS.txt"
    if checksum_file.exists():
        expected = {}
        for line in checksum_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split(None, 1)
            if len(parts) != 2:
                continue
            digest, name = parts
            expected[name.strip()] = digest.strip().lower()
        for name, digest in expected.items():
            path = SRC / name
            if not path.exists():
                raise FileNotFoundError(f"Checksum listed file missing: {path}")
            actual = hashlib.sha256(path.read_bytes()).hexdigest().lower()
            if actual != digest:
                raise ValueError(f"Checksum mismatch for {name}: expected {digest}, got {actual}")
    return SRC
def load_raw() -> dict[str, pd.DataFrame]:
    src = resolve_source_dir()
    return {
        "customers": pd.read_csv(src / "Customers_Raw.csv"),
        "categories": pd.read_csv(src / "Categories.csv"),
        "products": pd.read_csv(src / "Products.csv"),
        "branches": pd.read_csv(src / "Branches.csv"),
        "orders": pd.read_csv(src / "Orders_Raw.csv"),
        "orderdetails": pd.read_csv(src / "OrderDetails_Raw.csv"),
    }


def clean(raw: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    cust = raw["customers"].copy()
    g = cust["Gender"].fillna("").astype(str).str.strip().str.upper()
    cust["Gender"] = np.select(
        [g.isin(["F", "FEMALE"]), g.isin(["M", "MALE"])],
        ["Female", "Male"],
        default="Unknown",
    )
    cust["City"] = cust["City"].fillna("").astype(str).str.strip().replace("", np.nan)
    cust["RegistrationDate"] = pd.to_datetime(cust["RegistrationDate"], errors="coerce")
    cust = cust.rename(columns={"City": "CustomerCity", "RegistrationDate": "CustomerRegDate"})

    prod = raw["products"].copy().rename(columns={"UnitPrice": "ListPrice"})

    ords = raw["orders"].copy()
    ords["OrderDate"] = pd.to_datetime(ords["OrderDate"], errors="coerce")
    ords["OrderStatus"] = ords["OrderStatus"].astype(str).str.strip()

    def norm_pay(x: str) -> str:
        key = str(x).strip().lower()
        table = {
            "bank transfer": "Bank Transfer", "cash": "Cash", "card": "Card",
            "mobile money": "Mobile Money", "transfer": "Transfer",
        }
        return table.get(key, str(x).strip().title() if str(x).strip() else "Unknown")

    ords["PaymentMethod"] = ords["PaymentMethod"].map(norm_pay)

    od = raw["orderdetails"].copy().rename(columns={"UnitPrice": "SoldUnitPrice"})
    od["DiscountPct"] = pd.to_numeric(od["DiscountPct"], errors="coerce")  # blank -> NaN (keep NULL)
    od = od.sort_values("OrderDetailID").drop_duplicates(
        subset=["OrderID", "ProductID"], keep="first"
    )

    branch = raw["branches"].copy().rename(columns={"City": "BranchCity"})

    return {"customers": cust, "categories": raw["categories"].copy(),
            "products": prod, "branches": branch, "orders": ords, "orderdetails": od}


def build_fact(c: dict[str, pd.DataFrame]) -> pd.DataFrame:
    f = (
        c["orderdetails"]
        .merge(c["orders"], on="OrderID", how="left")
        .merge(c["products"], on="ProductID", how="left")
        .merge(c["categories"], on="CategoryID", how="left")
        .merge(c["customers"], on="CustomerID", how="left")
        .merge(c["branches"], on="BranchID", how="left")
    )
    disc = f["DiscountPct"].fillna(0.0)
    f["GrossRevenue"] = f["Quantity"] * f["SoldUnitPrice"]
    f["DiscountAmount"] = f["Quantity"] * f["SoldUnitPrice"] * disc / 100.0
    f["NetRevenue"] = f["GrossRevenue"] - f["DiscountAmount"]
    f["CostOfGoods"] = f["Quantity"] * f["CostPrice"]
    f["GrossProfit"] = f["NetRevenue"] - f["CostOfGoods"]
    f["CustomerName"] = f["FirstName"].fillna("") + " " + f["LastName"].fillna("")
    f["CustomerCity"] = f["CustomerCity"].fillna("Unknown City")
    return f


# --------------------------------------------------------------------------- #
# Analysis registry
# --------------------------------------------------------------------------- #
RESULTS: dict[int, dict] = {}


def record(step: int, key: str, title: str, df: pd.DataFrame) -> pd.DataFrame:
    RESULTS[step] = {"key": key, "title": title, "df": df}
    out = RESULTS_DIR / f"q{step:02d}_{key}.csv"
    df.to_csv(out, index=False, encoding="utf-8")
    return df


def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    snap = df["OrderDate"].max()
    base = (
        df.groupby("CustomerID")
        .agg(
            RecencyDays=("OrderDate", lambda s: (snap - s.max()).days),
            Frequency=("OrderID", "nunique"),
            Monetary=("NetRevenue", "sum"),
        )
        .reset_index()
    )
    base["R"] = pd.qcut(base["RecencyDays"].rank(method="first"), 5, labels=False) + 1
    base["R"] = 6 - base["R"]
    base["F"] = pd.qcut(base["Frequency"].rank(method="first"), 5, labels=False) + 1
    base["M"] = pd.qcut(base["Monetary"].rank(method="first"), 5, labels=False) + 1

    def seg(r):
        R, F, M = r["R"], r["F"], r["M"]
        if R >= 4 and F >= 4 and M >= 4:
            return "Champions"
        if R >= 3 and F >= 3:
            return "Loyal"
        if R >= 4 and F <= 2:
            return "New / Promising"
        if R <= 2 and F >= 3:
            return "At Risk"
        if R <= 2 and F <= 2:
            return "Hibernating"
        return "Needs Attention"

    base["Segment"] = base.apply(seg, axis=1)
    return base


def pareto(df: pd.DataFrame, value_col: str) -> pd.DataFrame:
    d = df.sort_values(value_col, ascending=False).reset_index(drop=True)
    total = d[value_col].sum()
    d["SharePct"] = d[value_col] / total * 100
    d["CumulativePct"] = d[value_col].cumsum() / total * 100
    return d


def analyse(fact: pd.DataFrame, c: dict[str, pd.DataFrame]) -> None:
    comp = fact[fact["OrderStatus"] == "Completed"].copy()
    orders = c["orders"]
    branches = c["branches"]

    # 1 — headline KPIs
    record(1, "headline_kpis", "Headline KPIs (Completed)", pd.DataFrame([{
        "TotalOrders": int(comp["OrderID"].nunique()),
        "LineItems": int(len(comp)),
        "ActiveCustomers": int(comp["CustomerID"].nunique()),
        "NetRevenue": round(float(comp["NetRevenue"].sum()), 2),
        "GrossRevenue": round(float(comp["GrossRevenue"].sum()), 2),
        "GrossProfit": round(float(comp["GrossProfit"].sum()), 2),
        "AverageOrderValue": round(float(comp["NetRevenue"].sum() / comp["OrderID"].nunique()), 2),
    }]))

    comp["MonthStart"] = comp["OrderDate"].dt.to_period("M").dt.to_timestamp()
    monthly = (comp.groupby("MonthStart")
               .agg(Orders=("OrderID", "nunique"), NetRevenue=("NetRevenue", "sum"))
               .reset_index())
    monthly["MonthLabel"] = monthly["MonthStart"].dt.strftime("%b %Y")
    monthly["NetRevenue"] = monthly["NetRevenue"].round(2)
    record(2, "monthly_revenue", "Monthly revenue trend", monthly)

    mom = monthly.copy()
    mom["MoMChange"] = mom["NetRevenue"].diff().round(2)
    mom["MoMPct"] = (mom["NetRevenue"].pct_change() * 100).round(2)
    record(3, "mom_growth", "Month-over-month growth", mom[["MonthStart", "MonthLabel", "NetRevenue", "MoMChange", "MoMPct"]])

    status = (fact.groupby("OrderStatus")
              .agg(Orders=("OrderID", "nunique"), Lines=("OrderID", "size"),
                   GrossRevenue=("GrossRevenue", "sum"), NetRevenue=("NetRevenue", "sum"))
              .reset_index().sort_values("Orders", ascending=False))
    status[["GrossRevenue", "NetRevenue"]] = status[["GrossRevenue", "NetRevenue"]].round(2)
    record(4, "status_mix", "Order-status mix", status)

    # 5–7 product & category
    top_prod = (comp.groupby("ProductName")
                .agg(UnitsSold=("Quantity", "sum"), NetRevenue=("NetRevenue", "sum"),
                     GrossProfit=("GrossProfit", "sum"))
                .reset_index().sort_values("NetRevenue", ascending=False).head(10))
    top_prod[["NetRevenue", "GrossProfit"]] = top_prod[["NetRevenue", "GrossProfit"]].round(2)
    record(5, "top_products", "Top 10 products by net revenue", top_prod)

    cats = (comp.groupby("CategoryName")
            .agg(UnitsSold=("Quantity", "sum"), NetRevenue=("NetRevenue", "sum"),
                 GrossProfit=("GrossProfit", "sum"))
            .reset_index().sort_values("NetRevenue", ascending=False))
    cats["RevenueSharePct"] = (cats["NetRevenue"] / cats["NetRevenue"].sum() * 100).round(2)
    cats[["NetRevenue", "GrossProfit"]] = cats[["NetRevenue", "GrossProfit"]].round(2)
    record(6, "category_performance", "Category performance", cats)

    pm = (comp.groupby("ProductName")
          .agg(UnitsSold=("Quantity", "sum"), NetRevenue=("NetRevenue", "sum"),
               GrossProfit=("GrossProfit", "sum")).reset_index())
    pm = pm[pm["UnitsSold"] >= 20]
    pm["MarginPct"] = (pm["GrossProfit"] / pm["NetRevenue"] * 100).round(2)
    pm = pm.sort_values("MarginPct", ascending=False)
    pm[["NetRevenue", "GrossProfit"]] = pm[["NetRevenue", "GrossProfit"]].round(2)
    record(7, "product_margin", "Product profitability (margin %, min 20 units)", pm)

    # 8–9 branch & region
    br = (comp.groupby("BranchName")
          .agg(Orders=("OrderID", "nunique"), NetRevenue=("NetRevenue", "sum"),
               GrossProfit=("GrossProfit", "sum")).reset_index())
    br["AvgOrderValue"] = (br["NetRevenue"] / br["Orders"]).round(2)
    br = br.sort_values("NetRevenue", ascending=False)
    br[["NetRevenue", "GrossProfit"]] = br[["NetRevenue", "GrossProfit"]].round(2)
    record(8, "branch_leaderboard", "Branch leaderboard", br)

    reg = (comp.groupby("Region")
           .agg(Branches=("BranchName", "nunique"), NetRevenue=("NetRevenue", "sum"))
           .reset_index().sort_values("NetRevenue", ascending=False))
    reg["RegionSharePct"] = (reg["NetRevenue"] / reg["NetRevenue"].sum() * 100).round(2)
    reg["NetRevenue"] = reg["NetRevenue"].round(2)
    record(9, "region_contribution", "Regional contribution", reg)

    # 10–14 customers
    tc = (comp.groupby(["CustomerID", "CustomerName"])
          .agg(Orders=("OrderID", "nunique"), NetRevenue=("NetRevenue", "sum"))
          .reset_index().sort_values("NetRevenue", ascending=False).head(10))
    tc["NetRevenue"] = tc["NetRevenue"].round(2)
    record(10, "top_customers", "Top 10 customers by net revenue", tc)

    freq = comp.groupby("CustomerID")["OrderID"].nunique()
    bands = pd.cut(freq, bins=[0, 1, 3, 6, 10, np.inf],
                   labels=["1 order", "2–3 orders", "4–6 orders", "7–10 orders", "11+ orders"])
    fd = bands.value_counts().rename_axis("FrequencyBand").reset_index(name="Customers")
    record(11, "frequency_distribution", "Customer order-frequency distribution", fd)

    rfm = compute_rfm(comp)
    seg = (rfm.groupby("Segment")
           .agg(Customers=("CustomerID", "count"), AvgMonetary=("Monetary", "mean"),
                TotalRevenue=("Monetary", "sum")).reset_index()
           .sort_values("TotalRevenue", ascending=False))
    seg[["AvgMonetary", "TotalRevenue"]] = seg[["AvgMonetary", "TotalRevenue"]].round(2)
    record(12, "rfm_segments", "RFM segmentation", seg)

    ct = freq.reset_index(name="Orders")
    ct["CustomerType"] = np.where(ct["Orders"] == 1, "One-time", "Repeat")
    cts = (ct.merge(rfm[["CustomerID", "Monetary"]], on="CustomerID")
           .groupby("CustomerType")
           .agg(Customers=("CustomerID", "count"), AvgMonetary=("Monetary", "mean")).reset_index())
    cts["AvgMonetary"] = cts["AvgMonetary"].round(2)
    record(13, "one_time_vs_repeat", "One-time vs repeat customers", cts)

    cust_rev = rfm["Monetary"].sort_values(ascending=False).reset_index(drop=True)
    n_top = max(1, int(round(len(cust_rev) * 0.10)))
    s14 = pd.DataFrame([{
        "Top10pctCustomers": n_top,
        "Top10pctRevenue": round(float(cust_rev.head(n_top).sum()), 2),
        "TotalRevenue": round(float(cust_rev.sum()), 2),
        "Top10pctShare": round(float(cust_rev.head(n_top).sum() / cust_rev.sum() * 100), 2),
    }])
    record(14, "customer_concentration", "Customer revenue concentration (top 10%)", s14)

    # 15–16 payment & status
    op = (comp.groupby("OrderID")
          .agg(PaymentMethod=("PaymentMethod", "first"), NetRevenue=("NetRevenue", "sum"))
          .reset_index())
    pay = (op.groupby("PaymentMethod")
           .agg(Orders=("OrderID", "count"), NetRevenue=("NetRevenue", "sum")).reset_index())
    pay["AvgOrderValue"] = (pay["NetRevenue"] / pay["Orders"]).round(2)
    pay = pay.sort_values("NetRevenue", ascending=False)
    pay["NetRevenue"] = pay["NetRevenue"].round(2)
    record(15, "payment_mix", "Payment-method mix", pay)

    xt = pd.crosstab(orders["OrderStatus"], orders["PaymentMethod"])
    xt["Total"] = xt.sum(axis=1)
    record(16, "status_payment_crosstab", "Status × payment (order counts)", xt.reset_index())

    # 17–20 returns / cancellations
    st = orders["OrderStatus"].value_counts().rename_axis("OrderStatus").reset_index(name="Orders")
    st["SharePct"] = (st["Orders"] / st["Orders"].sum() * 100).round(2)
    record(17, "status_exposure", "Order-status exposure", st)

    nc = (fact[fact["OrderStatus"] != "Completed"]
          .groupby("OrderStatus")
          .agg(Orders=("OrderID", "nunique"), ValueExposure=("NetRevenue", "sum"))
          .reset_index())
    nc["ValueExposure"] = nc["ValueExposure"].round(2)
    record(18, "non_completed_exposure", "Non-completed value exposure", nc)

    ret = (fact.groupby("CategoryName")
           .apply(lambda d: pd.Series({
               "ReturnedLines": int((d["OrderStatus"] == "Returned").sum()),
               "AllLines": int(len(d)),
           }), include_groups=False).reset_index())
    ret["ReturnRatePct"] = (ret["ReturnedLines"] / ret["AllLines"] * 100).round(2)
    ret = ret.sort_values("ReturnRatePct", ascending=False)
    record(19, "return_rate_category", "Return rate by category", ret)

    ob = orders.merge(branches, on="BranchID", how="left")
    can = (ob.groupby("BranchName")
           .apply(lambda d: pd.Series({
               "AllOrders": int(d["OrderID"].nunique()),
               "CancelledOrders": int(d.loc[d["OrderStatus"] == "Cancelled", "OrderID"].nunique()),
           }), include_groups=False).reset_index())
    can["CancelRatePct"] = (can["CancelledOrders"] / can["AllOrders"] * 100).round(2)
    can = can.sort_values("CancelRatePct", ascending=False)
    record(20, "cancellation_rate_branch", "Cancellation rate by branch", can)

    # 21–22 demographics
    gen = (comp.groupby("Gender")
           .agg(Customers=("CustomerID", "nunique"), Orders=("OrderID", "nunique"),
                NetRevenue=("NetRevenue", "sum")).reset_index().sort_values("NetRevenue", ascending=False))
    gen["AvgOrderValue"] = (gen["NetRevenue"] / gen["Orders"]).round(2)
    gen["NetRevenue"] = gen["NetRevenue"].round(2)
    record(21, "revenue_gender", "Revenue by gender", gen)

    city = (comp.groupby("CustomerCity")
            .agg(Customers=("CustomerID", "nunique"), NetRevenue=("NetRevenue", "sum"))
            .reset_index().sort_values("NetRevenue", ascending=False).head(15))
    city["NetRevenue"] = city["NetRevenue"].round(2)
    record(22, "revenue_city", "Revenue by customer city (top 15)", city)

    # 23–29 AOV & discounting
    ov = comp.groupby("OrderID")["NetRevenue"].sum().reset_index(name="OrderValue")
    ov["AOVBand"] = pd.cut(ov["OrderValue"], bins=[-1, 1e5, 2.5e5, 5e5, 1e6, np.inf],
                           labels=["< NGN100k", "NGN100k-250k", "NGN250k-500k", "NGN500k-1m", "NGN1m+"])
    aov = (ov.groupby("AOVBand", observed=False)
           .agg(Orders=("OrderValue", "size"), AvgOrderValue=("OrderValue", "mean"))
           .reset_index())
    aov["AvgOrderValue"] = aov["AvgOrderValue"].round(2)
    record(23, "aov_distribution", "AOV distribution", aov)

    aovc = (comp.groupby("CategoryName")
            .agg(AvgLineValue=("NetRevenue", "mean"), AvgUnitsPerLine=("Quantity", "mean"))
            .reset_index().sort_values("AvgLineValue", ascending=False))
    aovc[["AvgLineValue", "AvgUnitsPerLine"]] = aovc[["AvgLineValue", "AvgUnitsPerLine"]].round(2)
    record(24, "aov_by_category", "Average line value by category", aovc)

    dis = (comp.assign(DiscountGroup=np.where(comp["DiscountPct"].fillna(0) > 0, "Discounted", "No discount"))
           .groupby("DiscountGroup")
           .agg(Lines=("OrderID", "size"), AvgLineValue=("NetRevenue", "mean"),
                DiscountGiven=("DiscountAmount", "sum")).reset_index())
    dis[["AvgLineValue", "DiscountGiven"]] = dis[["AvgLineValue", "DiscountGiven"]].round(2)
    record(25, "discount_uptake", "Discount uptake", dis)

    dp = comp["DiscountPct"].fillna(0)
    db = pd.cut(dp, bins=[-1, 0, 5, 10, 20, 100],
                labels=["0%", "1–5%", "6–10%", "11–20%", "20%+"])
    dbd = (comp.assign(DiscountBand=db)
           .groupby("DiscountBand", observed=False)
           .agg(Lines=("OrderID", "size"), DiscountGiven=("DiscountAmount", "sum"),
                AvgLineValue=("NetRevenue", "mean")).reset_index())
    dbd[["DiscountGiven", "AvgLineValue"]] = dbd[["DiscountGiven", "AvgLineValue"]].round(2)
    record(26, "discount_depth", "Discount depth bands", dbd)

    burden = pd.DataFrame([{
        "GrossRevenue": round(float(comp["GrossRevenue"].sum()), 2),
        "TotalDiscounts": round(float(comp["DiscountAmount"].sum()), 2),
        "DiscountRatePct": round(float(comp["DiscountAmount"].sum() / comp["GrossRevenue"].sum() * 100), 2),
    }])
    record(27, "discount_burden", "Total discount burden", burden)

    dp2 = (comp.groupby("ProductName")
           .agg(DiscountGiven=("DiscountAmount", "sum"), UnitsSold=("Quantity", "sum"))
           .reset_index().sort_values("DiscountGiven", ascending=False).head(10))
    dp2["DiscountGiven"] = dp2["DiscountGiven"].round(2)
    record(28, "top_discount_products", "Top 10 products by discount given", dp2)

    dm = (comp.groupby("CategoryName")
          .agg(DiscountGiven=("DiscountAmount", "sum"), NetRevenue=("NetRevenue", "sum"),
               GrossProfit=("GrossProfit", "sum")).reset_index())
    dm["MarginPct"] = (dm["GrossProfit"] / dm["NetRevenue"] * 100).round(2)
    dm = dm.sort_values("DiscountGiven", ascending=False)
    dm[["DiscountGiven", "NetRevenue", "GrossProfit"]] = dm[["DiscountGiven", "NetRevenue", "GrossProfit"]].round(2)
    record(29, "discount_vs_margin", "Discount vs margin by category", dm)

    # 30–32 profitability
    prof = (comp.groupby("CategoryName")
            .agg(NetRevenue=("NetRevenue", "sum"), CostOfGoods=("CostOfGoods", "sum"),
                 GrossProfit=("GrossProfit", "sum")).reset_index())
    prof["MarginPct"] = (prof["GrossProfit"] / prof["NetRevenue"] * 100).round(2)
    prof = prof.sort_values("GrossProfit", ascending=False)
    prof[["NetRevenue", "CostOfGoods", "GrossProfit"]] = prof[["NetRevenue", "CostOfGoods", "GrossProfit"]].round(2)
    record(30, "profit_by_category", "Gross profit by category", prof)

    pp = (comp.groupby("ProductName")
          .agg(GrossProfit=("GrossProfit", "sum"), NetRevenue=("NetRevenue", "sum"))
          .reset_index().sort_values("GrossProfit", ascending=False).head(10))
    pp[["GrossProfit", "NetRevenue"]] = pp[["GrossProfit", "NetRevenue"]].round(2)
    record(31, "top_profit_products", "Top 10 products by gross profit", pp)

    pb = (comp.groupby("BranchName")
          .agg(GrossProfit=("GrossProfit", "sum"), NetRevenue=("NetRevenue", "sum"))
          .reset_index().sort_values("GrossProfit", ascending=False))
    pb["MarginPct"] = (pb["GrossProfit"] / pb["NetRevenue"] * 100).round(2)
    pb[["GrossProfit", "NetRevenue"]] = pb[["GrossProfit", "NetRevenue"]].round(2)
    record(32, "profit_by_branch", "Gross profit by branch", pb)

    # 33–35 time
    q = (comp.assign(Quarter=comp["OrderDate"].dt.quarter)
         .groupby("Quarter")
         .agg(Orders=("OrderID", "nunique"), NetRevenue=("NetRevenue", "sum")).reset_index())
    q["QuarterLabel"] = "Q" + q["Quarter"].astype(str)
    q["NetRevenue"] = q["NetRevenue"].round(2)
    record(33, "quarterly_revenue", "Quarterly revenue", q)

    wd_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    wd = (comp.assign(WeekdayName=comp["OrderDate"].dt.day_name())
          .groupby("WeekdayName")
          .agg(Orders=("OrderID", "nunique"), NetRevenue=("NetRevenue", "sum"))
          .reindex(wd_order).reset_index())
    wd["NetRevenue"] = wd["NetRevenue"].round(2)
    record(34, "weekday_revenue", "Weekday revenue pattern", wd)

    wk = (comp.assign(DayType=np.where(comp["OrderDate"].dt.day_of_week >= 5, "Weekend", "Weekday"))
          .groupby("DayType")
          .agg(Orders=("OrderID", "nunique"), NetRevenue=("NetRevenue", "sum"),
               AvgLineValue=("NetRevenue", "mean")).reset_index())
    wk[["NetRevenue", "AvgLineValue"]] = wk[["NetRevenue", "AvgLineValue"]].round(2)
    record(35, "weekend_vs_weekday", "Weekend vs weekday", wk)

    # 36–39 payment behaviour
    ow = orders.assign(WeekdayName=orders["OrderDate"].dt.day_name())
    wxp = pd.crosstab(ow["WeekdayName"], ow["PaymentMethod"]).reindex(wd_order)
    wxp["TotalLines"] = wxp.sum(axis=1)
    record(36, "weekday_payment", "Orders by weekday × payment", wxp.reset_index())

    aovp = (op.groupby("PaymentMethod")
            .agg(Orders=("OrderID", "count"), AvgOrderValue=("NetRevenue", "mean"))
            .reset_index().sort_values("AvgOrderValue", ascending=False))
    aovp["AvgOrderValue"] = aovp["AvgOrderValue"].round(2)
    record(37, "aov_by_payment", "Average order value by payment method", aovp)

    pshare = (op.groupby("PaymentMethod").agg(NetRevenue=("NetRevenue", "sum")).reset_index())
    pshare["RevenueSharePct"] = (pshare["NetRevenue"] / pshare["NetRevenue"].sum() * 100).round(2)
    pshare["NetRevenue"] = pshare["NetRevenue"].round(2)
    pshare = pshare.sort_values("NetRevenue", ascending=False)
    record(38, "payment_share", "Payment share of revenue", pshare)

    opb = op.merge(orders[["OrderID", "BranchID"]], on="OrderID", how="left").merge(
        branches[["BranchID", "BranchName"]], on="BranchID", how="left")
    pref = (opb.groupby(["BranchName", "PaymentMethod"]).size().reset_index(name="Orders")
            .sort_values(["BranchName", "Orders"], ascending=[True, False])
            .drop_duplicates("BranchName"))
    record(39, "preferred_payment_branch", "Preferred payment by branch", pref)

    # 40–42 frequency & CLV
    fc = comp.groupby("CustomerID")["OrderID"].nunique()
    cval = comp.groupby("CustomerID")["NetRevenue"].sum()
    s40 = pd.DataFrame([{
        "Customers": int(len(fc)),
        "AvgOrdersPerCustomer": round(float(fc.mean()), 2),
        "AvgCustomerValue": round(float(cval.mean()), 2),
    }])
    record(40, "frequency_summary", "Purchase frequency summary", s40)

    clv = (comp.groupby(["CustomerID", "CustomerName"])
           .agg(Orders=("OrderID", "nunique"), LifetimeValue=("NetRevenue", "sum"))
           .reset_index().sort_values("LifetimeValue", ascending=False).head(10))
    clv["AvgOrderValue"] = (clv["LifetimeValue"] / clv["Orders"]).round(2)
    clv["LifetimeValue"] = clv["LifetimeValue"].round(2)
    record(41, "clv_top10", "Top 10 customers by lifetime value", clv)

    clvs = (rfm.groupby("Segment")
            .agg(Customers=("CustomerID", "count"), AvgCLV=("Monetary", "mean"),
                 TotalValue=("Monetary", "sum")).reset_index().sort_values("TotalValue", ascending=False))
    clvs[["AvgCLV", "TotalValue"]] = clvs[["AvgCLV", "TotalValue"]].round(2)
    record(42, "clv_by_segment", "CLV by RFM segment", clvs)

    # 43–48 contribution & reconciliation
    bp = pareto(comp.groupby("BranchName").agg(NetRevenue=("NetRevenue", "sum")).reset_index(), "NetRevenue")
    bp["NetRevenue"] = bp["NetRevenue"].round(2)
    record(43, "branch_pareto", "Branch contribution (Pareto)", bp)

    ppa = pareto(comp.groupby("ProductName").agg(NetRevenue=("NetRevenue", "sum")).reset_index(), "NetRevenue")
    ppa["NetRevenue"] = ppa["NetRevenue"].round(2)
    record(44, "product_pareto", "Product contribution (Pareto)", ppa)

    cpa = pareto(comp.groupby("CategoryName").agg(NetRevenue=("NetRevenue", "sum")).reset_index(), "NetRevenue")
    cpa["NetRevenue"] = cpa["NetRevenue"].round(2)
    record(45, "category_pareto", "Category contribution (Pareto)", cpa)

    cpa_c = pareto(comp.groupby("CustomerID").agg(NetRevenue=("NetRevenue", "sum")).reset_index(), "NetRevenue")
    record(46, "customer_pareto", "Customer contribution (Pareto)", cpa_c)

    z = rfm["Monetary"].sort_values(ascending=False).reset_index(drop=True)
    nd = max(1, int(round(len(z) * 0.10)))
    s47 = pd.DataFrame([{
        "TopDecileCustomers": nd,
        "TopDecileRevenue": round(float(z.head(nd).sum()), 2),
        "TotalRevenue": round(float(z.sum()), 2),
        "TopDecileShare": round(float(z.head(nd).sum() / z.sum() * 100), 2),
    }])
    record(47, "top_decile", "Top-decile customer contribution", s47)

    gross = float(comp["GrossRevenue"].sum())
    disc = float(comp["DiscountAmount"].sum())
    net = float(comp["NetRevenue"].sum())
    s48 = pd.DataFrame([{
        "GrossRevenue": round(gross, 2),
        "DiscountAmount": round(disc, 2),
        "NetRevenue": round(net, 2),
        "GrossMinusDiscount": round(gross - disc, 2),
        "Variance": round(net - (gross - disc), 2),
        "CompletedOrders": int(comp["OrderID"].nunique()),
        "CompletedLines": int(len(comp)),
    }])
    record(48, "reconciliation", "Final reconciliation", s48)


# --------------------------------------------------------------------------- #
# Charts
# --------------------------------------------------------------------------- #
CHART_SPECS = {
    2: dict(kind="line", x="MonthStart", y="NetRevenue", fname="02_monthly_revenue"),
    4: dict(kind="bar", x="OrderStatus", y="Orders", fname="04_status_mix"),
    5: dict(kind="barh", x="NetRevenue", y="ProductName", fname="05_top_products"),
    6: dict(kind="barh", x="NetRevenue", y="CategoryName", fname="06_category_revenue"),
    8: dict(kind="barh", x="NetRevenue", y="BranchName", fname="08_branch_revenue"),
    9: dict(kind="bar", x="Region", y="NetRevenue", fname="09_region_revenue"),
    12: dict(kind="bar", x="Segment", y="TotalRevenue", fname="12_rfm_segments"),
    15: dict(kind="bar", x="PaymentMethod", y="NetRevenue", fname="15_payment_mix"),
    17: dict(kind="bar", x="OrderStatus", y="Orders", fname="17_status_exposure"),
    21: dict(kind="bar", x="Gender", y="NetRevenue", fname="21_revenue_gender"),
    26: dict(kind="bar", x="DiscountBand", y="DiscountGiven", fname="26_discount_depth"),
    30: dict(kind="barh", x="GrossProfit", y="CategoryName", fname="30_profit_category"),
    33: dict(kind="bar", x="QuarterLabel", y="NetRevenue", fname="33_quarterly_revenue"),
    34: dict(kind="bar", x="WeekdayName", y="NetRevenue", fname="34_weekday_revenue"),
    43: dict(kind="bar", x="BranchName", y="NetRevenue", fname="43_branch_pareto"),
    45: dict(kind="barh", x="NetRevenue", y="CategoryName", fname="45_category_pareto"),
}


def make_charts() -> None:
    for step, spec in CHART_SPECS.items():
        df = RESULTS[step]["df"].copy()
        title = RESULTS[step]["title"]
        x, y, kind = spec["x"], spec["y"], spec["kind"]
        if kind == "barh":
            df = df.sort_values(x, ascending=True)
        fig, ax = plt.subplots()
        if kind == "line":
            df = df.sort_values(x)
            ax.plot(df[x], df[y], color=TEAL, linewidth=2.4, marker="o", markersize=5)
            ax.fill_between(df[x], df[y], color=TEAL, alpha=0.08)
            ax.yaxis.set_major_formatter(FuncFormatter(ngn_millions))
        elif kind == "barh":
            ax.barh(df[y], df[x], color=TEAL)
            ax.xaxis.set_major_formatter(FuncFormatter(ngn_millions))
            ax.grid(axis="y", visible=False)
        else:
            ax.bar(df[x].astype(str), df[y], color=TEAL)
            ax.yaxis.set_major_formatter(FuncFormatter(ngn_millions))
            ax.grid(axis="x", visible=False)
            if df[x].nunique() > 6 or df[x].astype(str).str.len().max() > 10:
                plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
        ax.set_title(title)
        ax.set_xlabel("")
        ax.set_ylabel("")
        fig.tight_layout()
        path = CHARTS / f"{spec['fname']}.png"
        fig.savefig(path, bbox_inches="tight", facecolor="white")
        plt.close(fig)


# --------------------------------------------------------------------------- #
# Cleaned exports & summary
# --------------------------------------------------------------------------- #
def export_cleaned(c: dict[str, pd.DataFrame], fact: pd.DataFrame) -> None:
    c["customers"].to_csv(CLEAN / "Customers.csv", index=False, encoding="utf-8")
    c["categories"].to_csv(CLEAN / "Categories.csv", index=False, encoding="utf-8")
    c["products"].to_csv(CLEAN / "Products.csv", index=False, encoding="utf-8")
    c["branches"].to_csv(CLEAN / "Branches.csv", index=False, encoding="utf-8")
    c["orders"].to_csv(CLEAN / "Orders.csv", index=False, encoding="utf-8")
    c["orderdetails"].to_csv(CLEAN / "OrderDetails.csv", index=False, encoding="utf-8")
    fact.to_csv(CLEAN / "fact_sales.csv", index=False, encoding="utf-8")


def write_summary(c: dict[str, pd.DataFrame], fact: pd.DataFrame, raw_counts: dict[str, int]) -> None:
    comp = fact[fact["OrderStatus"] == "Completed"]
    summary = {
        "raw_source_rows": raw_counts,
        "loaded_rows": {k: int(len(v)) for k, v in c.items()},
        "staged_total": sum(raw_counts.values()),
        "loaded_total": sum(int(len(v)) for v in c.values()),
        "after_dedup_orderdetails": int(len(c["orderdetails"])),
        "status_counts": {k: int(v) for k, v in c["orders"]["OrderStatus"].value_counts().items()},
        "gender_counts": {k: int(v) for k, v in c["customers"]["Gender"].value_counts().items()},
        "blank_cities": int(c["customers"]["CustomerCity"].isna().sum()),
        "payment_methods": {k: int(v) for k, v in c["orders"]["PaymentMethod"].value_counts().items()},
        "duplicate_residual": int(fact.duplicated(subset=["OrderID", "ProductID"]).sum()),
        "completed": {
            "orders": int(comp["OrderID"].nunique()),
            "lines": int(len(comp)),
            "gross_revenue": round(float(comp["GrossRevenue"].sum()), 2),
            "discounts": round(float(comp["DiscountAmount"].sum()), 2),
            "net_revenue": round(float(comp["NetRevenue"].sum()), 2),
            "gross_profit": round(float(comp["GrossProfit"].sum()), 2),
            "aov": round(float(comp["NetRevenue"].sum() / comp["OrderID"].nunique()), 2),
        },
        "monthly_extremes": {},
        "results_index": {str(k): v["key"] for k, v in RESULTS.items()},
    }
    m = RESULTS[2]["df"]
    if len(m):
        top = m.loc[m["NetRevenue"].idxmax()]
        low = m.loc[m["NetRevenue"].idxmin()]
        summary["monthly_extremes"] = {
            "highest": {"month": top["MonthLabel"], "revenue": round(float(top["NetRevenue"]), 2)},
            "lowest": {"month": low["MonthLabel"], "revenue": round(float(low["NetRevenue"]), 2)},
        }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> None:
    print("Loading raw data ...")
    raw = load_raw()
    raw_counts = {k: int(len(v)) for k, v in raw.items()}
    print("Cleaning ...")
    c = clean(raw)
    print("Building fact table ...")
    fact = build_fact(c)
    export_cleaned(c, fact)
    print("Running 48 analyses ...")
    analyse(fact, c)
    print("Rendering charts ...")
    make_charts()
    print("Writing summary ...")
    write_summary(c, fact, raw_counts)
    print("Done. Results:", len(RESULTS))


if __name__ == "__main__":
    main()
