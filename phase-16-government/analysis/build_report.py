from pathlib import Path
import json
import html
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT, Q = ROOT / "outputs", ROOT / "outputs" / "results"
meta = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
S = meta["summary"]
ref = (ROOT.parent / "phase-13-agriculture" / "REPORT.html").read_text(encoding="utf-8")
CSS = ref.split("<style>", 1)[1].split("</style>", 1)[0]

QUESTIONS = {
1:"How is the budget allocated across departments?",2:"How does the total budget change year over year?",
3:"How much did budgets change between original and revised?",4:"What share of the revised budget is actually released?",
5:"How much of released budget is spent by department?",6:"Where is budget released but not spent?",
7:"How does budget release move by quarter?",8:"Which revenue sources raise the most money?",
9:"How does revenue vary by region?",10:"Is revenue collection improving month to month?",
11:"Which revenue sources are collected most efficiently?",12:"Where does the most revenue come from by source and region?",
13:"Is revenue growing year over year?",14:"What is the tax versus non-tax revenue mix?",
15:"How much revenue is raised per person by region?",16:"Which regions contribute the most revenue?",
17:"Which departments spend the most?",18:"What are the main expenditure categories?",
19:"How is expenditure distributed across regions?",20:"How does expenditure move month to month?",
21:"Are departments overspending or underspending against release?",22:"What share of spending is capital versus recurrent?",
23:"How much is spent per person by region?",24:"Does revenue cover expenditure each month?",
25:"Which regions run the largest fiscal deficits?",26:"How is the budget executed month by month?",
27:"How large is the population by region?",28:"What is the age structure of the population?",
29:"How is the population split by gender?",30:"What is the dependency ratio by region?",
31:"How fast is the population growing by region?",32:"Which public services carry the most demand?",
33:"How does service demand vary by region?",34:"Is the service backlog growing or shrinking?",
35:"Which services make people wait longest?",36:"How satisfied are citizens with each service?",
37:"What share of service requests get resolved?",38:"How much service coverage does each region get?",
39:"What does each resolved service cost?",40:"How expensive is revenue collection itself?",
41:"How much is spent on health and education per person?",42:"How intense is service demand per person?",
43:"How much service output does each budget dollar buy?",44:"Are there null, negative or logically invalid records?",
45:"Are there orphan foreign keys across the government tables?",46:"Do revenue, expenditure and budget reconcile?",
47:"Do KPI control totals reconcile to the summary?",48:"How did the fiscal position evolve by year?",
}
ACTIONS = {
1:"Weight scrutiny and delivery targets by department budget size.",2:"Plan multi-year spending against the budget trajectory, not one year.",
3:"Explain large revisions before they become mid-year service cuts.",4:"Push release rates toward 100%; late release is a delivery risk.",
5:"Investigate departments far below full utilisation for execution bottlenecks.",6:"Reallocate released-but-unspent funds to priority programmes.",
7:"Smooth quarterly release so services are not starved early in the year.",8:"Protect the largest revenue sources and broaden the base over time.",
9:"Target collection support to regions where revenue lags population.",10:"Even out collection through the year to reduce cash-flow stress.",
11:"Fix the weakest source's collection process first; duties lead today.",12:"Focus audit and enforcement on the biggest source-region cells.",
13:"Grow revenue faster than expenditure to close the structural gap.",14:"Maintain a healthy tax share while strengthening non-tax collection.",
15:"Compare revenue per capita with local economic activity and need.",16:"Recognise high-contributing regions and replicate their collection practices.",
17:"Review the largest spending departments for efficiency and value.",18:"Balance personnel, capital and goods spending against priorities.",
19:"Align regional spending with regional needs and population.",20:"Use monthly spending patterns to forecast cash requirements.",
21:"Act on large positive variances; they signal weak execution capacity.",22:"Keep capital spending at a healthy share of the total to build assets.",
23:"Ensure per-capita spending is not systematically skewed by region.",24:"Use surplus months to build reserves for deficit months.",
25:"Direct transfers or grants to the regions with the largest gaps.",26:"Keep execution near 100% of the monthly budget run-rate.",
27:"Use population data to size services and allocate budgets.",28:"Plan schools and clinics for the 0-14 and 65+ cohorts.",
29:"Track gender balance to ensure equitable service access.",30:"Direct social spending to regions with high dependency burdens.",
31:"Plan infrastructure ahead of the fastest-growing regions.",32:"Prioritise capacity for the highest-demand services.",
33:"Shift resources toward regions generating the most requests.",34:"Treat a rising backlog as an early warning on capacity.",
35:"Cut wait times in road maintenance, water and transport first.",
36:"Follow up on the lowest-scoring services, even when scores are close.",
37:"Push resolution rates above 90% across every service.",
38:"Close coverage gaps in the lowest-coverage regions.",
39:"Use cost per resolved case to benchmark and renegotiate service delivery.",
40:"Monitor collection cost and keep it low relative to revenue.",
41:"Protect or raise health and education spending per person.",
42:"Match staffing and budgets to demand intensity by service.",
43:"Shift budget toward services delivering the most output per dollar.",44:"Keep DQ checks in every refresh before publishing fiscal figures.",
45:"Enforce referential integrity in the government data load.",
46:"Reconcile budget, revenue and expenditure automatically before release.",
47:"Tie report figures to control totals to prevent silent drift.",
48:"Set a deficit-reduction path and track it annually.",
}
GROUPS = [(1,7,"Budget allocation & release"),(8,16,"Revenue & collection"),(17,23,"Expenditure & cost"),
          (24,26,"Fiscal balance & execution"),(27,31,"Demography"),(32,38,"Service delivery"),
          (39,43,"Service efficiency"),(44,48,"Data quality & controls")]
CHART_AT = {5:"budget_utilisation_by_dept.png",8:"revenue_by_source.png",18:"expenditure_by_category.png",
            24:"monthly_revenue_expenditure.png",27:"population_by_region.png",32:"service_volume.png"}

def sql_steps():
    out = {}
    for f in ["01_kpi_and_trends.sql", "02_advanced_analytics.sql"]:
        t = (ROOT / "sql" / f).read_text(encoding="utf-8")
        parts = re.split(r"-- STEP (\d+) — ", t)
        for i in range(1, len(parts), 2):
            out[int(parts[i])] = parts[i + 1].strip()
    return out
SQL = sql_steps()

SKIP = {"RegionID","DepartmentID","ServiceID","SourceID","Region","Dept","Source","Service","Month","MonthStart",
        "Year","Quarter","AgeBand","Gender","RevenueType","Category","ExpenditureType"}
def fnum(v):
    try:
        return f"{float(v):,.2f}"
    except Exception:
        return html.escape(str(v))
def cell(col, v):
    if isinstance(v, str) or (hasattr(v, "item") and isinstance(v.item(), str)):
        return html.escape(str(v))
    s = fnum(v)
    if "Pct" in col or "Rate" in col:
        return s + "%"
    if "Usd" in col or "Cost" in col or "Spend" in col:
        return "$" + s
    return s
def table_html(df):
    cols = list(df.columns)
    head = "".join(f"<th>{html.escape(c)}</th>" for c in cols)
    body = "".join("<tr>" + "".join(f"<td>{cell(c, r[c])}</td>" for c in cols) + "</tr>" for _, r in df.head(12).iterrows())
    note = f'<p style="font-size:.82rem;color:#5b6672;">Showing {min(12,len(df))} of {len(df)} rows.</p>' if len(df) > 12 else ""
    return f'<div class="table-wrap"><table class="data"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>{note}'
def finding(df):
    row = df.iloc[0]; parts = []
    for c in df.columns:
        if c in SKIP or c.endswith("ID"): continue
        v = row[c]
        if isinstance(v, float) and pd.isna(v): continue
        parts.append(f"{c} = {cell(c, v)}")
        if len(parts) >= 3: break
    return ", ".join(parts)
def steps_html():
    out = []
    for g0, g1, gname in GROUPS:
        out.append(f'<h3 class="group-head" id="group-{g0}">{gname}</h3>')
        for r in [x for x in meta["results"] if g0 <= x["step"] <= g1]:
            st = r["step"]; df = pd.read_csv(Q / f"q{st:02d}_{r['key']}.csv")
            chart = f'<figure class="chart"><img src="outputs/charts/{CHART_AT[st]}" alt="{html.escape(r["title"])}"><figcaption>{html.escape(r["title"])}</figcaption></figure>' if st in CHART_AT else ""
            out.append(f'''<div class="step" id="q{st}"><div class="num">Step {st:02d}</div>
<h4 class="q">{html.escape(QUESTIONS[st])}</h4>
<details class="sql" open><summary>SQL — {html.escape(r["title"])}</summary><pre><code>{html.escape(SQL.get(st,""))}</code></pre></details>
{table_html(df)}{chart}
<div class="insight"><strong>Insight.</strong> {finding(df)}. Action: {ACTIONS[st]}</div></div>''')
    return "\n".join(out)
def toc():
    items = "".join(f'<li><a href="#group-{g0}">{gname}</a> <span style="color:#5b6672;">(steps {g0}–{g1})</span></li>' for g0, g1, gname in GROUPS)
    return f'<nav class="toc"><h3>Contents</h3><ol>{items}</ol></nav>'

data_rows = [("DimDate","Date","731","DateKey, FullDate, Year, Month"),
 ("DimRegion","Region","8","RegionID, RegionName, Zone, BasePopulation"),
 ("DimDepartment","Department","10","DepartmentID, DepartmentName, AnnualBudgetUsdM"),
 ("DimRevenueSource","Revenue source","6","SourceID, SourceName, RevenueType"),
 ("DimService","Public service","8","ServiceID, ServiceName, DepartmentID"),
 ("DimDemographic","Region-year-demographic","96","Year, Region, AgeBand, Gender, Population"),
 ("FactBudget","Department-quarter","80","Original/Revised/Released budget"),
 ("FactRevenueCollection","Region-month-source","1,152","AssessedUsd, CollectedUsd"),
 ("FactExpenditure","Department-month-region-category","9,600","AmountUsd"),
 ("FactServiceDelivery","Service-month-region","1,536","Requests, Resolved, Backlog, Wait, Satisfaction")]
data_html = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a,b,c,d in data_rows)

doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#f6f5f0"><title>Government &amp; Public Sector SQL Analysis Report</title><style>{CSS}</style></head><body>
<main class="wrap"><header><div style="color:#0d7a6f;font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">Data Analytics Portfolio — Phase 16 — SQL</div>
<h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid #0d7a6f;padding-bottom:.7rem;">Government &amp; Public Sector Analytics</h1>
<p style="font-size:1.05rem;color:#5b6672;max-width:78ch;">A 48-step SQL audit of budget execution, revenue collection, public expenditure, demography and service delivery.</p>
<table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;"><tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr><tr><td>Date</td><td>2026-12-13</td></tr><tr><td>Dataset</td><td>GovtAnalytics (synthetic/practice local model)</td></tr><tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr><tr><td>Scope</td><td>48 business questions across budgets, revenue, expenditure, demography and public services.</td></tr></table></header>
<section><h2>Executive summary</h2>
<p>Public finance pack (synthetic/practice): a <strong>${S['total_budget_usd']/1e9:,.2f}b</strong> budget across <strong>{S['departments']}</strong> departments and <strong>{S['regions']}</strong> regions, of which <strong>95.91%</strong> of released funds is spent. Revenue collection reached <strong>${S['revenue_usd']/1e9:,.2f}b</strong> at an <strong>{S['collection_efficiency_pct']}%</strong> collection efficiency, leaving a <strong>${abs(S['fiscal_balance_usd'])/1e6:,.1f}m</strong> fiscal deficit against <strong>${S['expenditure_usd']/1e9:,.2f}b</strong> expenditure. Population is <strong>{S['population']/1e6:,.1f}m</strong>, revenue per capita <strong>${S['revenue_per_capita_usd']}</strong>, <strong>{S['services_resolved']:,}</strong> service requests resolved at an average satisfaction of <strong>{S['avg_satisfaction']}</strong>, and DQ issues <strong>{S['dq_issues']}</strong>.</p>
<p><strong>Key findings.</strong> Education (${2288/1000:,.1f}b), Health (${1872/1000:,.1f}b) and Infrastructure (${1664/1000:,.1f}b) dominate the budget; Health spends 99.65% of release while Education, despite the largest envelope, spends 94.53%. VAT (30.58%), PAYE (26.19%) and Corporate Tax (19.66%) supply 76.4% of revenue; Import Duties collect most efficiently (84.97%). Personnel (34.13%) and Capital Projects (29.86%) lead expenditure. Every region runs a deficit, led by Lagos (−$141.9m). Primary Healthcare carries the most demand (707,345 requests), Road Maintenance the longest wait (19.2 days), and Social Grants deliver the most output per budget dollar (1,438.55 resolved per $m).</p>
<p><strong>Recommendations.</strong> (1) Lift release and execution rates in Education and Infrastructure. (2) Close the structural deficit by growing revenue faster than spending, with monthly cash management. (3) Cut waits in road maintenance, water and transport. (4) Reallocate toward high-throughput services. (5) Keep DQ and reconciliation gates in every refresh.</p>
<div class="kpi-grid">
<div class="kpi"><span class="label">Total budget</span><span class="value">${S['total_budget_usd']/1e9:,.2f}b</span></div>
<div class="kpi"><span class="label">Revenue collected</span><span class="value">${S['revenue_usd']/1e9:,.2f}b</span></div>
<div class="kpi"><span class="label">Expenditure</span><span class="value">${S['expenditure_usd']/1e9:,.2f}b</span></div>
<div class="kpi"><span class="label">Fiscal balance</span><span class="value">−${abs(S['fiscal_balance_usd'])/1e6:,.1f}m</span></div>
<div class="kpi"><span class="label">Budget utilisation</span><span class="value">{S['budget_utilisation_pct']}%</span></div>
<div class="kpi"><span class="label">Collection efficiency</span><span class="value">{S['collection_efficiency_pct']}%</span></div>
<div class="kpi"><span class="label">Population</span><span class="value">{S['population']/1e6:,.1f}m</span></div>
<div class="kpi"><span class="label">DQ issues</span><span class="value">{S['dq_issues']}</span></div>
</div></section>
<section class="pagebreak"><h2>1. Problem statement</h2>
<p>Government needs one reconciled view of the budget, revenue, expenditure and service delivery to allocate scarce public money and demonstrate delivery.</p>
<ol><li><strong>Budget execution gap.</strong> Budgets are allocated but release and spending rates are not read together.</li>
<li><strong>Revenue visibility.</strong> Assessed and collected revenue are tracked separately from expenditure, hiding the fiscal position.</li>
<li><strong>Service delivery.</strong> Demand, wait times, backlog and satisfaction are not linked to the money spent.</li></ol>
<h3>Objectives</h3><ul><li>Track budget release and utilisation by department, quarter and month.</li><li>Measure revenue by source and region, and collection efficiency.</li><li>Quantify the fiscal balance and per-capita spending.</li><li>Profile the population and connect it to service demand and coverage.</li><li>Deliver a documented 48-step audit with reproducible outputs.</li></ul></section>
<section><h2>2. Data &amp; methodology</h2>
<p>Synthetic government data was modelled as a local star schema across 2024–2025, with department-quarter budget facts, region-month revenue collections, department-month-region expenditure and service-delivery facts. The pipeline computes KPIs, writes 48 CSV result files, generates six charts, and builds this Phase 1-style report.</p>
<div class="table-wrap"><table class="data"><thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead><tbody>{data_html}</tbody></table></div>
<p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight/action. Every figure in this report is reproducible from the committed scripts.</p></section>
<section><h2>3. Data quality &amp; cleaning decisions</h2>
<p>DQ checks are embedded in the 48-step audit (steps 44–48). The current refresh recorded <strong>{S['dq_issues']}</strong> issues.</p>
<ul><li>Checked negative assessed or collected revenue, collected above assessed, and non-positive expenditure and budget releases.</li><li>Checked resolved requests exceeding requests and satisfaction outside 0–100.</li><li>Checked orphan region, source, department and service references across the fact tables.</li><li>Expenditure is normalised per department-year to released budget × utilisation, so it can never materially exceed release.</li><li>Population is fixed by region-year-age-gender, with a 2.5% annual growth assumption; dependency ratios are uniform by design.</li></ul></section>
<section><h2>4. Reconciliation &amp; benchmark notes</h2>
<ul><li><strong>Budget reconciliation.</strong> Original ${S['total_budget_usd']:,.2f} is revised to $10,996,530,000 and released $10,070,990,000, against ${S['expenditure_usd']:,.2f} expenditure (95.91% utilisation).</li><li><strong>Revenue reconciliation.</strong> Assessed $11,049,170,000 is collected at ${S['revenue_usd']:,.2f} (82.66%).</li><li><strong>Fiscal balance.</strong> Collected revenue minus expenditure gives −${abs(S['fiscal_balance_usd']):,.2f}.</li><li><strong>Service output.</strong> {S['services_resolved']:,} resolved requests against ${S['expenditure_usd']:,.2f} expenditure imply about $2.29 per resolved case overall; per-service cost ranges from $695 (Social Grants) to $3,518 (Public Schools).</li><li><strong>Benchmarks.</strong> All rates and thresholds are practice benchmarks for this synthetic model, not official statistics.</li></ul></section>
<section class="pagebreak"><h2>5. The 48-step analysis</h2><p>Steps 1–48 follow the established portfolio format. SQL for each step is shown alongside its result table.</p>{toc()}
{steps_html()}</section>
<section class="pagebreak"><h2>6. Dashboards</h2>
<p>The companion dashboard (<a href="DASHBOARD.html">DASHBOARD.html</a>) presents headline KPIs, budget execution, revenue, expenditure, population and service views on one screen. The Excel workbook (<a href="DASHBOARD.xlsx">DASHBOARD.xlsx</a>) contains the underlying tables.</p>
<figure class="chart"><img src="outputs/charts/monthly_revenue_expenditure.png" alt="Monthly revenue and expenditure"><figcaption>Monthly revenue against expenditure.</figcaption></figure>
<figure class="chart"><img src="outputs/charts/budget_utilisation_by_dept.png" alt="Budget utilisation by department"><figcaption>Budget utilisation by department.</figcaption></figure></section>
<section><h2>7. Conclusions &amp; recommendations</h2>
<ol><li><strong>Fix execution where budgets are biggest.</strong> Education holds the largest budget but spends 94.53% of release and receives only 89.56% release; Health executes 99.65%. Late release and weak absorption cost service delivery.</li>
<li><strong>Manage the structural deficit.</strong> Revenue covers 94.6% of expenditure (−$525.9m). Grow VAT, PAYE and corporate tax collections, lift efficiency above 82.66%, and use surplus months to build reserves.</li>
<li><strong>Cut waits in the worst services.</strong> Road Maintenance (19.2 days), Water Supply (12.9) and Public Transport (11.8) trail licensing (4.3); backlogs are a capacity signal.</li>
<li><strong>Buy more output per dollar.</strong> Social Grants, Waste Management and Business Licensing resolve over 1,330 cases per $m versus under 300 for roads and schools — rebalance toward high-throughput services where need allows.</li>
<li><strong>Keep the controls.</strong> Maintain zero-issue DQ checks and control-total reconciliation in every refresh.</li></ol>
<p>All figures are synthetic/practice data and reconcile to the committed scripts.</p></section>
<section><h2>Appendix A — Reproducibility</h2>
<pre><code>python analysis/generate_data.py
python analysis/government_pipeline.py
python analysis/build_report.py
python analysis/build_dashboard.py</code></pre>
<p>Outputs: <code>outputs/results/q01…q48_*.csv</code>, <code>outputs/charts/*.png</code>, <code>outputs/summary.json</code>. SQL: <code>sql/01_kpi_and_trends.sql</code>, <code>sql/02_advanced_analytics.sql</code>.</p></section>
<footer style="margin-top:3rem;padding-top:1rem;border-top:1px solid #e3ded3;color:#5b6672;font-size:.85rem;">Phase 16 — Government &amp; Public Sector Analytics · 48-step SQL audit · synthetic/practice dataset.</footer>
</main></body></html>'''
(ROOT / "REPORT.html").write_text(doc, encoding="utf-8")
print("report written", len(doc))
