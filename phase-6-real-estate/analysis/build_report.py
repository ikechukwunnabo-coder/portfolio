from __future__ import annotations
import base64, json, os, re
from datetime import datetime
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
RES = OUT / "results"
CHARTS = OUT / "charts"
SQL_DIR = ROOT / "sql"
DOC_CSS = ROOT.parent / "assets" / "doc.css"
THEME_CSS = Path(os.path.relpath(ROOT.parent / "assets" / "theme.css", ROOT)).as_posix()
THEME_JS = Path(os.path.relpath(ROOT.parent / "assets" / "theme.js", ROOT)).as_posix()
SUMMARY = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
RESULTS_INDEX = {int(k): v for k, v in SUMMARY["results_index"].items()}
INK, TEAL, OCHRE, MUTED, PAPER, GRID = "#1d232b", "#0d7a6f", "#b26a1f", "#5b6672", "#faf8f4", "#e3ded3"

def load(step:int)->pd.DataFrame: return pd.read_csv(RES / f"q{step:02d}_{RESULTS_INDEX[step]}.csv")
def money(x):
    try: x=float(x)
    except Exception: return str(x)
    a=abs(x); sign="-" if x<0 else ""
    if a>=1e9: return f"{sign}${a/1e9:.2f}bn"
    if a>=1e6: return f"{sign}${a/1e6:.2f}m"
    if a>=1e3: return f"{sign}${a/1e3:.1f}k"
    return f"{sign}${a:,.2f}"
def pc(x): return f"{float(x):.2f}%"
def img_data_uri(path:Path)->str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
def esc(s): return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def parse_sql_steps()->dict[int,str]:
    steps={}
    pattern=re.compile(r"/\*[^\n]*?\bSTEP\s+(\d+)\b[^\n]*?\*/")
    for fname in ("01_kpi_and_trends.sql","02_advanced_analytics.sql"):
        text=(SQL_DIR/fname).read_text(encoding="utf-8")
        matches=list(pattern.finditer(text))
        for i,m in enumerate(matches):
            n=int(m.group(1)); start=m.end(); end=matches[i+1].start() if i+1 < len(matches) else len(text)
            chunk=text[start:end].strip(); chunk=re.sub(r"(?im)^\s*GO\s*;?\s*$","",chunk).strip(); chunk=re.sub(r"\n{3,}","\n\n",chunk)
            if chunk: steps[n]=(steps.get(n,"")+"\n\n"+chunk).strip() if n in steps else chunk
    for n,chunk in steps.items():
        lines=[ln.rstrip() for ln in chunk.splitlines()]
        while lines and lines[-1].strip()=="": lines.pop()
        if lines and lines[-1].strip().upper()!="GO": lines.append("GO")
        steps[n]="\n".join(lines).strip()
    return steps
SQL_STEPS=parse_sql_steps()

STEP_META={
 1:("Monthly revenue trend","How did revenue, sales count, and gross profit move month by month?","Revenue/profit trend over 36 months (closed sales).","Scale listing/agent capacity in peak months; investigate dips."),
 2:("Monthly profit trend","Did gross profit track revenue, and what was monthly margin?","Profit and margin trend; margin stability vs volume swings.","Protect margin when revenue spikes from high-cost deals."),
 3:("Rolling 3-month revenue","What is the smoothed revenue trend after month-to-month noise?","3-month rolling average for direction.","Use rolling trend for targets, not single-month spikes."),
 4:("YoY monthly performance","How do the same calendar months compare across years?","Year/month comparison (2023-2025).","Plan staffing/marketing for seasonally strong months."),
 5:("Average price by property type","Which property types command the highest prices and revenue?","Property type price and revenue mix.","Prioritize inventory in high-value/high-margin types."),
 6:("Revenue by city","Which cities generate the most revenue and profit?","City-level revenue/profit concentration.","Focus agent coverage on top cities."),
 7:("Revenue by neighborhood","Which neighborhoods drive revenue concentration?","Neighborhood ranking for local strategy.","Double down on top neighborhoods; diagnose weak ones."),
 8:("Agent performance","Which agents generate the most closed revenue/profit?","Agent scorecard (closed deals).","Replicate top-agent playbooks; coach low performers."),
 9:("Agent ranking","What is the explicit agent rank by gross profit?","Dense rank by gross profit.","Use as performance-review baseline with context."),
 10:("Agent sale-to-list ratio","Which agents close closest to (or above) list price?","Pricing/negotiation effectiveness proxy.","Review underperforming pricing strategies."),
 11:("Sale-to-list by property type","Which property types hold price best?","Sale-to-list and DOM by type.","Set list-price expectations by type."),
 12:("Sale-to-list by city","Where do sellers achieve strongest sale-to-list outcomes?","City pricing strength.","Adjust pricing guidance by city."),
 13:("DOM by property type","Which property types take longest to sell?","DOM distribution by type.","Intervene on slow types with pricing/staging."),
 14:("DOM by city","Which cities have slower/faster closings?","City DOM benchmark.","Investigate slow-city listing quality/pricing."),
 15:("DOM by agent","Which agents close faster?","Agent speed (DOM) comparison.","Share fast-agent practices; support slow pipelines."),
 16:("Price band distribution","How are sales distributed across price bands?","Volume/margin by price band.","Balance inventory across price bands."),
 17:("Listing status funnel","What share of listings sold, remain active, or were withdrawn?","Pipeline conversion snapshot.","Reduce withdrawals; improve active-listing conversion."),
 18:("Listing source conversion","Which listing sources produce sold listings at best rate?","Source effectiveness.","Invest in high-conversion sources."),
 19:("Monthly listing volume","How much new listing inventory entered each month?","Listing inflow trend.","Align acquisition marketing with demand."),
 20:("Monthly close volume","How many sales closed each month?","Closed volume trend.","Monitor capacity against close volume."),
 21:("Active inventory snapshot","Where is active inventory currently concentrated?","Active listings by city/type.","Rebalance stale/overstocked segments."),
 22:("Stale active listings","Which active listings are aging (>=90 days)?","Aging inventory risk list.","Reprice/refresh stale listings."),
 23:("Withdrawn listing analysis","Where are withdrawals concentrated?","Withdrawal pattern by city/type.","Address pricing/expectation mismatch."),
 24:("Seasonality by close month","Which calendar months are strongest?","Month-of-year seasonality.","Time campaigns to seasonal peaks."),
 25:("Monthly avg price and DOM","Do price and DOM move together?","Price/DOM relationship over time.","Watch for rising DOM with falling price."),
 26:("Quarterly performance","How does performance look by quarter?","Quarterly rollup.","Use for executive quarterly review."),
 27:("Weekday close pattern","Do closings cluster on certain weekdays?","Operational weekday pattern.","Staff closing/admin support accordingly."),
 28:("Season performance","Which season performs best?","Seasonal revenue/DOM summary.","Seasonal planning playbook."),
 29:("Listing source performance","Which sources produce volume and conversion?","Source scorecard.","Prioritize high-yield channels."),
 30:("Property age band performance","How does property age relate to price/sales?","Age-band pricing profile.","Target renovation/marketing by age band."),
 31:("Bedroom-count performance","How do bedroom counts affect price and $/sqft?","Bedroom demand profile.","Guide acquisition by bedroom mix."),
 32:("Bathroom-count performance","How do bathrooms affect price and $/sqft?","Bathroom value profile.","Highlight high-value configurations."),
 33:("Pool impact","Do pools correlate with higher prices?","Pool vs no-pool comparison.","Use pool as pricing feature where supported."),
 34:("Garage spaces performance","How does garage capacity relate to value?","Garage-value profile.","Include garage in valuation narrative."),
 35:("Property size band performance","How does size band affect price/revenue?","Size-band economics.","Balance inventory by size segment."),
 36:("Transaction cost breakdown","Which transaction cost categories consume the most cash?","Cost structure.","Negotiate/control largest cost categories."),
 37:("Profit by city","Which cities generate the most gross profit?","City profit ranking.","Prioritize profitable markets."),
 38:("Profit by neighborhood","Which neighborhoods generate the most gross profit?","Neighborhood profit ranking.","Localize investment decisions."),
 39:("Profit by agent","Which agents produce the most gross profit?","Agent profit ranking.","Incentivize profitable deal quality."),
 40:("Profit margin band distribution","How many deals fall into each margin band?","Margin quality distribution.","Review low-margin deal controls."),
 41:("High cost-rate deals","Which deals had the highest cost rates?","Cost leakage exceptions.","Audit high-cost deals for process fixes."),
 42:("Margin by property type and city","Where are margins strongest/weakest by type and city?","Margin matrix.","Avoid weak type-city combinations."),
 43:("Neighborhood revenue Pareto","How concentrated is revenue across neighborhoods?","Pareto concentration.","Manage concentration risk."),
 44:("Property type profit Pareto","Which property types contribute most profit?","Profit concentration by type.","Protect core profit types."),
 45:("Top 10 profitable sales","Which individual sales generated the most gross profit?","Best deals.","Study repeatable traits of top deals."),
 46:("Data quality checks","Are key integrity checks passing?","DQ gate before decisions.","Fix any failing checks before reporting."),
 47:("Audit / row-count reconciliation","Do source table counts reconcile to exported inputs?","Source audit trail.","Confirms analysis used complete exports."),
 48:("Profit ledger reconciliation","Does revenue-cost-expense math reconcile to gross profit?","Profit equation control check.","Confirms metric integrity."),
}

def df_html(df,max_rows=12):
    d=df.copy()
    if len(d)>max_rows: d=d.head(max_rows)
    return "<div class='table-wrap'>" + d.to_html(index=False, border=0, float_format=lambda x: f"{x:,.2f}") + "</div>" 

def insight_for(step,df):
    if df.empty: return "No rows returned."
    if step==1: r=df.loc[df['Revenue'].idxmax()]; return f"Peak month: <b>{esc(r['MonthLabel'])}</b> revenue {money(r['Revenue'])}, gross profit {money(r['GrossProfit'])}, {int(r['Sales'])} sales."
    if step==2: r=df.loc[df['MarginPct'].idxmin()]; return f"Lowest monthly margin: <b>{esc(r['MonthLabel'])}</b> at {pc(r['MarginPct'])} (profit {money(r['GrossProfit'])} on {money(r['Revenue'])})."
    if step==3: return f"Latest 3-month rolling revenue: <b>{money(df.iloc[-1]['Rolling3MoRevenue'])}</b> (latest month {esc(df.iloc[-1]['MonthLabel'])})."
    if step==4:
        by_year=df.groupby('Year',as_index=False).agg(Revenue=('Revenue','sum'),Sales=('Sales','sum')); best=by_year.loc[by_year['Revenue'].idxmax()]
        return f"Highest annual revenue in view: <b>{int(best['Year'])}</b> ({money(best['Revenue'])}, {int(best['Sales'])} sales)."
    if step==5: r=df.iloc[0]; return f"Top property type by revenue: <b>{esc(r['PropertyType'])}</b> ({money(r['Revenue'])}, avg price {money(r['AvgSalePrice'])})."
    if step==6: r=df.iloc[0]; return f"Top city: <b>{esc(r['City'])}</b> with {money(r['Revenue'])} revenue and {money(r['GrossProfit'])} gross profit."
    if step==7: r=df.iloc[0]; return f"Top neighborhood: <b>{esc(r['City'])} / {esc(r['Neighborhood'])}</b> ({money(r['Revenue'])} revenue)."
    if step==8: r=df.iloc[0]; return f"Top agent by gross profit: <b>{esc(r['AgentName'])}</b> ({money(r['GrossProfit'])} gross profit, {int(r['ClosedSales'])} closed sales)."
    if step==9: r=df.iloc[0]; return f"Rank #1 agent: <b>{esc(r['AgentName'])}</b> ({money(r['GrossProfit'])} gross profit)."
    if step==10: r=df.iloc[0]; return f"Best avg sale-to-list: <b>{esc(r['AgentName'])}</b> at {pc(r['AvgSaleToListPct'])}."
    if step==11: r=df.iloc[0]; return f"Best sale-to-list by type: <b>{esc(r['PropertyType'])}</b> ({pc(r['AvgSaleToListPct'])}, avg DOM {float(r['AvgDOM']):.1f})."
    if step==12: r=df.iloc[0]; return f"Strongest city sale-to-list: <b>{esc(r['City'])}</b> ({pc(r['AvgSaleToListPct'])})."
    if step==13: r=df.iloc[0]; return f"Slowest property type: <b>{esc(r['PropertyType'])}</b> (avg DOM {float(r['AvgDOM']):.1f} days)."
    if step==14: r=df.iloc[0]; return f"Slowest city: <b>{esc(r['City'])}</b> (avg DOM {float(r['AvgDOM']):.1f} days)."
    if step==15: r=df.iloc[0]; return f"Fastest agent: <b>{esc(r['AgentName'])}</b> (avg DOM {float(r['AvgDOM']):.1f} days)."
    if step==16: r=df.loc[df['Revenue'].idxmax()]; return f"Largest revenue band: <b>{esc(r['PriceBand'])}</b> ({money(r['Revenue'])}, {int(r['Sales'])} sales)."
    if step==17:
        sold=int(df.loc[df['Status']=='Sold','Listings'].sum()) if (df['Status']=='Sold').any() else 0
        return f"Listing funnel: <b>{sold}</b> sold out of {int(df['Listings'].sum())} listings ({pc(sold/df['Listings'].sum()*100)} sold rate)."
    if step==18: r=df.iloc[0]; return f"Top source by sold listings: <b>{esc(r['ListSource'])}</b> ({int(r['SoldListings'])} sold, {pc(r['SoldRatePct'])} sold rate)."
    if step==19: r=df.loc[df['Listings'].idxmax()]; return f"Peak listing month: <b>{esc(r['MonthLabel'])}</b> ({int(r['Listings'])} listings)."
    if step==20: r=df.loc[df['ClosedSales'].idxmax()]; return f"Peak close month: <b>{esc(r['MonthLabel'])}</b> ({int(r['ClosedSales'])} closed sales, {money(r['Revenue'])})."
    if step==21: return f"Active inventory snapshot covers <b>{int(df['ActiveListings'].sum())}</b> active listings across {df['City'].nunique()} cities."
    if step==22: return f"Stale listings (>=90 days): <b>{len(df)}</b> shown (top 20). Oldest: {int(df['AgeDays'].max())} days." if len(df) else "No stale active listings (>=90 days)."
    if step==23: r=df.iloc[0]; return f"Most withdrawals: <b>{esc(r['City'])} / {esc(r['PropertyType'])}</b> ({int(r['WithdrawnListings'])} withdrawals)."
    if step==24: r=df.loc[df['Revenue'].idxmax()]; return f"Strongest close month: <b>{esc(r['MonthName'])}</b> ({money(r['Revenue'])} revenue, {int(r['Sales'])} sales)."
    if step==25: r=df.loc[df['AvgSalePrice'].idxmax()]; return f"Highest avg sale price month: <b>{esc(r['MonthLabel'])}</b> ({money(r['AvgSalePrice'])})."
    if step==26: r=df.loc[df['Revenue'].idxmax()]; return f"Best quarter: <b>{esc(r['QuarterLabel'])}</b> ({money(r['Revenue'])} revenue, {int(r['Sales'])} sales)."
    if step==27: r=df.loc[df['Sales'].idxmax()]; return f"Busiest close weekday: <b>{esc(r['Weekday'])}</b> ({int(r['Sales'])} sales)."
    if step==28: r=df.iloc[0]; return f"Top season: <b>{esc(r['Season'])}</b> ({money(r['Revenue'])} revenue)."
    if step==29: r=df.loc[df['SoldRatePct'].idxmax()]; return f"Best conversion source: <b>{esc(r['ListSource'])}</b> ({pc(r['SoldRatePct'])} sold rate)."
    if step==30: r=df.loc[df['AvgSalePrice'].idxmax()]; return f"Highest avg price age band: <b>{esc(r['AgeBand'])}</b> ({money(r['AvgSalePrice'])})."
    if step==31: r=df.loc[df['Revenue'].idxmax()]; return f"Top bedroom count by revenue: <b>{esc(r['Bedrooms'])} bd</b> ({money(r['Revenue'])})."
    if step==32: r=df.loc[df['AvgSalePrice'].idxmax()]; return f"Highest avg price bathroom count: <b>{esc(r['Bathrooms'])}</b> ({money(r['AvgSalePrice'])})."
    if step==33: r=df.iloc[0]; return f"Higher avg price group: <b>{esc(r['PoolStatus'])}</b> ({money(r['AvgSalePrice'])})."
    if step==34: r=df.loc[df['AvgSalePrice'].idxmax()]; return f"Highest avg price garage count: <b>{esc(r['GarageSpaces'])}</b> ({money(r['AvgSalePrice'])})."
    if step==35: r=df.loc[df['Revenue'].idxmax()]; return f"Top size band by revenue: <b>{esc(r['SizeBand'])}</b> ({money(r['Revenue'])})."
    if step==36: r=df.iloc[0]; return f"Largest cost category: <b>{esc(r['CostCategory'])}</b> ({money(r['TotalCost'])}, {pc(r['SharePct'])} share)."
    if step==37: r=df.iloc[0]; return f"Most profitable city: <b>{esc(r['City'])}</b> ({money(r['GrossProfit'])} gross profit, {pc(r['MarginPct'])} margin)."
    if step==38: r=df.iloc[0]; return f"Most profitable neighborhood: <b>{esc(r['City'])} / {esc(r['Neighborhood'])}</b> ({money(r['GrossProfit'])})."
    if step==39: r=df.iloc[0]; return f"Most profitable agent: <b>{esc(r['AgentName'])}</b> ({money(r['GrossProfit'])})."
    if step==40: r=df.loc[df['Sales'].idxmax()]; return f"Most common margin band: <b>{esc(r['MarginBand'])}</b> ({int(r['Sales'])} sales)."
    if step==41: r=df.iloc[0]; return f"Highest cost-rate deal: <b>Sale {int(r['SaleID'])}</b> ({pc(r['CostRatePct'])} cost rate, {esc(r['City'])})."
    if step==42:
        best=df.loc[df['MarginPct'].idxmax()]; worst=df.loc[df['MarginPct'].idxmin()]
        return f"Best margin combo: <b>{esc(best['PropertyType'])} / {esc(best['City'])}</b> ({pc(best['MarginPct'])}). Weakest: <b>{esc(worst['PropertyType'])} / {esc(worst['City'])}</b> ({pc(worst['MarginPct'])})."
    if step==43:
        top80=df[df['CumulativePct']<=80.0001]; n=len(top80) if len(top80) else 1
        return f"<b>{n}</b> neighborhoods deliver ~80% of revenue (top: {esc(df.iloc[0]['Neighborhood'])}, {pc(df.iloc[0]['SharePct'])} share)."
    if step==44: r=df.iloc[0]; return f"Top property type by profit: <b>{esc(r['PropertyType'])}</b> ({money(r['GrossProfit'])}, {pc(r['SharePct'])} share)."
    if step==45: r=df.iloc[0]; return f"Top profitable sale: <b>Sale {int(r['SaleID'])}</b> ({money(r['GrossProfit'])} gross profit, {esc(r['City'])})."
    if step==46:
        issues=int(df['IssueCount'].sum()); return f"All <b>{len(df)}</b> data-quality checks passed (0 issues)." if issues==0 else f"<b>{issues}</b> data-quality issues detected across {len(df)} checks."
    if step==47: return f"Audit reconciliation covers <b>{len(df)}</b> tables / {int(df['RowCount'].sum()):,} rows exported."
    if step==48:
        r=df.iloc[0]; v=float(r['Variance']); return f"Profit ledger variance = <b>{money(v)}</b> (Sales {int(r['Sales'])}, Revenue {money(r['Revenue'])}, Gross profit {money(r['GrossProfit'])})."
    return f"Rows returned: {len(df)}."


GROUPS = {1:'Revenue & trend',5:'Pricing & property mix',8:'Agent performance',11:'Sale-to-list & DOM',17:'Costs & profit',25:'Pipeline & status',33:'Location & inventory',41:'Advanced segmentation & controls'}
CHART_MAP = {1:'01_monthly_revenue.png',2:'monthly_revenue_profit.png',4:'rolling_revenue.png',5:'avg_price_property_type.png',6:'profit_by_city.png',7:'pareto_neighborhood.png',8:'03_agent_revenue.png',36:'04_property_margin.png'}
def img_data_uri(path:Path):
    if not path.exists(): return ''
    b64=base64.b64encode(path.read_bytes()).decode('ascii')
    return f'data:image/png;base64,{b64}'

def step_card(step,title,question,why,action,df,sql):
    chart=''
    if step in CHART_MAP:
        cp=CHARTS/CHART_MAP[step]
        if cp.exists():
            chart=f'<figure class="chart"><img alt="chart" src="{img_data_uri(cp)}"></figure>'
    insight = insight_for(step,df)
    return f"""<div class="step" id="step{step}">
<h3><span class="num">Step {step}.</span> {esc(title)}</h3>
<div class="q">{esc(question)}</div>
<details class="sql" open><summary>SQL - Step {step}</summary><pre><code>{esc(sql)}</code></pre></details>
{df_html(df)}
{chart}
<div class="insight"><strong>Insight.</strong> {esc(insight)}</div>
</div>"""

def build():
    css = DOC_CSS.read_text(encoding="utf-8")
    extra = f"""
    .kpi-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:.9rem; margin:1.6rem 0 2.2rem; }}
    .kpi {{ background:var(--paper, #fff); border:1px solid var(--line, {GRID}); border-radius:9px; padding:.9rem 1rem; }}
    .kpi .label {{ color:{MUTED}; font-size:.78rem; display:block; }}
    .kpi .value {{ font-family:Georgia,serif; font-size:1.35rem; display:block; margin-top:.25rem; }}
    .step {{ margin:2.2rem 0 2.6rem; padding-top:.4rem; }}
    .step h3 {{ margin:.2rem 0 .5rem; font-size:1.22rem; color:{INK}; }}
    .step .q {{ color:{TEAL}; font-weight:600; margin:.2rem 0 .8rem; }}
    .step .num {{ font-family:Georgia,serif; color:{OCHRE}; font-weight:700; }}
    details.sql {{ margin:.8rem 0; border:1px solid var(--line, {GRID}); border-radius:8px; background:var(--paper, #fff); }}
    details.sql summary {{ cursor:pointer; padding:.55rem .9rem; font-size:.85rem; font-weight:600; color:{MUTED}; }}
    details.sql pre {{ margin:0; border-radius:0 0 8px 8px; max-width:100%; overflow:auto; max-height:420px; white-space:pre; -webkit-overflow-scrolling:touch; }}
    .chart img {{ width:100%; height:auto; border:1px solid var(--line, {GRID}); border-radius:8px; background:var(--paper, #fff); }}
    figure.chart {{ margin:1rem 0 1.2rem; }}
    .table-wrap {{ overflow:auto; max-width:100%; max-height:420px; margin:.8rem 0 1rem; -webkit-overflow-scrolling:touch; }}
    .insight {{ background:var(--soft, #f1ede4); border-left:4px solid {OCHRE}; padding:.7rem 1rem; margin:.9rem 0; }}
    .group-head {{ margin-top:3rem; padding:.5rem 0 .3rem; border-top:2px solid {TEAL}; }}
    .group-head h2 {{ border:none; margin:.2rem 0; padding:0; font-size:1.4rem; }}
    .toc {{ columns:2; column-gap:2rem; font-size:.9rem; }}
    .toc a {{ border:none; }}
    .meta-table td:first-child {{ color:{MUTED}; width:34%; }}
    @media print {{ .pagebreak {{ page-break-before:always; }} .kpi-grid {{ grid-template-columns:repeat(4,1fr); }} }}
    """
    rev=SUMMARY['revenue']; gp=SUMMARY['gross_profit']; margin=SUMMARY['margin_pct']; sales=SUMMARY['sales']
    listings=SUMMARY['listings']; active=SUMMARY['active_listings']; withdrawn=SUMMARY['withdrawn_listings']
    avg_price=SUMMARY['avg_sale_price']; avg_dom=SUMMARY['avg_dom']; avg_s2l=SUMMARY['avg_sale_to_list_pct']
    top_city=SUMMARY['top_city']; top_n=SUMMARY['top_neighborhood']; top_agent=SUMMARY['top_agent']; stale=SUMMARY['stale_listing_count']; dq=SUMMARY['dq_issues']
    parts=[]
    parts.append(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f6f5f0">
<title>RealEstate Analytics Sales & Profitability Analysis Report</title>
<style>{css}
{extra}</style>
<link rel="stylesheet" href="{THEME_CSS}">
<script src="{THEME_JS}"></script></head><body><main class="wrap">""")
    parts.append(f"""
<header>
  <div style="color:{TEAL};font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">
    Data Analytics Portfolio · Phase 6 · SQL Analytics
  </div>
  <h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid {TEAL};padding-bottom:.7rem;">RealEstate Analytics<br>Sales &amp; Profitability Analysis</h1>
  <p style="font-size:1.05rem;color:{MUTED};max-width:78ch;">A 48-step SQL analytics engagement covering listings, pricing, agents, neighborhoods, costs, profitability, and reconciliation on closed sales from RealEstateAnalytics.</p>
  <table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;">
    <tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr>
    <tr><td>Date</td><td>{datetime.now().strftime('%Y-%m-%d')}</td></tr>
    <tr><td>Dataset</td><td>RealEstateAnalytics (SQL Server local export, synthetic/practice) — 8 tables / 3,103 rows</td></tr>
    <tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr>
    <tr><td>Scope</td><td>48 business questions across revenue, pricing, agents, DOM, costs, profit, and DQ controls.</td></tr>
  </table>
</header>
""")
    parts.append(f"""
<section>
<h2>Executive summary</h2>
<p>The RealEstateAnalytics portfolio (synthetic/practice) closed <strong>{sales:,} sales</strong> from <strong>{listings:,} listings</strong>, generating <strong>{money(rev)}</strong> revenue and <strong>{money(gp)}</strong> gross profit (<strong>{pc(margin)}</strong> margin). Average sale price is <strong>{money(avg_price)}</strong>, average DOM is <strong>{avg_dom:.1f} days</strong>, and average sale-to-list is <strong>{pc(avg_s2l)}</strong>.</p>
<div class="kpi-grid">
  <div class="kpi"><span class="label">Closed-sale revenue</span><span class="value">{money(rev)}</span></div>
  <div class="kpi"><span class="label">Gross profit</span><span class="value">{money(gp)}</span></div>
  <div class="kpi"><span class="label">Gross margin</span><span class="value">{pc(margin)}</span></div>
  <div class="kpi"><span class="label">Closed sales</span><span class="value">{sales:,}</span></div>
  <div class="kpi"><span class="label">Listings (all statuses)</span><span class="value">{listings:,}</span></div>
  <div class="kpi"><span class="label">Avg sale price</span><span class="value">{money(avg_price)}</span></div>
  <div class="kpi"><span class="label">Avg days on market</span><span class="value">{avg_dom:.1f} days</span></div>
  <div class="kpi"><span class="label">DQ issues</span><span class="value">{dq}</span></div>
</div>
<p><strong>Key findings.</strong> Top city is <strong>{esc(str(top_city))}</strong>; top neighborhood is <strong>{esc(str(top_n))}</strong>; top agent is <strong>{esc(str(top_agent))}</strong>. There are <strong>{active:,}</strong> active and <strong>{withdrawn:,}</strong> withdrawn listings, with <strong>{stale:,}</strong> stale active listings (90+ days).</p>
<p><strong>Recommendations.</strong> (1) Protect top-performing locations and agents with repeatable playbooks. (2) Reprice stale inventory and manage withdrawal causes. (3) Review high cost-rate deals to protect margin. (4) Keep DQ/reconciliation gates in every refresh.</p>
</section>
""")
    parts.append(f"""
<section class="pagebreak">
<h2>1. Problem statement</h2>
<p>The real-estate business needs one reconciled view of listing pipeline, sales performance, pricing, agent effectiveness, and deal profitability. Raw operational tables make it easy to overstate performance or miss margin leakage.</p>
<ol>
<li><strong>Pipeline vs closed-sales confusion.</strong> Listings, sales, and withdrawn deals must be separated for truthful KPIs.</li>
<li><strong>Margin blind spots.</strong> Revenue alone hides transaction-cost and allocated-expense drag.</li>
<li><strong>Uneven performance.</strong> Agent/location/property outcomes vary and require ranked, evidence-based action.</li>
</ol>
<h3>Objectives</h3>
<ul>
<li>Establish reconciled closed-sale revenue, gross profit, and margin KPIs.</li>
<li>Rank cities/neighborhoods/property types/agents by value and efficiency.</li>
<li>Measure DOM, sale-to-list, stale inventory, and cost pressure.</li>
<li>Deliver a documented 48-step SQL audit with reproducible outputs.</li>
</ul>
</section>
""")
    parts.append(f"""
<section>
<h2>2. Data &amp; methodology</h2>
<p>Source tables were exported from local SQL Server <code>RealEstateAnalytics</code> into CSVs. The Python pipeline computes KPIs, runs 48 business-question outputs, builds charts, and assembles this report.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead>
<tbody>
<tr><td>DimDate</td><td>One row per date</td><td>731</td><td>DateKey, FullDate, Month, Year</td></tr>
<tr><td>DimLocation</td><td>One row per location</td><td>12</td><td>LocationID, City, Neighborhood</td></tr>
<tr><td>DimAgent</td><td>One row per agent</td><td>20</td><td>AgentID, AgentName</td></tr>
<tr><td>DimProperty</td><td>One row per property</td><td>250</td><td>PropertyID, PropertyType, LocationID</td></tr>
<tr><td>FactListing</td><td>One row per listing</td><td>600</td><td>ListingID, PropertyID, AgentID, ListPrice, Status</td></tr>
<tr><td>FactSale</td><td>One row per closed sale</td><td>360</td><td>SaleID, ListingID, SalePrice, CloseDate</td></tr>
<tr><td>FactExpense</td><td>One row per property expense</td><td>750</td><td>ExpenseID, PropertyID, ExpenseAmount</td></tr>
<tr><td>FactTransactionCost</td><td>One row per sale cost line</td><td>1,440</td><td>SaleID, CostType, CostAmount</td></tr>
</tbody></table></div>
<p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight. Profit uses <code>SalePrice - TransactionCosts - AllocatedPropertyExpense</code>.</p>
</section>
""")
    parts.append(f"""
<section>
<h2>3. Data quality &amp; cleaning decisions</h2>
<p>The pipeline includes DQ checks and control totals. The current refresh recorded <strong>{dq}</strong> DQ issues.</p>
<ul>
<li>Validated row counts and key fields per exported table.</li>
<li>Checked duplicate/orphan risks in fact-to-dimension relationships.</li>
<li>Confirmed profit reconciliation inputs (sale price, transaction costs, allocated expenses).</li>
<li>Kept status logic explicit (closed sales vs active/withdrawn listings).</li>
</ul>
</section>
""")
    parts.append(f"""
<section>
<h2>4. Reconciliation &amp; benchmark notes</h2>
<p>Headline KPIs reconcile to the exported result/summary outputs. Profit is computed consistently from sale price minus transaction costs and allocated property expense.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Control</th><th>Rule</th></tr></thead>
<tbody>
<tr><td>Revenue</td><td>Closed-sale revenue from FactSale / summary</td></tr>
<tr><td>Gross profit</td><td>SalePrice - TransactionCosts - AllocatedPropertyExpense</td></tr>
<tr><td>Margin</td><td>Gross profit / revenue</td></tr>
<tr><td>Status logic</td><td>Closed sales drive financial KPIs; active/withdrawn tracked separately</td></tr>
</tbody></table></div>
</section>
""")
    parts.append('<section class="pagebreak"><h2>5. The 48-step analysis</h2>')
    parts.append('<p>Each step below states the business question, provides the exact SQL, shows the result table and any chart, and closes with the interpretation.</p>')
    parts.append('<div class="toc">')
    for step in range(1,49):
        title,question,why,action = STEP_META[step]
        parts.append(f'<div><a href="#step{step}">{step}. {esc(question)}</a></div>')
    parts.append('</div></section>')
    parts.append('<section>')
    for step in range(1,49):
        if step in GROUPS:
            parts.append(f'<div class="group-head"><h2>{esc(GROUPS[step])}</h2></div>')
        title,question,why,action = STEP_META[step]
        df=load(step)
        sql=SQL_STEPS.get(step,'-- SQL step not found in sql scripts.')
        parts.append(step_card(step,title,question,why,action,df,sql))
    parts.append('</section>')
    parts.append("""
<section class="pagebreak">
<h2>6. Dashboards</h2>
<ul>
<li><strong>DASHBOARD.html</strong> — interactive Plotly dashboard for management review.</li>
<li><strong>DASHBOARD.xlsx</strong> — Excel dashboard workbook.</li>
<li><strong>outputs/charts/</strong> — static chart images used in report steps.</li>
<li><strong>outputs/results/</strong> — per-step CSV evidence.</li>
</ul>
</section>
""")
    parts.append(f"""
<section>
<h2>7. Conclusions &amp; recommendations</h2>
<ul>
<li><strong>Protect margin leaders.</strong> Focus on top city/neighborhood/property-type combinations and audit high cost-rate deals.</li>
<li><strong>Manage inventory age.</strong> Reprice/refresh stale active listings and reduce withdrawal drivers.</li>
<li><strong>Coach by evidence.</strong> Use agent profit + DOM + sale-to-list scorecards together, not volume alone.</li>
<li><strong>Plan seasonally.</strong> Align acquisition and closing capacity to seasonal/monthly peaks and rolling trend.</li>
<li><strong>Keep DQ gates.</strong> Keep reconciliation and DQ checks in the refresh pipeline before publishing.</li>
</ul>
</section>
""")
    parts.append("""
<section>
<h2>Appendix A — Reproducibility</h2>
<ul>
<li>SQL: <code>sql/01_kpi_and_trends.sql</code>, <code>sql/02_advanced_analytics.sql</code></li>
<li>Pipeline: <code>analysis/realestate_pipeline.py</code></li>
<li>Report builder: <code>analysis/build_report.py</code></li>
<li>Dashboard builder: <code>analysis/build_dashboard.py</code></li>
</ul>
</section>
""")
    parts.append('<footer style="margin-top:3rem;color:' + MUTED + ';font-size:.8rem;border-top:1px solid #e3ded3;padding-top:1rem;">Built by Nnabo Ikechukwu. Synthetic/practice dataset; figures demonstrate method, not real real-estate operations.</footer>')
    parts.append('</main></body></html>')
    return "\n".join(parts)

def main():
    html=build()
    out=ROOT/'REPORT.html'
    out.write_text(html,encoding='utf-8')
    print('report', out)

if __name__=='__main__':
    main()
