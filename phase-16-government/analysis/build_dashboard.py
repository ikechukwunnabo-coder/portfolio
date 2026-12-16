from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT, Q = ROOT / "outputs", ROOT / "outputs" / "results"
meta = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
S = meta["summary"]
ref = (ROOT.parent / "phase-13-agriculture" / "REPORT.html").read_text(encoding="utf-8")
CSS = ref.split("<style>", 1)[1].split("</style>", 1)[0] + """
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:1.6rem 0}
.kpis .kpi{background:#fff;border:1px solid #e3ded3;border-radius:8px;padding:14px 16px}
.kpis .label{display:block;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:#5b6672}
.kpis .value{display:block;font-family:Georgia,serif;font-size:1.5rem;margin-top:4px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:1rem 0}
.card{background:#fff;border:1px solid #e3ded3;border-radius:8px;padding:16px}
.card h2{margin:0 0 10px;font-size:1rem;border:0;padding:0}
.card img{width:100%;height:auto;border-radius:4px}
.card table{font-size:.8rem;margin:0}
.note{color:#5b6672;font-size:.92rem}
@media(max-width:720px){.kpis{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}}
"""
q = lambda n: pd.read_csv(Q / f"{n}.csv")
util = q("q05_budget_utilisation")[["Dept", "RevisedBudgetUsd", "ReleasedUsd", "ExpenditureUsd", "UtilisationPct"]].sort_values("UtilisationPct", ascending=False)
rev = q("q08_revenue_by_source")[["Source", "CollectedUsd", "SharePct"]].merge(q("q11_collection_efficiency_by_source")[["Source", "CollectionEfficiencyPct"]], on="Source").sort_values("CollectedUsd", ascending=False)
cat = q("q18_expenditure_by_category")[["Category", "ExpenditureUsd", "SharePct"]]
bal = q("q25_fiscal_balance_by_region")[["Region", "RevenueUsd", "ExpenditureUsd", "FiscalBalanceUsd"]].sort_values("FiscalBalanceUsd")
svc = q("q32_service_volume_by_service")[["Service", "Requests", "Resolved", "Backlog", "AvgWaitDays", "SatisfactionScore"]].merge(q("q37_service_resolution_rate")[["Service", "ResolutionRatePct"]], on="Service").sort_values("Requests", ascending=False)
pop = q("q27_population_by_region")[["Region", "Population"]].sort_values("Population", ascending=False)
util_html = "".join(f"<tr><td>{r.Dept}</td><td>${r.ReleasedUsd/1e6:,.0f}m</td><td>${r.ExpenditureUsd/1e6:,.0f}m</td><td>{r.UtilisationPct:.1f}%</td></tr>" for r in util.itertuples())
rev_html = "".join(f"<tr><td>{r.Source}</td><td>${r.CollectedUsd/1e9:,.2f}b</td><td>{r.SharePct:.1f}%</td><td>{r.CollectionEfficiencyPct:.1f}%</td></tr>" for r in rev.itertuples())
cat_html = "".join(f"<tr><td>{r.Category}</td><td>${r.ExpenditureUsd/1e9:,.2f}b</td><td>{r.SharePct:.1f}%</td></tr>" for r in cat.itertuples())
bal_html = "".join(f"<tr><td>{r.Region}</td><td>${r.RevenueUsd/1e6:,.0f}m</td><td>${r.ExpenditureUsd/1e6:,.0f}m</td><td>−${abs(r.FiscalBalanceUsd)/1e6:,.0f}m</td></tr>" for r in bal.itertuples())
svc_html = "".join(f"<tr><td>{r.Service}</td><td>{r.Requests:,}</td><td>{r.ResolutionRatePct:.1f}%</td><td>{r.AvgWaitDays:.1f}d</td><td>{r.SatisfactionScore:.1f}</td></tr>" for r in svc.itertuples())
pop_html = "".join(f"<tr><td>{r.Region}</td><td>{r.Population/1e6:,.2f}m</td></tr>" for r in pop.itertuples())

doc = f'''<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><meta name='theme-color' content='#f6f5f0'>
<title>Phase 16 Government Dashboard</title><style>{CSS}</style></head>
<body><main class='wrap'><p style='color:#0d7a6f;font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:12px'>Phase 16 — SQL / Government &amp; Public Sector</p>
<h1>Government &amp; Public Sector Analytics Dashboard</h1>
<p class='note'>Synthetic/practice dataset. Budget ${S['total_budget_usd']/1e9:,.2f}b · revenue ${S['revenue_usd']/1e9:,.2f}b · population {S['population']/1e6:,.1f}m · <a href="REPORT.html">Open 48-step report</a></p>
<div class='kpis'>
<div class="kpi"><div class="label">Total budget</div><div class="value">${S['total_budget_usd']/1e9:,.2f}b</div></div>
<div class="kpi"><div class="label">Revenue collected</div><div class="value">${S['revenue_usd']/1e9:,.2f}b</div></div>
<div class="kpi"><div class="label">Expenditure</div><div class="value">${S['expenditure_usd']/1e9:,.2f}b</div></div>
<div class="kpi"><div class="label">Fiscal balance</div><div class="value">−${abs(S['fiscal_balance_usd'])/1e6:,.0f}m</div></div>
<div class="kpi"><div class="label">Budget utilisation</div><div class="value">{S['budget_utilisation_pct']}%</div></div>
<div class="kpi"><div class="label">Collection efficiency</div><div class="value">{S['collection_efficiency_pct']}%</div></div>
<div class="kpi"><div class="label">Services resolved</div><div class="value">{S['services_resolved']/1e6:,.2f}m</div></div>
<div class="kpi"><div class="label">DQ issues</div><div class="value">{S['dq_issues']}</div></div>
</div>
<div class='grid'><div class='card'><h2>Monthly revenue vs expenditure</h2><img src='outputs/charts/monthly_revenue_expenditure.png' alt='revenue expenditure'></div>
<div class='card'><h2>Budget utilisation by department</h2><img src='outputs/charts/budget_utilisation_by_dept.png' alt='utilisation'></div></div>
<div class='grid'><div class='card'><h2>Revenue by source</h2><img src='outputs/charts/revenue_by_source.png' alt='revenue'></div>
<div class='card'><h2>Expenditure by category</h2><img src='outputs/charts/expenditure_by_category.png' alt='expenditure'></div></div>
<div class='grid'><div class='card'><h2>Budget execution by department</h2>
<table><thead><tr><th>Department</th><th>Released</th><th>Spent</th><th>Utilisation</th></tr></thead><tbody>{util_html}</tbody></table></div>
<div class='card'><h2>Revenue by source</h2>
<table><thead><tr><th>Source</th><th>Collected</th><th>Share</th><th>Efficiency</th></tr></thead><tbody>{rev_html}</tbody></table></div></div>
<div class='grid'><div class='card'><h2>Expenditure by category</h2>
<table><thead><tr><th>Category</th><th>Spend</th><th>Share</th></tr></thead><tbody>{cat_html}</tbody></table></div>
<div class='card'><h2>Fiscal balance by region</h2>
<table><thead><tr><th>Region</th><th>Revenue</th><th>Expenditure</th><th>Balance</th></tr></thead><tbody>{bal_html}</tbody></table></div></div>
<div class='grid'><div class='card'><h2>Service volume</h2><img src='outputs/charts/service_volume.png' alt='services'></div>
<div class='card'><h2>Service performance</h2>
<table><thead><tr><th>Service</th><th>Requests</th><th>Resolved</th><th>Wait</th><th>Score</th></tr></thead><tbody>{svc_html}</tbody></table></div></div>
<div class='grid'><div class='card'><h2>Population by region</h2><img src='outputs/charts/population_by_region.png' alt='population'></div>
<div class='card'><h2>Population by region (2025)</h2>
<table><thead><tr><th>Region</th><th>Population</th></tr></thead><tbody>{pop_html}</tbody></table></div></div>
<p class='note'>Deliverables: <a href="REPORT.html">48-step report</a> · <a href="REPORT.pdf">PDF</a> · <a href="DASHBOARD.xlsx">Excel workbook</a> · <a href="README.md">README</a></p>
</main></body></html>'''
(ROOT / "DASHBOARD.html").write_text(doc, encoding="utf-8")

with pd.ExcelWriter(ROOT / "DASHBOARD.xlsx", engine="openpyxl") as w:
    pd.DataFrame([{"KPI": k, "Value": v} for k, v in S.items()]).to_excel(w, sheet_name="Summary", index=False)
    util.to_excel(w, sheet_name="BudgetUtilisation", index=False)
    rev.to_excel(w, sheet_name="RevenueBySource", index=False)
    cat.to_excel(w, sheet_name="ExpenditureByCategory", index=False)
    bal.to_excel(w, sheet_name="FiscalBalanceByRegion", index=False)
    svc.to_excel(w, sheet_name="ServicePerformance", index=False)
    pop.to_excel(w, sheet_name="PopulationByRegion", index=False)
print("dashboard built", (ROOT / "DASHBOARD.xlsx").exists())
