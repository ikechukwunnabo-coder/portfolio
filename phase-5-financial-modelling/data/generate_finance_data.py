#!/usr/bin/env python3
"""
Phase 5 — Meridian Advisory Partners (B2B professional services)
generate_finance_data.py

Synthetic FP&A dataset with planted data-quality issues:
  Clients, Contracts, Invoices, ContractCosts, Opex, BudgetRevenue, Market, Competitors
Period: Jan 2024 – Dec 2025 (invoices), with some contracts running into 2026.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE
DATA.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(2026)

INDUSTRIES = ["Financial Services", "Energy", "Healthcare", "Retail", "Technology", "Public Sector"]
SEGMENTS = ["Enterprise", "Mid-Market", "SMB"]
REGIONS = ["Lagos", "Abuja", "Port Harcourt", "International", "Remote"]
SERVICES = ["Strategy", "Data & Analytics", "Risk & Compliance", "Operations",
            "Digital Transformation", "Managed Services"]
BILLING = ["Fixed Fee", "Time & Materials", "Retainer", "Milestone"]
MANAGERS = ["A. Okafor", "B. Adeyemi", "C. Nwosu", "D. Bello", "E. Ibrahim", "F. Eze"]
OPEX_CATS = ["Salaries (Non-billable)", "Rent & Facilities", "Sales & Marketing",
             "Software & Tools", "Travel & Entertainment", "Admin & Legal"]

CLIENT_PREFIX = ["Aurora", "BlueWave", "Crestline", "Delta", "EastGate", "Falcon", "Granite",
                 "Harbor", "IronBridge", "Juniper", "Keystone", "Lighthouse", "Meridian",
                 "NorthStar", "Orion", "Pinnacle", "Quantum", "Redstone", "Silverline",
                 "Titan", "Unity", "Vertex", "Westfield", "Zenith"]
CLIENT_SUFFIX = ["Bank", "Energy", "Health", "Retail Group", "Technologies", "Holdings",
                 "Logistics", "Capital", "Industries", "Systems", "Partners", "Corporation"]


def rand_date(start: str, end: str, n: int) -> pd.Series:
    a = pd.Timestamp(start).value // 10**9
    b = pd.Timestamp(end).value // 10**9
    secs = rng.integers(a, b, n)
    return pd.to_datetime(secs, unit="s").normalize()


# ---------------- Clients ----------------
n_clients = 64
names = set()
while len(names) < n_clients:
    names.add(f"{rng.choice(CLIENT_PREFIX)} {rng.choice(CLIENT_SUFFIX)}")
names = sorted(names)
clients = pd.DataFrame({
    "ClientID": [f"C{i:03d}" for i in range(1, n_clients + 1)],
    "ClientName": names,
    "Industry": rng.choice(INDUSTRIES, n_clients),
    "Segment": rng.choice(SEGMENTS, n_clients, p=[0.30, 0.40, 0.30]),
    "Region": rng.choice(REGIONS, n_clients, p=[0.40, 0.22, 0.14, 0.14, 0.10]),
    "AcquisitionYear": rng.integers(2016, 2025, n_clients),
    "CreditTermsDays": rng.choice([30, 45, 60], n_clients, p=[0.55, 0.30, 0.15]),
    "AccountManager": rng.choice(MANAGERS, n_clients),
})
# Plant: inconsistent industry casing
for i in rng.choice(clients.index, size=6, replace=False):
    clients.at[i, "Industry"] = clients.at[i, "Industry"].upper()

# ---------------- Contracts ----------------
n_contracts = 140
seg_for_contract = rng.choice(SEGMENTS, n_contracts, p=[0.30, 0.40, 0.30])
value = np.where(seg_for_contract == "Enterprise", rng.uniform(35e6, 95e6, n_contracts),
                 np.where(seg_for_contract == "Mid-Market", rng.uniform(14e6, 45e6, n_contracts),
                          rng.uniform(5e6, 18e6, n_contracts)))
value = np.round(value, -4)
start = rand_date("2024-01-05", "2025-10-20", n_contracts)
duration = rng.integers(3, 19, n_contracts)
end = start + pd.to_timedelta((duration * 30) - 1, unit="D")

contracts = pd.DataFrame({
    "ContractID": [f"K{i:04d}" for i in range(1, n_contracts + 1)],
    "ClientID": rng.choice(clients["ClientID"], n_contracts),
    "ServiceLine": rng.choice(SERVICES, n_contracts),
    "BillingModel": rng.choice(BILLING, n_contracts, p=[0.30, 0.35, 0.25, 0.10]),
    "StartDate": start,
    "EndDate": end,
    "ContractValue": value,
    "DiscountPct": np.round(rng.uniform(0, 0.12, n_contracts), 3),
    "Status": rng.choice(["Active", "Completed", "On Hold", "Cancelled"], n_contracts, p=[0.30, 0.52, 0.10, 0.08]),
    "DeliveryLead": rng.choice(MANAGERS, n_contracts),
    "ClientSatisfaction": np.round(rng.normal(4.1, 0.5, n_contracts).clip(2.5, 5.0), 1),
})
contracts["NetValue"] = (contracts["ContractValue"] * (1 - contracts["DiscountPct"])).round(0)
# Plant: zero-value contracts
for i in rng.choice(contracts.index, size=2, replace=False):
    contracts.at[i, "ContractValue"] = 0
    contracts.at[i, "NetValue"] = 0

# ---------------- Invoices ----------------
invoice_rows = []
iid = 1
for _, c in contracts.iterrows():
    if c["NetValue"] <= 0:
        continue
    model = c["BillingModel"]
    months_all = pd.date_range(c["StartDate"].replace(day=1), c["EndDate"].replace(day=1), freq="MS")
    if len(months_all) == 0:
        months_all = pd.DatetimeIndex([c["StartDate"].replace(day=1)])
    if model in ("Retainer", "Time & Materials"):
        if len(months_all) <= 12:
            inv_months = months_all
        else:
            idx = np.linspace(0, len(months_all) - 1, 12).round().astype(int)
            inv_months = months_all[np.unique(idx)]
    elif model == "Fixed Fee":
        k = int(rng.integers(2, 5))
        idx = np.linspace(0, len(months_all) - 1, min(k, len(months_all))).round().astype(int)
        inv_months = months_all[np.unique(idx)]
    else:
        k = int(rng.integers(3, 6))
        idx = np.linspace(0, len(months_all) - 1, min(k, len(months_all))).round().astype(int)
        inv_months = months_all[np.unique(idx)]
    n_inv = max(1, len(inv_months))
    weights = rng.dirichlet(np.ones(n_inv) * 4)
    amounts = np.round(weights * c["NetValue"], 0)
    amounts[-1] = c["NetValue"] - amounts[:-1].sum()
    terms = int(clients.set_index("ClientID").loc[c["ClientID"], "CreditTermsDays"])
    for amt, d in zip(amounts, inv_months):
        inv_date = d + pd.Timedelta(days=int(rng.integers(1, 28)) - 1)
        r = rng.random()
        if r < 0.92:
            paid = inv_date + pd.to_timedelta(terms + int(rng.integers(0, 26)), unit="D")
            status, paid_date = "Paid", paid
        elif r < 0.975:
            status, paid_date = "Outstanding", pd.NaT
        else:
            status, paid_date = "WrittenOff", pd.NaT
        invoice_rows.append({
            "InvoiceID": f"I{iid:05d}", "ContractID": c["ContractID"], "ClientID": c["ClientID"],
            "InvoiceDate": inv_date, "Amount": max(0, int(amt)), "Status": status, "PaidDate": paid_date,
            "PaymentTermsDays": terms,
        })
        iid += 1

invoices = pd.DataFrame(invoice_rows)
invoices["Amount"] = invoices["Amount"].astype(float)
print("DEBUG contracts:", len(contracts), "netvalue_sum:", contracts["NetValue"].sum(), "invoice_rows:", len(invoice_rows))
if len(invoices) < 10:
    raise SystemExit(f"not enough invoices generated: {len(invoices)}")
# Plant: duplicate invoices
dupes = invoices.sample(10, random_state=7).copy()
dupes["InvoiceID"] = [f"I{iid + k:05d}" for k in range(len(dupes))]
invoices = pd.concat([invoices, dupes], ignore_index=True)
# Plant: a few negative credit-note errors
neg_idx = rng.choice(invoices.index, size=5, replace=False)
invoices.loc[neg_idx, "Amount"] = -np.abs(invoices.loc[neg_idx, "Amount"]) * 0.1

# Mixed date formats (5% DD/MM/YYYY) for realism
def mixed_fmt(s: pd.Series) -> pd.Series:
    out = []
    for v in s:
        if pd.isna(v):
            out.append("")
        elif rng.random() < 0.05:
            out.append(pd.Timestamp(v).strftime("%d/%m/%Y"))
        else:
            out.append(pd.Timestamp(v).strftime("%Y-%m-%d"))
    return pd.Series(out, index=s.index)

invoices["InvoiceDate"] = mixed_fmt(invoices["InvoiceDate"])
invoices["PaidDate"] = mixed_fmt(invoices["PaidDate"])

# ---------------- Contract costs ----------------
cost_rows = []
for _, c in contracts.iterrows():
    if c["NetValue"] <= 0:
        continue
    dc_ratio = rng.uniform(0.55, 0.68)
    if rng.random() < 0.09:
        dc_ratio = rng.uniform(0.85, 1.05)
    months_all = pd.date_range(c["StartDate"].replace(day=1), c["EndDate"].replace(day=1), freq="MS")
    n_months = max(1, len(months_all))
    months = months_all
    if len(months) == 0:
        continue
    for m in months:
        base = c["NetValue"] * dc_ratio / n_months
        base *= rng.uniform(0.88, 1.12)
        labor = round(base * 0.70, 0)
        sub = round(base * 0.20, 0)
        exp = round(base * 0.10, 0)
        cost_rows.append({"ContractID": c["ContractID"], "Month": m.strftime("%Y-%m"),
                          "DirectLabor": labor, "Subcontractor": sub, "Expenses": exp,
                          "TotalDirectCost": labor + sub + exp})
costs = pd.DataFrame(cost_rows)
# Plant: outlier costs
out_idx = rng.choice(costs.index, size=3, replace=False)
costs.loc[out_idx, ["DirectLabor", "Subcontractor", "Expenses", "TotalDirectCost"]] *= 9

# ---------------- OPEX & budget ----------------
months = pd.date_range("2024-01-01", "2025-12-01", freq="MS")
base_costs = {"Salaries (Non-billable)": 18_000_000, "Rent & Facilities": 5_000_000,
              "Sales & Marketing": 4_000_000, "Software & Tools": 3_000_000,
              "Travel & Entertainment": 2_500_000, "Admin & Legal": 2_500_000}
opex_rows = []
for m in months:
    season = 1.0 + 0.08 * np.sin((m.month - 1) / 12 * 2 * np.pi)
    for cat, base in base_costs.items():
        actual = round(base * season * rng.uniform(0.93, 1.08), -3)
        budget = round(base * season * rng.uniform(0.97, 1.04), -3)
        opex_rows.append({"Month": m.strftime("%Y-%m"), "Category": cat,
                          "Actual": actual, "Budget": budget})
opex = pd.DataFrame(opex_rows)

# ---------------- Revenue budget ----------------
actual_month = (invoices
                .assign(D=pd.to_datetime(invoices["InvoiceDate"], format="mixed", dayfirst=True, errors="coerce"))
                .dropna(subset=["D"])
                .assign(M=lambda d: d["D"].dt.strftime("%Y-%m"))
                .groupby("M")["Amount"].sum()
                .reindex([m.strftime("%Y-%m") for m in months], fill_value=0))
budget_rev = []
for i, (m, act) in enumerate(actual_month.items()):
    base = 165_000_000
    season = 1.0 + 0.06 * np.sin((pd.Timestamp(m + "-01").month - 1) / 12 * 2 * np.pi)
    target = base * (1.006 ** i) * season * rng.uniform(0.97, 1.05)
    budget_rev.append({"Month": m, "BudgetRevenue": round(target, -4)})
budget_rev = pd.DataFrame(budget_rev)

# ---------------- Market & competitors ----------------
rev_2025 = (invoices
            .assign(D=pd.to_datetime(invoices["InvoiceDate"], format="mixed", dayfirst=True, errors="coerce"))
            .query("D.dt.year == 2025 and Amount > 0")
            .merge(contracts[["ContractID", "ServiceLine"]], on="ContractID", how="left")
            .groupby("ServiceLine")["Amount"].sum())
growth = {"Strategy": 0.09, "Data & Analytics": 0.18, "Risk & Compliance": 0.11,
          "Operations": 0.08, "Digital Transformation": 0.16, "Managed Services": 0.13}
tam = {"Strategy": 9.5e9, "Data & Analytics": 7.8e9, "Risk & Compliance": 6.2e9,
       "Operations": 5.4e9, "Digital Transformation": 8.9e9, "Managed Services": 7.1e9}
market = pd.DataFrame([{
    "ServiceLine": s, "MarketSize2025": tam[s], "GrowthPct": growth[s],
    "OurRevenue2025": float(rev_2025.get(s, 0)),
    "SharePct": round(float(rev_2025.get(s, 0)) / tam[s] * 100, 2),
} for s in SERVICES])

competitors = pd.DataFrame([
    ("Apex Consulting", 8.1, 112, "Premium strategy", "Brand and CXO access", "High cost base"),
    ("BlueRidge Advisory", 6.4, 98, "Mid-market value", "Strong delivery", "Thin digital bench"),
    ("Crest Partners", 5.7, 105, "Risk & compliance", "Regulatory depth", "Slow innovation"),
    ("Delta Metrics", 4.9, 91, "Data & analytics", "Productised analytics", "Limited scale"),
    ("EastGate Consulting", 4.2, 88, "Operations", "Cost leadership", "Low brand recall"),
    ("Falcon Advisory", 3.8, 102, "Digital transformation", "Engineering talent", "Weak sales Coverage"),
    ("Global Matrix", 7.6, 118, "Full service", "Global playbook", "Less local flexibility"),
], columns=["Competitor", "MarketSharePct", "PricingIndex", "Positioning", "Strength", "Weakness"])

# ---------------- Write ----------------
clients.to_csv(DATA / "Clients.csv", index=False)
contracts.drop(columns=["NetValue"]).to_csv(DATA / "Contracts.csv", index=False)
invoices.to_csv(DATA / "Invoices.csv", index=False)
costs.to_csv(DATA / "ContractCosts.csv", index=False)
opex.to_csv(DATA / "Opex.csv", index=False)
budget_rev.to_csv(DATA / "BudgetRevenue.csv", index=False)
market.to_csv(DATA / "Market.csv", index=False)
competitors.to_csv(DATA / "Competitors.csv", index=False)

print(f"Clients {len(clients)} | Contracts {len(contracts)} | Invoices {len(invoices)}")
print(f"Costs {len(costs)} | Opex {len(opex)} | Budget months {len(budget_rev)}")
print(f"Contract value total: {contracts['ContractValue'].sum():,.0f}")
print(f"Invoice total: {invoices['Amount'].sum():,.0f}")

dictionary = """# Meridian Advisory Partners — Data Dictionary

Synthetic FP&A dataset for the Phase 5 financial-modelling project.
Period: Jan 2024 – Dec 2025 (some contracts extend into 2026). Currency: NGN.

## Tables

| File | Grain | Rows | Key fields |
|---|---|---:|---|
| Clients.csv | one row per client | 64 | ClientID, ClientName, Industry, Segment, Region, CreditTermsDays, AccountManager |
| Contracts.csv | one row per contract | 140 | ContractID, ClientID, ServiceLine, BillingModel, StartDate, EndDate, ContractValue, DiscountPct, Status |
| Invoices.csv | one row per invoice | 995 raw / 980 clean | InvoiceID, ContractID, ClientID, InvoiceDate, Amount, Status, PaidDate, PaymentTermsDays |
| ContractCosts.csv | contract × month | 1,533 | ContractID, Month, DirectLabor, Subcontractor, Expenses, TotalDirectCost |
| Opex.csv | month × category | 144 | Month, Category, Actual, Budget |
| BudgetRevenue.csv | one row per month | 24 | Month, BudgetRevenue |
| Market.csv | one row per service line | 6 | ServiceLine, MarketSize2025, GrowthPct, OurRevenue2025, SharePct |
| Competitors.csv | one row per competitor | 7 | Competitor, MarketSharePct, PricingIndex, Positioning, Strength, Weakness |

## Definitions

- **Revenue (billings)** = sum of invoice amounts by invoice date (accrual).
- **Collections** = invoices with status Paid, by PaidDate.
- **Direct cost** = DirectLabor + Subcontractor + Expenses per contract-month.
- **Gross profit** = Revenue − Direct cost. **Gross margin** = Gross profit ÷ Revenue.
- **EBITDA** = Gross profit − OPEX − Bad debt (written-off invoices).
- **DSO** = average days between InvoiceDate and PaidDate for paid invoices.
- **Break-even revenue** = annual fixed costs ÷ gross margin %.
- **Budget variance** = Actual − Budget; favourable when revenue is above budget or cost below.

## Planted data-quality issues

1. 10 duplicate invoices (new InvoiceID, identical amounts/dates).
2. 5 negative invoice amounts (credit-note errors).
3. 6 client industry labels in upper case.
4. 2 contracts with zero value.
5. 3 extreme outlier cost rows (generator multiplies normal cost by 9).
6. Mixed invoice/paid date formats (`YYYY-MM-DD` and `DD/MM/YYYY`).
7. Missing `PaidDate` for outstanding and written-off invoices.

## Cleaning rules

- Parse dates with mixed formats (`format="mixed", dayfirst=True`).
- Drop duplicate invoices on (ContractID, InvoiceDate, Amount, Status).
- Exclude negative amounts (log as credit-note errors).
- Normalise industry labels to title case.
- Exclude zero-value contracts from profitability.
- Flag costs where `TotalDirectCost > 4 × ExpectedMonthly`, with `ExpectedMonthly = NetValue × 60% ÷ DurationMonths`; keep the 3 flagged rows in the audit, but exclude them from margin calculations.
- Treat blank `PaidDate` as uncollected; derive Overdue from terms and invoice date.
"""
(DATA / "DATA_DICTIONARY.md").write_text(dictionary, encoding="utf-8")
print("wrote DATA_DICTIONARY.md")
