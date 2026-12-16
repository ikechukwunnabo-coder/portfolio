from __future__ import annotations
import base64, json, os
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
_payload = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
SUMMARY = _payload['summary']
RESULTS = _payload['results']
RESULTS_INDEX = {r['step']: r['name'] for r in RESULTS}
INK, TEAL, OCHRE, MUTED, PAPER, GRID = "#1d232b", "#0d7a6f", "#b26a1f", "#5b6672", "#faf8f4", "#e3ded3"
S = SUMMARY

def load(step:int)->pd.DataFrame: return pd.read_csv(RES / f"q{step:02d}_{RESULTS_INDEX[step]}.csv")
def money(x):
    try: x=float(x)
    except Exception: return str(x)
    a=abs(x); sign="-" if x<0 else ""
    if a>=1e9: return f"{sign}${a/1e9:.2f}bn"
    if a>=1e6: return f"{sign}${a/1e6:.2f}m"
    if a>=1e3: return f"{sign}${a/1e3:.1f}k"
    return f"{sign}${a:,.2f}"
def num(x):
    try:
        x=float(x)
        if abs(x-round(x))<1e-9: return f"{int(round(x)):,}"
        return f"{x:,.2f}"
    except Exception: return str(x)
def esc(s): return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"','&quot;')

def parse_sql_steps():
    steps={}
    for name in ('01_kpi_and_trends.sql','02_advanced_analytics.sql'):
        p=SQL_DIR/name
        if not p.exists(): continue
        text=p.read_text(encoding='utf-8', errors='ignore').replace('\r\n','\n')
        import re
        blocks=re.split(r"/\* STEP (\d+):", text)
        if len(blocks)<2: continue
        for i in range(1,len(blocks),2):
            n=int(blocks[i]); rest=blocks[i+1]
            body=rest.split('*/',1)[1] if '*/' in rest else rest
            body=re.sub(r"\nGO\s*(?=\n|$)","\n",body,flags=re.I).strip()
            steps[n]=(f"STEP {n}", body, name)
    return steps
STEP_SQL=parse_sql_steps()

def df_html(df:pd.DataFrame, max_rows=12):
    view=df.head(max_rows).copy()
    for c in view.columns:
        if pd.api.types.is_float_dtype(view[c]): view[c]=view[c].map(lambda v: f"{v:,.2f}")
    head=''.join(f'<th>{esc(c)}</th>' for c in view.columns)
    body=''.join('<tr>'+''.join(f'<td>{esc(v)}</td>' for v in row)+'</tr>' for row in view.itertuples(index=False,name=None))
    return f'<div class="table-wrap"><table class="data"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def img_data_uri(path:Path):
    if not path.exists(): return ''
    b64=base64.b64encode(path.read_bytes()).decode('ascii')
    return f'data:image/png;base64,{b64}'

GROUPS = {1:'Delivery performance & trend',9:'Routes & fleet efficiency',17:'Drivers & customers',25:'Warehouse operations',33:'Cost, margin & utilization',41:'Data quality & controls'}
CHART_MAP = {1:'monthly_revenue_deliveries.png',2:'monthly_ontime.png',3:'monthly_costs.png',5:'revenue_by_warehouse.png',6:'ontime_by_warehouse.png',34:'worst_routes_margin.png'}

specs=[
(1,'Monthly delivery volume and revenue','How are deliveries and revenue trending month by month?','Tracks demand and revenue movement.',lambda df:[f"Rows: {len(df)} months.", f"Latest deliveries: {num(df.iloc[-1]['Deliveries'])}.", f"Peak revenue: {money(df['RevenueUsd'].max())}."],'Protect peak periods with capacity planning.'),
(2,'Monthly on-time rate','Is delivery reliability improving or slipping?','On-time rate is the core service KPI.',lambda df:[f"Latest on-time: {df.iloc[-1]['OnTimePct']:.2f}%.", f"Average on-time: {df['OnTimePct'].mean():.2f}%.", f"Worst month: {df.loc[df['OnTimePct'].idxmin(),'MonthName']} {int(df.loc[df['OnTimePct'].idxmin(),'Year'])}."],'Investigate worst on-time months by route/warehouse.'),
(3,'Monthly fuel and operating cost','How are fuel and operating costs moving?','Cost trend protects margin.',lambda df:[f"Latest total ops cost: {money(df.iloc[-1]['TotalOpsCostUsd'])}.", f"Peak fuel cost: {money(df['FuelCostUsd'].max())}."],'Tie cost spikes to distance, fuel, and maintenance drivers.'),
(4,'Delivery status mix','What share of deliveries are delivered/cancelled/returned?','Status mix shows service leakage.',lambda df:[f"Top status: {df.iloc[0]['DeliveryStatus']} ({num(df.iloc[0]['Deliveries'])}).", f"Statuses: {len(df)}."],'Reduce non-delivered statuses with root-cause tracking.'),
(5,'Revenue by warehouse','Which warehouses generate the most revenue?','Shows network concentration.',lambda df:[f"Top warehouse: {df.iloc[0]['WarehouseName']} ({money(df.iloc[0]['RevenueUsd'])})."],'Prioritize capacity/service at top revenue warehouses.'),
(6,'On-time rate by warehouse','Which warehouses have weakest on-time performance?','Localizes service issues.',lambda df:[f"Worst warehouse: {df.iloc[0]['WarehouseName']} ({df.iloc[0]['OnTimePct']:.2f}%)."],'Create improvement plan for lowest on-time warehouses.'),
(7,'Cost per delivery by warehouse','Which warehouses are most expensive per delivery?','Unit cost comparison.',lambda df:[f"Highest cost/delivery: {df.iloc[0]['WarehouseName']} ({money(df.iloc[0]['CostPerDeliveryUsd'])})."],'Benchmark high-cost warehouses against best performers.'),
(8,'Revenue by route','Which routes drive revenue?','Route value ranking.',lambda df:[f"Top route: {df.iloc[0]['RouteName']} ({money(df.iloc[0]['RevenueUsd'])})."],'Protect profitable high-volume routes.'),
(9,'Distance and fuel by route','Which routes consume most fuel/cost?','Route efficiency view.',lambda df:[f"Top fuel-cost route: {df.iloc[0]['RouteName']} ({money(df.iloc[0]['FuelCostUsd'])})."],'Review routing/fuel controls for top fuel routes.'),
(10,'Late deliveries by route','Which routes cause the most late deliveries?','Targets delay hotspots.',lambda df:[f"Worst route: {df.iloc[0]['RouteName']} ({int(df.iloc[0]['LateDeliveries'])} late)."],'Assign corrective actions to top late routes.'),
(11,'Fleet utilization by vehicle type','How is load moved across vehicle types?','Fleet mix/utilization.',lambda df:[f"Top type: {df.iloc[0]['VehicleType']} ({num(df.iloc[0]['Deliveries'])} deliveries)."],'Match vehicle type to route/distance profile.'),
(12,'Top vehicles by revenue','Which vehicles generate most revenue?','Asset performance.',lambda df:[f"Top vehicle: {df.iloc[0]['VehicleCode']} ({money(df.iloc[0]['RevenueUsd'])})."],'Replicate usage patterns of top vehicles.'),
(13,'Vehicle maintenance cost','Which vehicles incur highest maintenance cost?','Maintenance hotspot detection.',lambda df:[f"Top maintenance vehicle: {df.iloc[0]['VehicleCode']} ({money(df.iloc[0]['MaintenanceCostUsd'])})."],'Inspect/replace chronic high-maintenance vehicles.'),
(14,'Fuel efficiency by vehicle type','Which vehicle types are most fuel-efficient?','Efficiency benchmark.',lambda df:[f"Best km/liter: {df.iloc[0]['VehicleType']} ({df.iloc[0]['KmPerLiter']:.2f})."],'Use efficient vehicle types where service allows.'),
(15,'Driver delivery volume','Which drivers handle most deliveries?','Workload view.',lambda df:[f"Top driver: {df.iloc[0]['DriverName']} ({num(df.iloc[0]['Deliveries'])})."],'Balance workload across drivers.'),
(16,'Driver on-time performance','Which drivers have best on-time rates?','Service quality by driver.',lambda df:[f"Best driver: {df.iloc[0]['DriverName']} ({df.iloc[0]['OnTimePct']:.2f}%)."],'Coach using top-driver practices.'),
(17,'Driver late deliveries','Which drivers have most late deliveries?','Delay concentration.',lambda df:[f"Worst driver: {df.iloc[0]['DriverName']} ({int(df.iloc[0]['LateDeliveries'])} late)."],'Review root causes with high-late drivers.'),
(18,'Customer segment revenue','Which segments drive revenue?','Segment mix.',lambda df:[f"Top segment: {df.iloc[0]['Segment']} ({money(df.iloc[0]['RevenueUsd'])})."],'Prioritize SLA/capacity for top segments.'),
(19,'Top customers by revenue','Which customers contribute most revenue?','Customer concentration.',lambda df:[f"Top customer: {df.iloc[0]['CustomerName']} ({money(df.iloc[0]['RevenueUsd'])})."],'Protect top customers with service monitoring.'),
(20,'Region revenue and cost','How do regions compare on revenue and ops cost?','Regional economics.',lambda df:[f"Top revenue region: {df.iloc[0]['Region']} ({money(df.iloc[0]['RevenueUsd'])})."],'Investigate regions with weak margin proxy.'),
(21,'Average delivery delay hours','Is delay duration improving?','Delay severity trend.',lambda df:[f"Latest avg delay: {df.iloc[-1]['AvgDelayHours']:.2f} hrs.", f"Max avg delay: {df['AvgDelayHours'].max():.2f} hrs."],'Target months/routes with highest delay hours.'),
(22,'Delay distribution buckets','How severe are delays?','Delay severity distribution.',lambda df:[f"Largest bucket: {df.iloc[0]['DelayBucket']} ({num(df.iloc[0]['Deliveries'])})."],'Reduce 7-24h and 24h+ buckets first.'),
(23,'Weight shipped by month','How much volume is being moved?','Physical throughput trend.',lambda df:[f"Latest weight: {num(df.iloc[-1]['WeightKg'])} kg."],'Use volume trend for fleet/labor planning.'),
(24,'Cost per km by vehicle type','Which vehicle types cost most per km?','Unit movement cost.',lambda df:[f"Highest cost/km: {df.iloc[0]['VehicleType']} ({money(df.iloc[0]['CostPerKmUsd'])})."],'Assign expensive-per-km types carefully.'),
(25,'Warehouse throughput monthly','How much inbound/outbound volume moves through warehouses?','Warehouse workload.',lambda df:[f"Latest inbound: {num(df.iloc[-1]['InboundPallets'])}.", f"Latest outbound: {num(df.iloc[-1]['OutboundPallets'])}."],'Plan labor by throughput peaks.'),
(26,'Warehouse utilization by warehouse','Which warehouses run hottest?','Capacity pressure.',lambda df:[f"Highest avg utilization: {df.iloc[0]['WarehouseName']} ({df.iloc[0]['AvgUtilizationPct']:.2f}%)."],'Rebalance inventory from high-utilization sites.'),
(27,'Warehouse labor productivity','Which warehouses pick most efficiently?','Labor productivity.',lambda df:[f"Best picks/hour: {df.iloc[0]['WarehouseName']} ({df.iloc[0]['PicksPerLaborHour']:.2f})."],'Standardize best-practice picking methods.'),
(28,'Equipment downtime by warehouse','Where does warehouse equipment downtime concentrate?','Operational disruption.',lambda df:[f"Highest downtime: {df.iloc[0]['WarehouseName']} ({num(df.iloc[0]['DowntimeHours'])} hrs)."],'Prioritize maintenance at downtime hotspots.'),
(29,'Orders picked monthly','How does picking workload trend?','Warehouse output trend.',lambda df:[f"Latest orders picked: {num(df.iloc[-1]['OrdersPicked'])}."],'Align staffing to picking trend.'),
(30,'High utilization days','Which warehouse-days hit critical utilization?','Capacity risk events.',lambda df:[f"Rows: {len(df)} high-utilization days.", f"Peak utilization: {df['StorageUtilizationPct'].max():.2f}%."],'Set alert threshold and overflow plan.'),
(31,'Revenue per km','Is revenue density improving?','Commercial efficiency.',lambda df:[f"Latest revenue/km: {money(df.iloc[-1]['RevenuePerKmUsd'])}."],'Improve route mix and pricing on low-density lanes.'),
(32,'Cost per kg','Is handling/delivery cost per kg improving?','Unit logistics cost.',lambda df:[f"Latest cost/kg: {money(df.iloc[-1]['CostPerKgUsd'])}."],'Target process/fuel changes in high cost/kg months.'),
(33,'Contribution margin proxy by month','Are operations generating positive margin proxy?','Simple profitability view.',lambda df:[f"Latest margin proxy: {money(df.iloc[-1]['MarginProxyUsd'])}.", f"Lowest month: {money(df['MarginProxyUsd'].min())}."],'Review negative/weak margin months.'),
(34,'Worst routes by margin proxy','Which routes destroy value?','Route action list.',lambda df:[f"Worst route: {df.iloc[0]['RouteName']} ({money(df.iloc[0]['MarginProxyUsd'])})."],'Reprice, redesign, or consolidate worst routes.'),
(35,'Best routes by margin proxy','Which routes create most value?','Route replication list.',lambda df:[f"Best route: {df.iloc[0]['RouteName']} ({money(df.iloc[0]['MarginProxyUsd'])})."],'Protect and grow best-margin routes.'),
(36,'On-time rate by vehicle type','Does vehicle type affect reliability?','Fleet-service relationship.',lambda df:[f"Best type: {df.iloc[0]['VehicleType']} ({df.iloc[0]['OnTimePct']:.2f}%)."],'Use reliable types on strict-SLA routes.'),
(37,'Deliveries by weekday','Which weekdays are busiest / most reliable?','Scheduling pattern.',lambda df:[f"Busiest weekday: {df.iloc[0]['DayOfWeek']} ({num(df.iloc[0]['Deliveries'])})."],'Staff and schedule for weekday peaks.'),
(38,'Monthly deliveries by region','How does regional demand shift over time?','Regional trend.',lambda df:[f"Rows: {len(df)} region-months."],'Rebalance fleet across regions by trend.'),
(39,'Cancelled/returned deliveries','How many deliveries fail?','Failure trend.',lambda df:[f"Total failed: {int(df['FailedDeliveries'].sum())}.", f"Latest failed: {int(df.iloc[-1]['FailedDeliveries'])}."],'Investigate failure reasons and customer impact.'),
(40,'Top lanes origin-destination','Which lanes are busiest?','Network lane concentration.',lambda df:[f"Top lane: {df.iloc[0]['OriginWarehouse']} -> {df.iloc[0]['DestWarehouse']} ({num(df.iloc[0]['Deliveries'])})."],'Optimize top lanes for cost and reliability.'),
(41,'Fleet age vs maintenance','Do older vehicles cost more to maintain?','Replacement signal.',lambda df:[f"Newest year avg maint: {money(df.iloc[-1]['AvgMaintenanceCostUsd'])}.", f"Oldest year avg maint: {money(df.iloc[0]['AvgMaintenanceCostUsd'])}."],'Plan replacement for high-maintenance age bands.'),
(42,'Capacity utilization proxy','How full are vehicles by type?','Load efficiency.',lambda df:[f"Highest utilization: {df.iloc[0]['VehicleType']} ({df.iloc[0]['AvgLoadUtilizationPct']:.2f}%)."],'Improve load planning for under-utilized types.'),
(43,'Warehouse service area revenue','How does revenue distribute within regions?','Local network view.',lambda df:[f"Rows: {len(df)} warehouse-region rows."],'Balance commercial coverage by region.'),
(44,'Driver efficiency','Which drivers generate most revenue per ops cost?','Driver economic efficiency.',lambda df:[f"Top driver: {df.iloc[0]['DriverName']} ({df.iloc[0]['RevenuePerCost']:.2f}x)."],'Use as coaching benchmark with quality metrics.'),
(45,'Late delivery cost exposure','Which routes carry high ops cost on late deliveries?','Cost of poor service.',lambda df:[f"Top exposure route: {df.iloc[0]['RouteName']} ({money(df.iloc[0]['LateDeliveryOpsCostUsd'])})."],'Prioritize SLA fixes where late cost is high.'),
(46,'DQ - delivery validity','Are delivered records complete and values valid?','Data quality gate.',lambda df:[f"Missing actual delivered: {int(df.iloc[0]['MissingActualDelivered'])}.", f"Negative revenue: {int(df.iloc[0]['NegativeRevenue'])}."],'Block refresh on validity failures.'),
(47,'DQ - keys/orphans','Are delivery IDs unique and references valid?','Integrity gate.',lambda df:[f"Rows: {int(df.iloc[0]['RowsCount'])}.", f"Distinct IDs: {int(df.iloc[0]['DistinctDeliveryIDs'])}.", f"Orphan warehouses: {int(df.iloc[0]['OrphanWarehouse'])}."],'Enforce unique keys and FK checks.'),
(48,'KPI control totals','Do headline KPIs reconcile?','Control totals.',lambda df:[f"Revenue: {money(df.iloc[0]['RevenueUsd'])}.", f"On-time: {df.iloc[0]['OnTimePct']:.2f}%.", f"Ops cost: {money(df.iloc[0]['OpsCostUsd'])}."],'Publish only when controls match.'),
]

def step_card(step,title,question,why,findings,df,insight):
    _title,sql,src = STEP_SQL.get(step,(title,'-- SQL not found',''))
    insight_text = ' '.join(findings) + ' Action: ' + insight
    chart=''
    if step in CHART_MAP:
        p=CHARTS/CHART_MAP[step]
        if p.exists():
            chart=f'<figure class="chart"><img alt="chart" src="{img_data_uri(p)}"></figure>'
    return f'''<div class="step" id="step{step}">
<h3><span class="num">Step {step}.</span> {esc(title)}</h3>
<div class="q">{esc(question)}</div>
<details class="sql" open><summary>SQL - Step {step}</summary><pre><code>{esc(sql)}</code></pre></details>
{df_html(df)}
{chart}
<div class="insight"><strong>Insight.</strong> {esc(insight_text)}</div>
</div>'''

kpis = [
    ('Deliveries', num(S['deliveries'])),
    ('Delivered', num(S['delivered'])),
    ('Revenue', money(S['revenue'])),
    ('On-time rate', f"{S['on_time_pct']:.2f}%"),
    ('Fuel cost', money(S['fuel_cost'])),
    ('Ops cost', money(S['ops_cost'])),
    ('Avg delay (hrs)', f"{S['avg_delay_hours']:.2f}"),
    ('DQ issues', str(S['dq_issues'])),
]
kpi_html = '<div class="kpi-grid">' + ''.join(f'<div class="kpi"><span class="label">{esc(k)}</span><span class="value">{esc(v)}</span></div>' for k,v in kpis) + '</div>'

exec_html = f'''<p>Logistics analytics pack (synthetic/practice): <strong>{num(S['deliveries'])} deliveries</strong> generated <strong>{money(S['revenue'])}</strong> revenue with <strong>{S['on_time_pct']:.2f}%</strong> on-time delivery, <strong>{money(S['ops_cost'])}</strong> operating cost, and average delay <strong>{S['avg_delay_hours']:.2f} hours</strong>. Data quality checks recorded <strong>{S['dq_issues']}</strong> issues.</p>
<p><strong>Key findings.</strong> Delivery volume/revenue and cost move by month and route; on-time performance varies by warehouse/route/driver; warehouse utilization and downtime expose capacity risk; route margin proxy highlights loss-making lanes.</p>
<p><strong>Recommendations.</strong> (1) Fix lowest on-time warehouses/routes first. (2) Reprice or redesign negative-margin routes. (3) Manage fuel/maintenance hotspots by vehicle and age. (4) Use warehouse utilization/downtime controls and DQ gates before publish.</p>'''

recon = pd.DataFrame([
    ['Deliveries (summary)', num(S['deliveries']), 'summary.json'],
    ['Deliveries (step 48)', num(load(48).iloc[0]['Deliveries']), 'q48_kpi_control_totals.csv'],
    ['Revenue (summary)', money(S['revenue']), 'summary.json'],
    ['Revenue (step 48)', money(load(48).iloc[0]['RevenueUsd']), 'q48_kpi_control_totals.csv'],
    ['DQ issues', S['dq_issues'], 'automated checks'],
])
recon_html = df_html(recon.rename(columns={0:'Metric',1:'Value',2:'Source'}), max_rows=10)

steps_html=[]
for n,title,question,why,fn,ins in specs:
    df=load(n)
    if n in GROUPS:
        steps_html.append(f'<div class="group-head"><h2>{esc(GROUPS[n])}</h2></div>')
    steps_html.append(step_card(n,title,question,why,fn(df),df,ins))

css = (DOC_CSS.read_text(encoding='utf-8'))
extra = f"""
.kpi-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:.9rem; margin:1.6rem 0 2.2rem; }}
.kpi {{ background:#fff; border:1px solid {GRID}; border-radius:9px; padding:.9rem 1rem; }}
.kpi .label {{ color:{MUTED}; font-size:.78rem; display:block; }}
.kpi .value {{ font-family:Georgia,serif; font-size:1.35rem; display:block; margin-top:.25rem; }}
.step {{ margin:2.2rem 0 2.6rem; padding-top:.4rem; }}
.step h3 {{ margin:.2rem 0 .5rem; font-size:1.22rem; color:{INK}; }}
.step .q {{ color:{TEAL}; font-weight:600; margin:.2rem 0 .8rem; }}
.step .num {{ font-family:Georgia,serif; color:{OCHRE}; font-weight:700; }}
details.sql {{ margin:.8rem 0; border:1px solid {GRID}; border-radius:8px; background:#fff; }}
details.sql summary {{ cursor:pointer; padding:.55rem .9rem; font-size:.85rem; font-weight:600; color:{MUTED}; }}
details.sql pre {{ margin:0; border-radius:0 0 8px 8px; max-width:100%; overflow:auto; max-height:420px; white-space:pre; -webkit-overflow-scrolling:touch; }}
.chart img {{ width:100%; height:auto; border:1px solid {GRID}; border-radius:8px; background:#fff; }}
figure.chart {{ margin:1rem 0 1.2rem; }}
.table-wrap {{ overflow:auto; max-width:100%; max-height:420px; margin:.8rem 0 1rem; -webkit-overflow-scrolling:touch; }}
.insight {{ background:#f1ede4; border-left:4px solid {OCHRE}; padding:.7rem 1rem; margin:.9rem 0; }}
.group-head {{ margin-top:3rem; padding:.5rem 0 .3rem; border-top:2px solid {TEAL}; }}
.group-head h2 {{ border:none; margin:.2rem 0; padding:0; font-size:1.4rem; }}
.toc {{ columns:2; column-gap:2rem; font-size:.9rem; }}
.toc a {{ border:none; }}
.meta-table td:first-child {{ color:{MUTED}; width:34%; }}
@media print {{ .pagebreak {{ page-break-before:always; }} .kpi-grid {{ grid-template-columns:repeat(4,1fr); }} }}
"""
parts = []
parts.append(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f6f5f0">
<title>Logistics, Transportation & Supply Chain SQL Analysis Report</title>
<style>{css}
{extra}</style>
<link rel="stylesheet" href="{THEME_CSS}">
<script src="{THEME_JS}"></script></head><body><main class="wrap">""")
parts.append(f"""
<header>
  <div style="color:{TEAL};font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">
    Data Analytics Portfolio · Phase 10 · SQL
  </div>
  <h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid {TEAL};padding-bottom:.7rem;">Logistics, Transportation &amp; Supply Chain SQL Analysis</h1>
  <p style="font-size:1.05rem;color:{MUTED};max-width:78ch;">A 48-step SQL audit covering delivery performance, fuel/operating costs, fleet utilisation, warehouse operations, and route efficiency.</p>
  <table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;">
    <tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr>
    <tr><td>Date</td><td>{datetime.now().strftime('%Y-%m-%d')}</td></tr>
    <tr><td>Dataset</td><td>LogisticsAnalytics (synthetic/practice local model)</td></tr>
    <tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr>
    <tr><td>Scope</td><td>48 business questions across delivery, fleet, warehouse, cost, route efficiency, and DQ controls.</td></tr>
  </table>
</header>
""")
parts.append(f"""<section><h2>Executive summary</h2>{exec_html}{kpi_html}</section>""")
parts.append(f"""
<section class="pagebreak">
<h2>1. Problem statement</h2>
<p>The logistics operation needs a single, reliable view of service and cost. Delivery delays, fuel spend, fleet usage, and warehouse pressure are managed in separate tables, making it hard to see where margin and service leak.</p>
<ol>
<li><strong>Late-delivery blind spots.</strong> On-time performance varies by route, warehouse, and driver.</li>
<li><strong>Cost pressure.</strong> Fuel, maintenance, and toll costs need unit-cost and route-margin visibility.</li>
<li><strong>Capacity strain.</strong> Fleet and warehouse utilisation must be balanced against demand.</li>
</ol>
<h3>Objectives</h3>
<ul>
<li>Measure delivery volume, on-time rate, delay, and failure rates.</li>
<li>Quantify fuel/ops cost, route margin proxy, and fleet efficiency.</li>
<li>Assess warehouse throughput, utilization, labor productivity, and downtime.</li>
<li>Deliver a documented 48-step audit with reproducible outputs.</li>
</ul>
</section>
""")
parts.append(f"""
<section>
<h2>2. Data &amp; methodology</h2>
<p>Synthetic logistics data was modeled as a local star schema (deliveries + warehouse operations). The pipeline computes KPIs, writes 48 CSV result files, generates charts, and builds this Phase 1-style report.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead>
<tbody>
<tr><td>DimDate</td><td>One row per date</td><td>731</td><td>DateKey, FullDate, Month, Year</td></tr>
<tr><td>DimWarehouse</td><td>One row per warehouse</td><td>8</td><td>WarehouseID, Region, City</td></tr>
<tr><td>DimVehicle</td><td>One row per vehicle</td><td>40</td><td>VehicleID, VehicleType, CapacityKg</td></tr>
<tr><td>DimDriver</td><td>One row per driver</td><td>60</td><td>DriverID, Region, LicenseClass</td></tr>
<tr><td>DimRoute</td><td>One row per route</td><td>30</td><td>RouteID, Origin/Dest, DistanceKm</td></tr>
<tr><td>DimCustomer</td><td>One row per customer</td><td>200</td><td>CustomerID, Segment, Region</td></tr>
<tr><td>FactDeliveries</td><td>One row per delivery</td><td>12,000</td><td>DeliveryID, DateKey, RouteID, Revenue, Fuel/Ops cost, OnTime</td></tr>
<tr><td>FactWarehouseOps</td><td>One row per warehouse-day</td><td>5,840</td><td>WarehouseID, DateKey, Inbound/Outbound, Utilization, Downtime</td></tr>
</tbody></table></div>
<p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight/action.</p>
</section>
""")
parts.append(f"""
<section>
<h2>3. Data quality &amp; cleaning decisions</h2>
<p>DQ checks are embedded in the 48-step audit (steps 46-48). The current refresh recorded <strong>{S['dq_issues']}</strong> issues.</p>
<ul>
<li>Validated delivery ID uniqueness and orphan warehouse references.</li>
<li>Checked delivered rows for missing actual delivery timestamps.</li>
<li>Checked invalid numeric values (non-positive distance, negative revenue).</li>
<li>Reconciled KPI control totals against summary metrics.</li>
</ul>
</section>
""")
parts.append("""
<section>
<h2>4. Reconciliation &amp; benchmark notes</h2>
<p>Executive KPIs reconcile to the control-total step and summary output. Cost metrics use fuel + maintenance + toll as operating cost proxy.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Control</th><th>Rule</th></tr></thead>
<tbody>
<tr><td>On-time %</td><td>Delivered shipments where ActualDelivery <= PlannedDelivery + 1 hour</td></tr>
<tr><td>Ops cost</td><td>FuelCostUsd + MaintenanceCostUsd + TollCostUsd</td></tr>
<tr><td>Margin proxy</td><td>RevenueUsd - OpsCostUsd</td></tr>
<tr><td>DQ gate</td><td>Steps 46-48 must pass before publish</td></tr>
</tbody></table></div>
</section>
""")
parts.append('<section class="pagebreak"><h2>5. The 48-step analysis</h2>')
parts.append('<p>Each step below states the business question, provides the exact SQL, shows the result table and any chart, and closes with the interpretation.</p>')
parts.append('<div class="toc">')
for n,title,question,why,fn,ins in specs:
    parts.append(f'<div><a href="#step{n}">{n}. {esc(question)}</a></div>')
parts.append('</div></section>')
parts.append('<section>' + ''.join(steps_html) + '</section>')
parts.append("""
<section class="pagebreak">
<h2>6. Dashboards</h2>
<ul>
<li><strong>DASHBOARD.html</strong> — interactive dashboard for KPI/charts review.</li>
<li><strong>DASHBOARD.xlsx</strong> — Excel dashboard workbook.</li>
<li><strong>sql/01_kpi_and_trends.sql</strong> and <strong>sql/02_advanced_analytics.sql</strong> — 48-step SQL scripts.</li>
<li><strong>outputs/results/</strong> — CSV output for every step (q01-q48).</li>
<li><strong>analysis/</strong> — pipeline/report/dashboard build scripts.</li>
</ul>
</section>
""")
parts.append(f"""<section><h2>7. Conclusions &amp; recommendations</h2>
<ul>
<li><strong>Fix delay hotspots.</strong> Prioritize routes/warehouses/drivers with the worst on-time and delay exposure.</li>
<li><strong>Control unit cost.</strong> Target high fuel/maintenance cost vehicles, routes, and cost-per-km outliers.</li>
<li><strong>Protect margin.</strong> Reprice or redesign negative/low margin-proxy routes and lanes.</li>
<li><strong>Balance capacity.</strong> Use utilization, throughput, and downtime signals to plan fleet and warehouse labor.</li>
<li><strong>Keep DQ gates.</strong> Re-run control totals and validity checks before every refresh.</li>
</ul></section>""")
parts.append('<section><h2>Appendix A — Reproducibility</h2><ul><li>SQL: <code>sql/01_kpi_and_trends.sql</code>, <code>sql/02_advanced_analytics.sql</code></li><li>Pipeline: <code>analysis/logistics_pipeline.py</code></li><li>Report builder: <code>analysis/build_report.py</code></li><li>Dashboard builder: <code>analysis/build_dashboard.py</code></li><li>Evidence: <code>outputs/results/</code> (q01-q48 CSVs)</li></ul></section>')
parts.append(f'<section><h2>Validation / control totals</h2>{recon_html}<p class="note">Control totals reconcile the KPI dashboard to the exported result set.</p></section>')
parts.append('<footer style="margin-top:3rem;color:' + MUTED + ';font-size:.8rem;border-top:1px solid #e3ded3;padding-top:1rem;">Built by Nnabo Ikechukwu. Synthetic/practice dataset; figures demonstrate method, not real logistics operations.</footer>')
parts.append('</main></body></html>')
html = ''.join(parts)
(ROOT/'REPORT.html').write_text(html,encoding='utf-8')
print('report written', len(html))
