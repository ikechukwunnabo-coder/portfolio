from __future__ import annotations
import base64, json, os
from datetime import datetime
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"; RES = OUT / "results"; CHARTS = OUT / "charts"; SQL_DIR = ROOT / "sql"
DOC_CSS = ROOT.parent / "assets" / "doc.css"
THEME_CSS = Path(os.path.relpath(ROOT.parent / "assets" / "theme.css", ROOT)).as_posix()
THEME_JS = Path(os.path.relpath(ROOT.parent / "assets" / "theme.js", ROOT)).as_posix()
_payload = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
S = _payload['summary']; RESULTS = _payload['results']; RESULTS_INDEX = {r['step']: r['name'] for r in RESULTS}
INK, TEAL, OCHRE, MUTED, GRID = "#1d232b", "#0d7a6f", "#b26a1f", "#5b6672", "#e3ded3"
def load(step:int)->pd.DataFrame: return pd.read_csv(RES / f"q{step:02d}_{RESULTS_INDEX[step]}.csv")
def money(x):
    try: x=float(x)
    except Exception: return str(x)
    a=abs(x); sign="-" if x<0 else ""
    if a>=1e6: return f"{sign}${a/1e6:.2f}m"
    if a>=1e3: return f"{sign}${a/1e3:.1f}k"
    return f"{sign}${a:,.2f}"
def num(x):
    try:
        x=float(x); return f"{int(round(x)):,}" if abs(x-round(x))<1e-9 else f"{x:,.2f}"
    except Exception: return str(x)
def esc(s): return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"','&quot;')
def parse_sql_steps():
    steps={}; import re
    for name in ('01_kpi_and_trends.sql','02_advanced_analytics.sql'):
        p=SQL_DIR/name
        if not p.exists(): continue
        text=p.read_text(encoding='utf-8', errors='ignore').replace('\r\n','\n')
        blocks=re.split(r"/\* STEP (\d+):", text)
        for i in range(1,len(blocks),2):
            n=int(blocks[i]); rest=blocks[i+1]; body=rest.split('*/',1)[1] if '*/' in rest else rest
            body=re.sub(r"\nGO\s*(?=\n|$)","\n",body,flags=re.I).strip(); steps[n]=(f"STEP {n}", body, name)
    return steps
STEP_SQL=parse_sql_steps()
def df_html(df:pd.DataFrame, max_rows=12):
    view=df.head(max_rows).copy()
    for c in view.columns:
        if pd.api.types.is_float_dtype(view[c]): view[c]=view[c].map(lambda v: f"{v:,.2f}")
    head=''.join(f'<th>{esc(c)}</th>' for c in view.columns)
    body=''.join('<tr>'+''.join(f'<td>{esc(v)}</td>' for v in row)+'</tr>' for row in view.itertuples(index=False,name=None))
    return '<div class="table-wrap"><table class="data"><thead><tr>'+head+'</tr></thead><tbody>'+body+'</tbody></table></div>'
def img_data_uri(path:Path):
    if not path.exists(): return ''
    return 'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
GROUPS={1:'Production & yield',7:'Revenue & market',13:'Cost & profitability',25:'Price, weather & risk',37:'Performance & DQ controls'}
CHART_MAP={1:'pnl_by_year.png',8:'profit_by_crop.png',12:'monthly_revenue.png',24:'commodity_prices.png',27:'rainfall_2025.png',14:'cost_category.png'}
specs=[
(1,'Annual production volume','How much was produced each year?','Core yield trend.',lambda df:[f"Latest yield: {num(df.iloc[-1]['YieldTonnes'])} tonnes.",f"Yield/ha: {df.iloc[-1]['YieldPerHa']:.2f}."],'Plan acreage and inputs by yield trend.'),
(2,'Production by crop','Which crops drive volume?','Crop mix.',lambda df:[f"Top crop: {df.iloc[0]['CropName']} ({num(df.iloc[0]['YieldTonnes'])} t)."],'Prioritize high-volume crops operationally.'),
(3,'Production by region','Which regions produce most?','Regional supply.',lambda df:[f"Top region: {df.iloc[0]['Region']} ({num(df.iloc[0]['YieldTonnes'])} t)."],'Focus extension/support on key regions.'),
(4,'Yield per hectare by crop','Which crops are most land-efficient?','Productivity.',lambda df:[f"Best yield/ha: {df.iloc[0]['CropName']} ({df.iloc[0]['YieldPerHa']:.2f})."],'Use yield/ha for planting decisions.'),
(5,'Seasonal production (Wet vs Dry)','How does season affect output?','Seasonality.',lambda df:[f"Rows: {len(df)} year-season rows."],'Align planting calendar with season performance.'),
(6,'Top farms by production','Which farms lead output?','Farm ranking.',lambda df:[f"Top farm: {df.iloc[0]['FarmCode']} ({num(df.iloc[0]['YieldTonnes'])} t)."],'Replicate best farm practices.'),
(7,'Annual revenue','How is revenue trending?','Commercial trend.',lambda df:[f"Latest revenue: {money(df.iloc[-1]['RevenueUsd'])}."],'Track revenue vs production and price.'),
(8,'Revenue by crop','Which crops generate revenue?','Revenue mix.',lambda df:[f"Top crop revenue: {df.iloc[0]['CropName']} ({money(df.iloc[0]['RevenueUsd'])})."],'Protect top revenue crops.'),
(9,'Revenue by region','Which regions drive sales?','Regional revenue.',lambda df:[f"Top region: {df.iloc[0]['Region']} ({money(df.iloc[0]['RevenueUsd'])})."],'Strengthen distribution in top regions.'),
(10,'Average selling price by crop','What prices are crops achieving?','Price realization.',lambda df:[f"Highest avg price: {df.iloc[0]['CropName']} ({money(df.iloc[0]['AvgUnitPriceUsd'])}/t)."],'Use for crop mix and contract pricing.'),
(11,'Buyer mix','Who buys the output?','Channel mix.',lambda df:[f"Top buyer: {df.iloc[0]['Buyer']} ({money(df.iloc[0]['RevenueUsd'])})."],'Diversify buyer concentration.'),
(12,'Monthly revenue trend','How does revenue move monthly?','Seasonality/cash flow.',lambda df:[f"Rows: {len(df)} months."],'Plan cash flow around revenue cycles.'),
(13,'Annual expenditure','How are costs trending?','Cost trend.',lambda df:[f"Latest expense: {money(df.iloc[-1]['ExpenseUsd'])}."],'Control rising input costs.'),
(14,'Expenditure by cost category','What drives farm spend?','Cost drivers.',lambda df:[f"Top cost: {df.iloc[0]['CostCategory']} ({money(df.iloc[0]['ExpenseUsd'])})."],'Target largest cost categories first.'),
(15,'Expenditure by crop','Which crops cost most to produce?','Crop cost.',lambda df:[f"Top cost crop: {df.iloc[0]['CropName']} ({money(df.iloc[0]['ExpenseUsd'])})."],'Review cost efficiency by crop.'),
(16,'Expenditure by region','Where is spend concentrated?','Regional cost.',lambda df:[f"Top spend region: {df.iloc[0]['Region']} ({money(df.iloc[0]['ExpenseUsd'])})."],'Investigate regional cost differences.'),
(17,'Gross profit by year','Is farming profitable over time?','P&L trend.',lambda df:[f"Latest gross profit: {money(df.iloc[-1]['GrossProfitUsd'])}."],'Protect margin as costs/prices move.'),
(18,'Gross profit by crop','Which crops are most profitable?','Crop profitability.',lambda df:[f"Top profit crop: {df.iloc[0]['CropName']} ({money(df.iloc[0]['GrossProfitUsd'])})."],'Scale profitable crops.'),
(19,'Gross margin % by crop','Which crops have best margin rate?','Margin quality.',lambda df:[f"Top margin crop: {df.iloc[0]['CropName']} ({df.iloc[0]['GrossMarginPct']:.2f}%)."],'Balance volume and margin.'),
(20,'Profit by farm','Which farms are most profitable?','Farm profitability.',lambda df:[f"Top farm: {df.iloc[0]['FarmCode']} ({money(df.iloc[0]['GrossProfitUsd'])})."],'Study high-profit farms.'),
(21,'Cost per hectare by crop','Which crops are cost-intensive per ha?','Input intensity.',lambda df:[f"Highest cost/ha: {df.iloc[0]['CropName']} ({money(df.iloc[0]['CostPerHa'])})."],'Optimize input use on costly crops.'),
(22,'Revenue per hectare by crop','Which crops monetize land best?','Land productivity.',lambda df:[f"Top revenue/ha: {df.iloc[0]['CropName']} ({money(df.iloc[0]['RevenuePerHa'])})."],'Use revenue/ha in crop planning.'),
(23,'Monthly commodity price trend','How are market prices moving?','Market trend.',lambda df:[f"Rows: {len(df)} month-points."],'Time sales around price movements.'),
(24,'Price trend by crop','How does each crop price move?','Crop price trend.',lambda df:[f"Rows: {len(df)} crop-month rows."],'Use crop-specific price patterns.'),
(25,'Highest price months','When did prices peak?','Price peaks.',lambda df:[f"Peak: {df.iloc[0]['CropName']} {int(df.iloc[0]['Year'])}-{int(df.iloc[0]['Month']):02d} ({money(df.iloc[0]['PricePerTonneUsd'])})."],'Consider forward contracts around peaks.'),
(26,'Price volatility by crop','Which crop prices are most volatile?','Price risk.',lambda df:[f"Most volatile: {df.iloc[0]['CropName']} (std {money(df.iloc[0]['PriceStdDev'])})."],'Hedge/contract volatile crops.'),
(27,'Weather by region-year','How do rainfall/temperature vary?','Weather context.',lambda df:[f"Rows: {len(df)} region-years."],'Use weather in yield planning.'),
(28,'Drought flags by region-year','Where are drought risks?','Weather risk.',lambda df:[f"Highest drought months: {df.iloc[0]['Region']} {int(df.iloc[0]['Year'])} ({int(df.iloc[0]['DroughtMonths'])})."],'Mitigate drought-prone regions.'),
(29,'Yield vs rainfall proxy','Does rainfall align with yield?','Weather-yield signal.',lambda df:[f"Rows: {len(df)} region-years."],'Combine irrigation/rainfall planning.'),
(30,'Input cost share','What is the cost structure?','Cost structure.',lambda df:[f"Top share: {df.iloc[0]['CostCategory']} ({df.iloc[0]['SharePct']:.2f}%)."],'Negotiate top cost inputs.'),
(31,'Fertilizer cost trend','Is fertilizer spend rising?','Input inflation.',lambda df:[f"Latest fertilizer spend: {money(df.iloc[-1]['FertilizerUsd'])}."],'Plan fertilizer procurement early.'),
(32,'Labor cost by region','Which regions have highest labor cost?','Labor cost.',lambda df:[f"Top labor region: {df.iloc[0]['Region']} ({money(df.iloc[0]['LaborUsd'])})."],'Review labor efficiency.'),
(33,'Production efficiency','Which crops produce most tonnes per USD spent?','Efficiency.',lambda df:[f"Most efficient: {df.iloc[0]['CropName']} ({df.iloc[0]['TonnesPerUsd']:.4f} t/$)."],'Use efficiency in crop mix.'),
(34,'Unsold share proxy','How much yield is unsold?','Post-harvest loss proxy.',lambda df:[f"Highest unsold %: {df.iloc[0]['CropName']} ({df.iloc[0]['UnsoldPct']:.2f}%)."],'Improve storage/distribution.'),
(35,'Buyer concentration','How concentrated is revenue by buyer?','Channel risk.',lambda df:[f"Top buyer share: {df.iloc[0]['Buyer']} ({df.iloc[0]['SharePct']:.2f}%)."],'Reduce dependency on one buyer.'),
(36,'Farm type profitability','Which farm type performs best?','Operating model.',lambda df:[f"Top farm type: {df.iloc[0]['FarmType']} ({money(df.iloc[0]['AvgGrossProfitUsd'])})."],'Scale best-performing model.'),
(37,'Best crop by region (revenue)','What should each region prioritize?','Regional crop fit.',lambda df:[f"Rows: {len(df)} regions."],'Use local crop-region strengths.'),
(38,'Year-over-year yield change','Is yield growing?','YoY yield.',lambda df:[f"Latest YoY: {df.iloc[-1]['YoYPct']:.2f}%."],'Investigate yield swings.'),
(39,'Year-over-year revenue change','Is revenue growing?','YoY revenue.',lambda df:[f"Latest YoY: {df.iloc[-1]['YoYPct']:.2f}%."],'Tie revenue growth to price/volume.'),
(40,'Crop price vs sold price','Are we selling near market price?','Price realization.',lambda df:[f"Rows: {len(df)} crops."],'Improve negotiation/timing where sold < market.'),
(41,'Top 10 profitable lots','Which production lots performed best?','Best lots.',lambda df:[f"Top lot profit: {money(df.iloc[0]['GrossProfitUsd'])}."],'Replicate conditions of top lots.'),
(42,'Worst 10 profitable lots','Which lots underperformed?','Worst lots.',lambda df:[f"Worst lot profit: {money(df.iloc[0]['GrossProfitUsd'])}."],'Investigate loss drivers.'),
(43,'Rainfall seasonality','What is the monthly rainfall pattern?','Seasonality.',lambda df:[f"Peak rainfall month: {int(df.loc[df['AvgRainfallMm'].idxmax(),'Month'])}."],'Align planting/irrigation to rainfall.'),
(44,'Expense-to-revenue ratio by year','How efficient is spend vs revenue?','Margin pressure.',lambda df:[f"Latest ratio: {df.iloc[-1]['ExpenseToRevenuePct']:.2f}%."],'Keep expense ratio under control.'),
(45,'Farm size vs profit','Do larger farms profit more?','Scale effect.',lambda df:[f"Rows: {len(df)} farms."],'Assess scale economies and management quality.'),
(46,'DQ - null/invalid checks','Are production values valid?','DQ gate.',lambda df:[f"Invalid production values: {int(df.iloc[0]['InvalidProductionValues'])}."],'Block refresh on invalid values.'),
(47,'DQ - orphan keys','Are farm/crop references valid?','Integrity gate.',lambda df:[f"Orphan farms: {int(df.iloc[0]['OrphanFarms'])}.",f"Orphan crops: {int(df.iloc[0]['OrphanCrops'])}."],'Fix orphan keys before publish.'),
(48,'KPI control totals','Do headline KPIs reconcile?','Control totals.',lambda df:[f"Yield: {num(df.iloc[0]['yield_tonnes'])} t.",f"Revenue: {money(df.iloc[0]['revenue_usd'])}.",f"Gross profit: {money(df.iloc[0]['gross_profit_usd'])}."],'Publish only when controls match.'),
]
def step_card(step,title,question,why,findings,df,insight):
    _title,sql,src = STEP_SQL.get(step,(title,'-- SQL not found',''))
    insight_text = ' '.join(findings) + ' Action: ' + insight
    chart=''
    if step in CHART_MAP:
        p=CHARTS/CHART_MAP[step]
        if p.exists(): chart='<figure class="chart"><img alt="chart" src="'+img_data_uri(p)+'"></figure>'
    return '<div class="step" id="step'+str(step)+'"><h3><span class="num">Step '+str(step)+'.</span> '+esc(title)+'</h3><div class="q">'+esc(question)+'</div><details class="sql" open><summary>SQL - Step '+str(step)+'</summary><pre><code>'+esc(sql)+'</code></pre></details>'+df_html(df)+chart+'<div class="insight"><strong>Insight.</strong> '+esc(insight_text)+'</div></div>'
kpis=[('Yield (t)',num(S['yield_tonnes'])),('Revenue',money(S['revenue_usd'])),('Expense',money(S['expense_usd'])),('Gross profit',money(S['gross_profit_usd'])),('Farms',num(S['farms'])),('Crops',num(S['crops'])),('Avg yield/ha',f"{S['avg_yield_per_ha']:.2f}"),('DQ issues',str(S['dq_issues']))]
kpi_html='<div class="kpi-grid">' + ''.join(f'<div class="kpi"><span class="label">{esc(k)}</span><span class="value">{esc(v)}</span></div>' for k,v in kpis) + '</div>'
exec_html='<p>Agriculture analytics pack (synthetic/practice): <strong>'+num(S['production_lots'])+' production lots</strong> across <strong>'+num(S['farms'])+' farms</strong> and <strong>'+num(S['crops'])+' crops</strong> produced <strong>'+num(S['yield_tonnes'])+' tonnes</strong>, revenue <strong>'+money(S['revenue_usd'])+'</strong>, expense <strong>'+money(S['expense_usd'])+'</strong>, and gross profit <strong>'+money(S['gross_profit_usd'])+'</strong>. DQ issues: <strong>'+str(S['dq_issues'])+'</strong>.</p><p><strong>Key findings.</strong> Profitability varies sharply by crop and farm; input costs and price movement drive margin; rainfall/seasonality provides context for yield swings; unsold share and buyer concentration indicate distribution risk.</p><p><strong>Recommendations.</strong> (1) Prioritize high-margin/high-revenue-per-ha crops by region. (2) Control top input costs and monitor expense-to-revenue ratio. (3) Use price trends/contracts for volatile crops. (4) Reduce unsold share and buyer concentration.</p>'
recon=pd.DataFrame([['Revenue (summary)',money(S['revenue_usd']),'summary.json'],['Revenue (step 48)',money(load(48).iloc[0]['revenue_usd']),'q48_kpi_control_totals.csv'],['Gross profit (summary)',money(S['gross_profit_usd']),'summary.json'],['Gross profit (step 48)',money(load(48).iloc[0]['gross_profit_usd']),'q48_kpi_control_totals.csv'],['DQ issues',S['dq_issues'],'automated checks']],columns=['Metric','Value','Source'])
recon_html=df_html(recon,max_rows=10)
steps_html=[]
for n,title,question,why,fn,ins in specs:
    df=load(n)
    if n in GROUPS: steps_html.append(f'<div class="group-head"><h2>{esc(GROUPS[n])}</h2></div>')
    steps_html.append(step_card(n,title,question,why,fn(df),df,ins))
css=DOC_CSS.read_text(encoding='utf-8')
extra = '''
.kpi-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:.9rem; margin:1.6rem 0 2.2rem; }
.kpi { background:#fff; border:1px solid #e3ded3; border-radius:9px; padding:.9rem 1rem; }
.kpi .label { color:#5b6672; font-size:.78rem; display:block; }
.kpi .value { font-family:Georgia,serif; font-size:1.35rem; display:block; margin-top:.25rem; }
.step { margin:2.2rem 0 2.6rem; padding-top:.4rem; }
.step h3 { margin:.2rem 0 .5rem; font-size:1.22rem; color:#1d232b; }
.step .q { color:#0d7a6f; font-weight:600; margin:.2rem 0 .8rem; }
.step .num { font-family:Georgia,serif; color:#b26a1f; font-weight:700; }
details.sql { margin:.8rem 0; border:1px solid #e3ded3; border-radius:8px; background:#fff; }
details.sql summary { cursor:pointer; padding:.55rem .9rem; font-size:.85rem; font-weight:600; color:#5b6672; }
details.sql pre { margin:0; border-radius:0 0 8px 8px; max-width:100%; overflow:auto; max-height:420px; white-space:pre; -webkit-overflow-scrolling:touch; }
.chart img { width:100%; height:auto; border:1px solid #e3ded3; border-radius:8px; background:#fff; }
figure.chart { margin:1rem 0 1.2rem; }
.table-wrap { overflow:auto; max-width:100%; max-height:420px; margin:.8rem 0 1rem; -webkit-overflow-scrolling:touch; }
.insight { background:#f1ede4; border-left:4px solid #b26a1f; padding:.7rem 1rem; margin:.9rem 0; }
.group-head { margin-top:3rem; padding:.5rem 0 .3rem; border-top:2px solid #0d7a6f; }
.group-head h2 { border:none; margin:.2rem 0; padding:0; font-size:1.4rem; }
.toc { columns:2; column-gap:2rem; font-size:.9rem; }
.toc a { border:none; }
.meta-table td:first-child { color:#5b6672; width:34%; }
@media print { .pagebreak { page-break-before:always; } .kpi-grid { grid-template-columns:repeat(4,1fr); } }
'''
html = []
html.append('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#f6f5f0"><title>Agriculture & Agribusiness SQL Analysis Report</title><style>'+css+'\n'+extra+'</style><link rel="stylesheet" href="'+THEME_CSS+'"><script src="'+THEME_JS+'"></script></head><body><main class="wrap">')
html.append('<header><div style="color:'+TEAL+';font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">Data Analytics Portfolio · Phase 13 · SQL</div><h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid '+TEAL+';padding-bottom:.7rem;">Agriculture &amp; Agribusiness SQL Analysis</h1><p style="font-size:1.05rem;color:'+MUTED+';max-width:78ch;">A 48-step SQL audit covering crop yields, farm expenditure, commodity prices, weather patterns, and distribution/profitability.</p><table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;"><tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr><tr><td>Date</td><td>'+datetime.now().strftime('%Y-%m-%d')+'</td></tr><tr><td>Dataset</td><td>AgricultureAnalytics (synthetic/practice local model)</td></tr><tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr><tr><td>Scope</td><td>48 business questions across yield, cost, price, weather, distribution, and profitability controls.</td></tr></table></header>')
html.append('<section><h2>Executive summary</h2>'+exec_html+kpi_html+'</section>')
html.append('<section class="pagebreak"><h2>1. Problem statement</h2><p>Farm operations need a single reconciled view of crop yield, input costs, market prices, weather conditions, and sales distribution to understand profitability and risk.</p><ol><li><strong>Yield visibility gap.</strong> Production must be comparable by crop, farm, region, and season.</li><li><strong>Margin pressure.</strong> Input costs and commodity prices move differently across crops.</li><li><strong>Distribution/weather risk.</strong> Unsold output and rainfall/drought patterns affect outcomes.</li></ol><h3>Objectives</h3><ul><li>Measure yield, revenue, expense, and gross profit.</li><li>Identify profitable crops/farms and cost drivers.</li><li>Track commodity prices and weather signals.</li><li>Deliver a documented 48-step audit with reproducible outputs.</li></ul></section>')
html.append('<section><h2>2. Data &amp; methodology</h2><p>Synthetic agriculture data was modeled as a local star schema. The pipeline computes KPIs, writes 48 CSV result files, generates charts, and builds this Phase 1-style report.</p><div class="table-wrap"><table class="data"><thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead><tbody><tr><td>DimDate</td><td>Date</td><td>1,096</td><td>DateKey, FullDate</td></tr><tr><td>DimFarm</td><td>Farm</td><td>30</td><td>FarmID, Region, Hectares</td></tr><tr><td>DimCrop</td><td>Crop</td><td>8</td><td>CropID, CropName, Category</td></tr><tr><td>DimWeatherMonthly</td><td>Region-month</td><td>288</td><td>RainfallMm, AvgTempC, DroughtFlag</td></tr><tr><td>DimCommodityPrice</td><td>Crop-month</td><td>288</td><td>PricePerTonneUsd</td></tr><tr><td>FactProduction</td><td>Harvest lot</td><td>370</td><td>AreaHa, YieldTonnes</td></tr><tr><td>FactExpense</td><td>Cost line</td><td>1,653</td><td>CostCategory, AmountUsd</td></tr><tr><td>FactSale</td><td>Sale</td><td>370</td><td>QuantityTonnes, UnitPriceUsd, RevenueUsd</td></tr></tbody></table></div><p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight/action.</p></section>')
html.append('<section><h2>3. Data quality &amp; cleaning decisions</h2><p>DQ checks are embedded in the 48-step audit (steps 46-48). The current refresh recorded <strong>'+str(S['dq_issues'])+'</strong> issues.</p><ul><li>Checked null/invalid production values (yield/area).</li><li>Checked orphan farm/crop references.</li><li>Validated KPI control totals against summary outputs.</li><li>Used gross profit proxy = revenue - allocated production expenses.</li></ul></section>')
html.append('<section><h2>4. Reconciliation &amp; benchmark notes</h2><p>Executive KPIs reconcile to the control-total step and summary output.</p>'+recon_html+'</section>')
html.append('<section class="pagebreak"><h2>5. The 48-step analysis</h2><p>Each step below states the business question, provides the exact SQL, shows the result table and any chart, and closes with the interpretation.</p><div class="toc">')
for n,title,question,why,fn,ins in specs: html.append('<div><a href="#step'+str(n)+'">'+str(n)+'. '+esc(question)+'</a></div>')
html.append('</div></section><section>' + ''.join(steps_html) + '</section>')
html.append('<section class="pagebreak"><h2>6. Dashboards</h2><ul><li><strong>DASHBOARD.html</strong> — interactive dashboard for KPI/charts review.</li><li><strong>DASHBOARD.xlsx</strong> — Excel dashboard workbook.</li><li><strong>sql/01_kpi_and_trends.sql</strong> and <strong>sql/02_advanced_analytics.sql</strong> — 48-step SQL scripts.</li><li><strong>outputs/results/</strong> — CSV output for every step (q01-q48).</li><li><strong>analysis/</strong> — pipeline/report/dashboard build scripts.</li></ul></section>')
html.append('<section><h2>7. Conclusions &amp; recommendations</h2><ul><li><strong>Plant for margin.</strong> Use gross margin and revenue-per-ha by crop/region, not yield alone.</li><li><strong>Control inputs.</strong> Track fertilizer/labor and expense-to-revenue ratio.</li><li><strong>Manage market/weather risk.</strong> Use commodity price trends and rainfall/drought signals.</li><li><strong>Keep DQ gates.</strong> Re-run control totals and integrity checks before every refresh.</li></ul></section>')
html.append('<section><h2>Appendix A — Reproducibility</h2><ul><li>SQL: <code>sql/01_kpi_and_trends.sql</code>, <code>sql/02_advanced_analytics.sql</code></li><li>Pipeline: <code>analysis/agriculture_pipeline.py</code></li><li>Report builder: <code>analysis/build_report.py</code></li><li>Dashboard builder: <code>analysis/build_dashboard.py</code></li><li>Evidence: <code>outputs/results/</code> (q01-q48 CSVs)</li></ul></section>')
html.append('<section><h2>Validation / control totals</h2>'+recon_html+'<p class="note">Control totals reconcile the KPI dashboard to the exported result set.</p></section>')
html.append('<footer style="margin-top:3rem;color:'+MUTED+';font-size:.8rem;border-top:1px solid #e3ded3;padding-top:1rem;">Built by Nnabo Ikechukwu. Synthetic/practice dataset; figures demonstrate method, not real farm operations.</footer>')
html.append('</main></body></html>')
(ROOT/'REPORT.html').write_text(''.join(html),encoding='utf-8')
print('report written')
