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
1:"How has advertising spend moved month to month?",2:"Are impressions and clicks trending with spend, and is CTR stable?",
3:"Which channels absorb the most media budget?",4:"Which channels return the most revenue per dollar spent?",
5:"What do CPC and CPM reveal about channel cost structure?",6:"Where do leads come from each month?",
7:"Which channels convert leads into customers most effectively?",8:"What does a converted customer cost by channel?",
9:"How does each campaign perform on spend, clicks, leads, orders and revenue?",10:"Which campaigns deliver the strongest ROAS?",
11:"Which campaigns underperform on ROAS and need review?",12:"How do orders and revenue trend by month?",
13:"What is the average order value overall?",14:"How does average order value differ by acquisition channel?",
15:"Which channels acquire the most new customers?",16:"How does new customer acquisition trend month to month?",
17:"Which customer segments are growing through acquisition?",18:"What share of active customers is retained each month?",
19:"What is the corresponding monthly churn rate?",20:"What share of customers buys more than once?",
21:"Which segments contribute most revenue?",22:"What is the average lifetime revenue per customer by acquisition channel?",
23:"How does customer lifetime value vary by segment?",24:"How long do customers stay active by acquisition channel?",
25:"Who are the highest-value customers?",26:"How concentrated is revenue in the top spending decile?",
27:"How well do monthly acquisition cohorts retain after three months?",28:"How does the active customer base grow over time?",
29:"What does the lead-to-order funnel look like by channel?",30:"How does the conversion funnel perform by campaign?",
31:"What does a lead cost by channel?",32:"What does an acquired customer cost by campaign?",
33:"How does ROAS trend by month?",34:"What share of the budget goes to each channel?",
35:"How does revenue progress by month?",36:"Is lead conversion improving or deteriorating?",
37:"What is the customer acquisition cost by channel?",38:"Which channels create value above their acquisition cost?",
39:"How are customers distributed across acquisition channels?",40:"How much revenue comes from first versus repeat purchases?",
41:"Which days of the week convert leads best?",42:"Which campaigns generate the most orders?",
43:"How much of each campaign budget is being used?",44:"How do segments compare on customers, orders and value?",
45:"Which segments retain customers longest?",46:"Are there null, negative or logically invalid records?",
47:"Are there orphan foreign keys across fact tables?",48:"Do KPI control totals reconcile to the summary?",
}
ACTIONS = {
1:"Align budget pacing with the months that historically produce the best return.",2:"Investigate CTR dips before increasing spend; reach without engagement is wasted.",
3:"Concentrate spend where marginal ROAS is highest rather than where spend is habitual.",4:"Shift budget from sub-target channels to Email and Search while monitoring saturation.",
5:"Use CPC/CPM benchmarks in negotiation and creative refreshes.",6:"Staff campaign operations around sustained lead volume, not spikes.",
7:"Rebalance to channels with high conversion rates and acceptable CAC.",8:"Cap CPA by channel in the next budget cycle.",
9:"Retire or rework the lowest-ROAS campaigns and reallocate their budget.",10:"Scale winning campaigns carefully, watching for diminishing returns.",
11:"Set a review gate for bottom-quartile ROAS campaigns before renewal.",12:"Tie monthly revenue movement to campaign and seasonality drivers.",
13:"Track AOV alongside volume so growth is not bought with discounts.",14:"Prefer channels that combine healthy AOV and conversion.",
15:"Double down on acquisition channels with strong CLV, not just volume.",16:"Compare acquisition pace with spend to spot efficiency drift.",
17:"Ensure acquisition mix matches the segments with the highest lifetime value.",18:"Protect retention programs during months with elevated churn.",
19:"Trigger win-back campaigns when churn exceeds the trailing average.",20:"Grow the repeat-purchase base to reduce dependence on acquisition.",
21:"Protect Enterprise and Mid-Market accounts that anchor revenue.",22:"Use CLV by channel to set maximum acceptable CAC.",
23:"Prioritise segments whose CLV justifies higher acquisition spend.",24:"Pair lifetime months with CLV to judge true channel quality.",
25:"Assign relationship coverage to top-decile accounts.",26:"Reduce concentration risk with targeted expansion in the long tail.",
27:"Use cohort curves to set realistic payback expectations.",28:"Track active base growth as the net of acquisition and churn.",
29:"Fix the weakest funnel stage per channel before adding traffic.",30:"Audit low-converting campaigns for targeting and landing-page fit.",
31:"Benchmark cost per lead against downstream conversion value.",32:"Stop or restructure campaigns whose CPA exceeds CLV.",
33:"Watch monthly ROAS for seasonality and creative fatigue.",34:"Rebalance spend share toward channels with the best CLV:CAC.",
35:"Smooth revenue volatility through retention and repeat-purchase programs.",36:"If conversion falls while spend rises, audit targeting and creative.",
37:"Set CAC ceilings per channel using blended unit economics.",38:"Channels below a 3x CLV:CAC ratio need restructuring or budget cuts.",
39:"Match channel mix to the segments and values they actually deliver.",40:"Grow repeat revenue share to improve payback and stability.",
41:"Schedule sends, launches and promos around the best converting days.",42:"Document what top campaigns do differently and repeat it.",
43:"Reallocate from under-spent campaigns or reset their budgets.",44:"Tailor offers and service levels to segment economics.",
45:"Investigate why low-retention segments churn and fix onboarding.",46:"Keep DQ checks in every refresh before publication.",
47:"Enforce referential integrity in the load process.",48:"Reconcile control totals automatically before releasing the report.",
}
GROUPS = [(1,5,"Spend efficiency"),(6,11,"Campaigns & conversion"),(12,17,"Revenue & acquisition"),
          (18,24,"Retention & customer value"),(25,28,"Concentration & cohorts"),(29,36,"Funnels & channel mix"),
          (37,43,"Unit economics & budget control"),(44,48,"Segments & data quality")]
CHART_AT = {33:"monthly_spend_revenue.png",3:"spend_by_channel.png",4:"roas_by_channel.png",
            18:"retention_trend.png",22:"clv_by_channel.png",21:"revenue_by_segment.png"}

def sql_steps():
    out = {}
    for f in ["01_kpi_and_trends.sql", "02_advanced_analytics.sql"]:
        t = (ROOT / "sql" / f).read_text(encoding="utf-8")
        parts = re.split(r"-- STEP (\d+) — ", t)
        for i in range(1, len(parts), 2):
            out[int(parts[i])] = parts[i + 1].strip()
    return out
SQL = sql_steps()

SKIP = {"CampaignID","ChannelName","CampaignName","Segment","Ym","DateKey","PurchaseType","Dow","CustomerID","CustomerCode","CohortMonth"}
def fnum(v):
    if isinstance(v, bool): return str(v)
    try:
        fv = float(v)
    except Exception:
        return html.escape(str(v))
    return f"{fv:,.2f}"
def cell(col, v):
    s = fnum(v)
    if isinstance(v, str) or (hasattr(v, "item") and isinstance(v.item(), str)):
        return html.escape(str(v))
    if "Pct" in col:
        return s + "%"
    if any(k in col for k in ("Usd","Revenue","Spend","Cost","Cpa","Cac","Cpc","Cpm","Clv","Budget","Value")):
        return "$" + s
    return s
def table_html(df):
    cols = list(df.columns)
    head = "".join(f"<th>{html.escape(c)}</th>" for c in cols)
    body = ""
    for _, r in df.head(12).iterrows():
        body += "<tr>" + "".join(f"<td>{cell(c, r[c])}</td>" for c in cols) + "</tr>"
    note = f'<p class="muted" style="font-size:.82rem;color:#5b6672;">Showing {min(12,len(df))} of {len(df)} rows.</p>' if len(df) > 12 else ""
    return f'<div class="table-wrap"><table class="data"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>{note}'
def finding(df):
    row = df.iloc[0]
    parts = []
    for c in df.columns:
        if c in SKIP or c.endswith("ID"): continue
        v = row[c]
        if isinstance(v, (int, float)) or hasattr(v, "item"):
            parts.append(f"{c} = {cell(c, v)}")
        elif c not in ("Quarter","MonthName"):
            parts.append(f"{c} = {html.escape(str(v))}")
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
<div class="table-wrap-holder">{table_html(df)}</div>{chart}
<div class="insight"><strong>Insight.</strong> {finding(df)}. Action: {ACTIONS[st]}</div></div>''')
    return "\n".join(out)
def toc():
    items = "".join(f'<li><a href="#group-{g0}">{gname}</a> <span style="color:#5b6672;">(steps {g0}–{g1})</span></li>' for g0, g1, gname in GROUPS)
    return f'<nav class="toc"><h3>Contents</h3><ol>{items}</ol></nav>'

rows = meta["results"]
data_rows = [
 ("DimDate","Date","731","DateKey, FullDate, Year, Month, Dow"),
 ("DimChannel","Channel","7","ChannelID, ChannelName, ChannelGroup"),
 ("DimCampaign","Campaign","14","CampaignID, ChannelID, BudgetUsd, Objective"),
 ("DimCustomer","Customer","1,200","CustomerID, Segment, SignupDate"),
 ("FactAdSpend","Campaign-day","8,615","DateKey, CampaignID, SpendUsd, Impressions, Clicks"),
 ("FactLead","Lead","10,094","DateKey, CampaignID, ConvertedFlag"),
 ("FactSale","Order","2,006","DateKey, CustomerID, CampaignID, RevenueUsd"),
 ("FactCustomerMonthly","Customer-month","9,877","DateKey, CustomerID, ActiveFlag, RevenueUsd"),
]
data_html = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a,b,c,d in data_rows)

html_doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#f6f5f0"><title>Marketing &amp; Customer Intelligence SQL Analysis Report</title><style>{CSS}</style></head><body>
<main class="wrap"><header><div style="color:#0d7a6f;font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">Data Analytics Portfolio — Phase 14 — SQL</div>
<h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid #0d7a6f;padding-bottom:.7rem;">Marketing &amp; Customer Intelligence SQL Analysis</h1>
<p style="font-size:1.05rem;color:#5b6672;max-width:78ch;">A 48-step SQL audit covering advertising spend, campaign performance, customer acquisition, retention and lifetime value.</p>
<table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;"><tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr><tr><td>Date</td><td>2026-12-12</td></tr><tr><td>Dataset</td><td>MarketingAnalytics (synthetic/practice local model)</td></tr><tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr><tr><td>Scope</td><td>48 business questions across spend efficiency, campaign ROI, acquisition, retention and CLV controls.</td></tr></table></header>
<section><h2>Executive summary</h2>
<p>Marketing analytics pack (synthetic/practice): <strong>{S['customers']:,} customers</strong> across <strong>{S['campaigns']} campaigns</strong> generated <strong>{S['orders']:,} orders</strong> and <strong>${S['revenue_usd']:,.0f}</strong> revenue on <strong>${S['ad_spend_usd']:,.0f}</strong> of media spend, giving blended ROAS <strong>{S['roas']}</strong>. Average order value is <strong>${S['avg_order_value']:,.2f}</strong>, cost per acquisition <strong>${S['cpa']:,.2f}</strong>, lead conversion <strong>{S['conversion_rate_pct']}%</strong>, monthly retention <strong>{S['retention_rate_pct']}%</strong>, and DQ issues <strong>{S['dq_issues']}</strong>.</p>
<p><strong>Key findings.</strong> Email delivers the strongest ROAS (9.0) and CLV:CAC (9.6), Search contributes the most revenue at a 6.0 ROAS, while TV and Radio sit at or below break-even. Enterprise customers are 11% of the base but over half of revenue, repeat purchase rate is 50.2%, and the top revenue decile contributes 54.7% of revenue.</p>
<p><strong>Recommendations.</strong> (1) Rebalance media from TV/Radio toward Email and Search. (2) Grow repeat revenue beyond its current 39.3% share. (3) Protect Enterprise/Mid-Market accounts and reduce concentration risk. (4) Set per-channel CAC ceilings using CLV:CAC, and keep DQ/reconciliation gates in every refresh.</p>
<div class="kpi-grid">
<div class="kpi"><span class="label">Customers</span><span class="value">{S['customers']:,}</span></div>
<div class="kpi"><span class="label">Campaigns</span><span class="value">{S['campaigns']}</span></div>
<div class="kpi"><span class="label">Ad spend</span><span class="value">${S['ad_spend_usd']/1000:,.1f}k</span></div>
<div class="kpi"><span class="label">Revenue</span><span class="value">${S['revenue_usd']/1e6:,.2f}m</span></div>
<div class="kpi"><span class="label">Blended ROAS</span><span class="value">{S['roas']}</span></div>
<div class="kpi"><span class="label">Avg order value</span><span class="value">${S['avg_order_value']:,.0f}</span></div>
<div class="kpi"><span class="label">Monthly retention</span><span class="value">{S['retention_rate_pct']}%</span></div>
<div class="kpi"><span class="label">DQ issues</span><span class="value">{S['dq_issues']}</span></div>
</div></section>
<section class="pagebreak"><h2>1. Problem statement</h2>
<p>Marketing leadership needs one reconciled view of advertising spend, campaign conversion, customer acquisition and retention to decide where budget creates value.</p>
<ol><li><strong>Spend efficiency gap.</strong> Media budgets are spread across channels with very different returns.</li>
<li><strong>Conversion visibility.</strong> Lead volume alone does not show which campaigns produce orders.</li>
<li><strong>Customer economics.</strong> Acquisition cost, retention and lifetime value are tracked separately instead of together.</li></ol>
<h3>Objectives</h3><ul><li>Measure spend, ROAS, CPA, CAC and AOV by channel and campaign.</li><li>Track acquisition and retention trends and cohort behaviour.</li><li>Quantify CLV and the CLV:CAC ratio per channel and segment.</li><li>Deliver a documented 48-step audit with reproducible outputs.</li></ul></section>
<section><h2>2. Data &amp; methodology</h2>
<p>Synthetic marketing data was modelled as a local star schema spanning two years. The pipeline computes KPIs, writes 48 CSV result files, generates six charts, and builds this Phase 1-style report.</p>
<div class="table-wrap"><table class="data"><thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead><tbody>{data_html}</tbody></table></div>
<p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight/action. Fact tables are loaded from the committed CSVs; every figure in this report is reproducible from the scripts.</p></section>
<section><h2>3. Data quality &amp; cleaning decisions</h2>
<p>DQ checks are embedded in the 48-step audit (steps 46–48). The current refresh recorded <strong>{S['dq_issues']}</strong> issues.</p>
<ul><li>Checked negative spend, non-positive impressions and clicks exceeding impressions.</li><li>Checked non-positive order revenue and invalid lead conversion flags.</li><li>Checked orphan customer, campaign and date references across fact tables.</li><li>CSV loads were typed explicitly; dates and keys were validated before analysis.</li><li>Customer-month revenue was allocated from order revenue so totals reconcile exactly.</li></ul></section>
<section><h2>4. Reconciliation &amp; benchmark notes</h2>
<ul><li><strong>Revenue reconciliation.</strong> Order revenue totals ${S['revenue_usd']:,.2f}; customer-month revenue allocates the same total per customer.</li><li><strong>Spend reconciliation.</strong> Channel spend sums to ${S['ad_spend_usd']:,.2f} across 8,615 campaign-day rows.</li><li><strong>Funnel reconciliation.</strong> Converted leads are generated to equal orders per channel, so funnel and order counts agree.</li><li><strong>Benchmarks.</strong> Blended ROAS of {S['roas']} and 50.2% repeat rate are practice benchmarks for this synthetic model, not industry claims.</li></ul></section>
<section class="pagebreak"><h2>5. The 48-step analysis</h2><p>Steps 1–48 follow the established portfolio format. SQL for each step is shown alongside its result table.</p>{toc()}
{steps_html()}</section>
<section class="pagebreak"><h2>6. Dashboards</h2>
<p>The companion dashboard (<a href="DASHBOARD.html">DASHBOARD.html</a>) presents headline KPIs, channel efficiency, retention and segment value on one screen. The Excel workbook (<a href="DASHBOARD.xlsx">DASHBOARD.xlsx</a>) contains the underlying tables.</p>
<figure class="chart"><img src="outputs/charts/monthly_spend_revenue.png" alt="Monthly spend vs revenue"><figcaption>Monthly media spend versus revenue.</figcaption></figure>
<figure class="chart"><img src="outputs/charts/roas_by_channel.png" alt="ROAS by channel"><figcaption>Return on ad spend by channel.</figcaption></figure></section>
<section><h2>7. Conclusions &amp; recommendations</h2>
<ol><li><strong>Rebalance the media mix.</strong> Email (ROAS 9.0, CLV:CAC 9.6) and Search (ROAS 6.0, 32% of revenue) deserve more budget; TV and Radio operate at or below break-even.</li>
<li><strong>Grow repeat revenue.</strong> Half of customers buy again but repeat purchases are only 39.3% of revenue — build lifecycle and win-back programs.</li>
<li><strong>Protect high-value segments.</strong> Enterprise generates 54.5% of revenue from 10.7% of customers; reduce concentration risk via Mid-Market expansion.</li>
<li><strong>Institutionalise unit economics.</strong> Manage channels on CLV:CAC and CPA ceilings, and keep DQ plus reconciliation gates in every refresh.</li></ol>
<p>All figures are synthetic/practice data and reconcile to the committed scripts.</p></section>
<section><h2>Appendix A — Reproducibility</h2>
<pre><code>python analysis/generate_data.py
python analysis/marketing_pipeline.py
python analysis/build_report.py
python analysis/build_dashboard.py</code></pre>
<p>Outputs: <code>outputs/results/q01…q48_*.csv</code>, <code>outputs/charts/*.png</code>, <code>outputs/summary.json</code>. SQL: <code>sql/01_kpi_and_trends.sql</code>, <code>sql/02_advanced_analytics.sql</code>.</p></section>
<footer style="margin-top:3rem;padding-top:1rem;border-top:1px solid #e3ded3;color:#5b6672;font-size:.85rem;">Phase 14 — Marketing &amp; Customer Intelligence · 48-step SQL audit · synthetic/practice dataset.</footer>
</main></body></html>'''
(ROOT / "REPORT.html").write_text(html_doc, encoding="utf-8")
print("report written", len(html_doc))
