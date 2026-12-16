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
S = _payload['summary']
RESULTS = _payload['results']
RESULTS_INDEX = {r['step']: r['name'] for r in RESULTS}
INK, TEAL, OCHRE, MUTED, GRID = "#1d232b", "#0d7a6f", "#b26a1f", "#5b6672", "#e3ded3"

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

GROUPS = {1:'Subscribers, revenue & churn trend',9:'Usage & support drivers',17:'Network performance & quality',25:'Churn risk & retention signals',33:'Regional/service quality deep dive',41:'Commercial outlook & DQ controls'}
CHART_MAP = {1:'monthly_revenue_churn.png',2:'monthly_revenue_churn.png',4:'revenue_by_plan.png',5:'churn_by_plan.png',17:'network_availability_latency.png',39:'churn_risk_proxy.png',16:'revenue_by_region.png'}

specs=[
(1,'Monthly active subscribers and churn','How are active subscribers and churn moving month by month?','Core subscriber health trend.',lambda df:[f"Rows: {len(df)} months.",f"Latest active: {num(df.iloc[-1]['ActiveSubscribers'])}.",f"Latest churn rate: {df.iloc[-1]['ChurnRatePct']:.2f}%."],'Track churn spikes and tie to network/support events.'),
(2,'Monthly revenue and ARPU','How are revenue and ARPU trending?','Commercial performance trend.',lambda df:[f"Latest revenue: {money(df.iloc[-1]['RevenueUsd'])}.",f"Latest ARPU: {money(df.iloc[-1]['ARPUUsd'])}."],'Protect ARPU while reducing churn.'),
(3,'Monthly data usage','How is data consumption changing?','Usage drives capacity and plan design.',lambda df:[f"Latest total usage: {num(df.iloc[-1]['DataUsageGb'])} GB.",f"Avg usage/sub-month: {df.iloc[-1]['AvgDataUsageGb']:.2f} GB."],'Plan capacity for sustained usage growth.'),
(4,'Revenue by plan','Which plans generate most revenue?','Plan mix concentration.',lambda df:[f"Top plan: {df.iloc[0]['PlanName']} ({money(df.iloc[0]['RevenueUsd'])})."],'Prioritize retention and upsell around top plans.'),
(5,'Churn rate by plan','Which plans churn the most?','Plan-level churn risk.',lambda df:[f"Highest churn plan: {df.iloc[0]['PlanName']} ({df.iloc[0]['ChurnRatePct']:.2f}%)."],'Fix value/experience gaps in high-churn plans.'),
(6,'Revenue by region','Which regions/cities drive revenue?','Geographic concentration.',lambda df:[f"Top region/city: {df.iloc[0]['Region']} / {df.iloc[0]['City']} ({money(df.iloc[0]['RevenueUsd'])})."],'Focus commercial actions on top regions.'),
(7,'Churn by region','Where is churn highest?','Localizes retention risk.',lambda df:[f"Highest churn region: {df.iloc[0]['Region']} ({df.iloc[0]['ChurnRatePct']:.2f}%)."],'Investigate service/support issues in high-churn regions.'),
(8,'Data usage by plan','Which plans drive heavy data usage?','Usage by product.',lambda df:[f"Highest avg usage: {df.iloc[0]['PlanName']} ({df.iloc[0]['AvgDataUsageGb']:.2f} GB)."],'Align allowances/pricing with actual usage.'),
(9,'Voice/SMS usage by plan','How do voice/SMS usage patterns differ by plan?','Usage mix by plan.',lambda df:[f"Top voice plan: {df.iloc[0]['PlanName']} ({df.iloc[0]['AvgVoiceMins']:.1f} mins)."],'Bundle plans based on real usage behavior.'),
(10,'Network outages by region-month','Where do outages/tickets cluster?','Operational pain points.',lambda df:[f"Rows: {len(df)} region-months.",f"Max outages in a row: {int(df['Outages'].max())}."],'Escalate regions with repeated outage spikes.'),
(11,'Support tickets by plan','Which plans generate most support load?','Support burden by plan.',lambda df:[f"Top ticket plan: {df.iloc[0]['PlanName']} ({int(df.iloc[0]['Tickets'])})."],'Reduce ticket drivers for high-support plans.'),
(12,'ARPU by segment','Which segments are most valuable?','Segment value.',lambda df:[f"Top ARPU segment: {df.iloc[0]['Segment']} ({money(df.iloc[0]['ARPUUsd'])})."],'Tailor offers by segment economics.'),
(13,'Churn by segment','Which segments churn most?','Segment churn risk.',lambda df:[f"Highest churn segment: {df.iloc[0]['Segment']} ({df.iloc[0]['ChurnRatePct']:.2f}%)."],'Design segment-specific retention plays.'),
(14,'High usage subscribers','Who are the heaviest data users?','Usage concentration.',lambda df:[f"Top user: {df.iloc[0]['SubscriberCode']} ({num(df.iloc[0]['DataUsageGb'])} GB)."],'Use for fair-usage and upsell targeting.'),
(15,'Churned subscribers by last plan','Which plans account for churned subscribers?','Churn volume by plan.',lambda df:[f"Top churn-volume plan: {df.iloc[0]['PlanName']} ({int(df.iloc[0]['ChurnedSubscribers'])})."],'Prioritize fixes where churn volume is highest.'),
(16,'Revenue contribution by region share','How concentrated is revenue by region?','Concentration view.',lambda df:[f"Top region: {df.iloc[0]['Region']} ({money(df.iloc[0]['RevenueUsd'])})."],'Balance growth and dependency risk.'),
(17,'Monthly network availability by region','Is network availability stable by region?','Service quality trend.',lambda df:[f"Rows: {len(df)} region-months.",f"Lowest availability seen: {df['AvgAvailabilityPct'].min():.2f}%."],'Address regions/months with availability dips.'),
(18,'Average latency by region','Which regions have weakest latency/packet loss?','Network quality benchmark.',lambda df:[f"Worst latency region: {df.iloc[0]['Region']} ({df.iloc[0]['AvgLatencyMs']:.2f} ms)."],'Prioritize network optimization in worst regions.'),
(19,'Dropped calls by region','Where are dropped calls concentrated?','Voice quality issue.',lambda df:[f"Top dropped-calls region: {df.iloc[0]['Region']} ({int(df.iloc[0]['DroppedCalls'])})."],'Investigate radio/core issues in top regions.'),
(20,'Worst availability days','What were the worst network days?','Incident review list.',lambda df:[f"Worst day: {df.iloc[0]['FullDate']} {df.iloc[0]['Region']} ({df.iloc[0]['AvailabilityPct']:.2f}%)."],'Run post-incident reviews for worst days.'),
(21,'Monthly dropped calls','Are dropped calls improving?','Voice reliability trend.',lambda df:[f"Latest month dropped calls: {int(df.iloc[-1]['DroppedCalls'])}."],'Track dropped calls as an SLA KPI.'),
(22,'Availability trend monthly','Is availability/latency improving overall?','Network trend.',lambda df:[f"Latest availability: {df.iloc[-1]['AvgAvailabilityPct']:.2f}%.",f"Latest latency: {df.iloc[-1]['AvgLatencyMs']:.2f} ms."],'Set availability/latency targets and alerts.'),
(23,'Packet loss trend monthly','Is packet loss under control?','Network stability.',lambda df:[f"Latest packet loss: {df.iloc[-1]['AvgPacketLossPct']:.3f}%.",f"Max packet loss: {df['AvgPacketLossPct'].max():.3f}%."],'Investigate packet-loss spikes.'),
(24,'Outages vs churn (monthly)','Do outages move with churn?','Service-churn relationship.',lambda df:[f"Max outages month: {int(df['Outages'].max())}.",f"Max churn month: {int(df['Churned'].max())}."],'Use outages as churn early-warning signal.'),
(25,'Tickets vs churn (monthly)','Do support tickets move with churn?','Support-churn relationship.',lambda df:[f"Max tickets month: {int(df['Tickets'].max())}.",f"Max churn month: {int(df['Churned'].max())}."],'Prioritize ticket resolution for at-risk cohorts.'),
(26,'High-ticket subscribers','Which subscribers generate most tickets?','High-touch risk list.',lambda df:[f"Top ticket subscriber: {df.iloc[0]['SubscriberCode']} ({int(df.iloc[0]['Tickets'])} tickets)."],'Proactive outreach for high-ticket subscribers.'),
(27,'ARPU trend by plan','How does ARPU evolve by plan?','Plan monetization trend.',lambda df:[f"Rows: {len(df)} plan-months."],'Monitor ARPU erosion by plan.'),
(28,'Subscriber growth by join month','How fast is the base growing?','Acquisition trend.',lambda df:[f"Peak join month: {df.loc[df['NewSubscribers'].idxmax(),'JoinMonth']} ({int(df['NewSubscribers'].max())})."],'Compare acquisition growth vs churn.'),
(29,'Churned vs retained revenue','How much revenue is in churned months?','Revenue at risk.',lambda df:[f"Rows: {len(df)}."],'Quantify revenue impact of churn.'),
(30,'Usage overage proxy by plan','Which plans exceed allowance often?','Plan-fit signal.',lambda df:[f"Top overage plan: {df.iloc[0]['PlanName']} ({int(df.iloc[0]['OverageSubMonths'])} sub-months)."],'Adjust allowance/pricing or upsell paths.'),
(31,'Region revenue per subscriber-month','Which regions monetize best?','Unit revenue by region.',lambda df:[f"Top region: {df.iloc[0]['Region']} ({money(df.iloc[0]['RevenuePerSubMonth'])}/sub-month)."],'Replicate monetization tactics in weaker regions.'),
(32,'Top cities by revenue','Which cities lead revenue?','City ranking.',lambda df:[f"Top city: {df.iloc[0]['City']} ({money(df.iloc[0]['RevenueUsd'])})."],'Focus city-level campaigns and network spend.'),
(33,'Service quality score proxy by region','Which regions have best overall network quality?','Quality summary.',lambda df:[f"Best availability region: {df.iloc[0]['Region']} ({df.iloc[0]['AvgAvailabilityPct']:.2f}%)."],'Use as baseline for SLA management.'),
(34,'Monthly churn count','How many subscribers churn each month?','Churn volume trend.',lambda df:[f"Latest churned: {int(df.iloc[-1]['ChurnedSubscribers'])}.",f"Peak churn: {int(df['ChurnedSubscribers'].max())}."],'Set monthly churn reduction targets.'),
(35,'Cumulative churn','How does churn accumulate over time?','Cumulative attrition.',lambda df:[f"Cumulative churn: {int(df.iloc[-1]['CumulativeChurn'])}."],'Compare cumulative churn to acquisition.'),
(36,'Plan mix by month','How is plan mix shifting?','Portfolio mix trend.',lambda df:[f"Rows: {len(df)} plan-months."],'Manage migration toward healthier plans.'),
(37,'Revenue by month and segment','Which segments drive revenue over time?','Segment revenue trend.',lambda df:[f"Rows: {len(df)} segment-months."],'Track segment growth and churn impact.'),
(38,'Data usage distribution buckets','How is usage distributed?','Usage profile.',lambda df:[f"Largest bucket: {df.iloc[0]['UsageBucket']} ({num(df.iloc[0]['SubscriberMonths'])} sub-months)."],'Use for plan tier design.'),
(39,'Churn risk proxy (tickets/outages)','Do tickets/outages indicate churn risk?','Simple churn-risk model proxy.',lambda df:[f"Highest risk bucket: {df.iloc[0]['RiskBucket']} ({df.iloc[0]['ChurnRatePct']:.2f}% churn)."],'Trigger retention workflow for high-risk bucket.'),
(40,'Region availability vs churn','Do high-outage regions churn more?','Regional quality-risk view.',lambda df:[f"Highest churn region: {df.iloc[0]['Region']} ({df.iloc[0]['ChurnRatePct']:.2f}%)."],'Pair network fixes with retention campaigns.'),
(41,'Best revenue months','Which months were strongest commercially?','Top months.',lambda df:[f"Best month: {df.iloc[0]['MonthName']} {int(df.iloc[0]['Year'])} ({money(df.iloc[0]['RevenueUsd'])})."],'Replicate successful commercial periods.'),
(42,'Worst churn months','Which months had worst churn?','Churn hotspots in time.',lambda df:[f"Worst month: {df.iloc[0]['MonthName']} {int(df.iloc[0]['Year'])} ({df.iloc[0]['ChurnRatePct']:.2f}%)."],'Run post-mortem on churn spikes.'),
(43,'Network worst regions by packet loss','Which regions have worst packet loss/latency?','Quality risk ranking.',lambda df:[f"Worst packet loss: {df.iloc[0]['Region']} ({df.iloc[0]['AvgPacketLossPct']:.3f}%)."],'Prioritize network remediation.'),
(44,'Customer lifetime months proxy','How long do subscribers stay by segment?','Retention proxy.',lambda df:[f"Longest avg lifetime: {df.iloc[0]['Segment']} ({df.iloc[0]['AvgMonths']:.1f} months)."],'Use lifetime proxy in segment strategy.'),
(45,'ARPU by region and plan','Where are plan prices/value performing best?','Regional plan monetization.',lambda df:[f"Rows: {len(df)} region-plan combinations."],'Tune regional plan offers.'),
(46,'DQ - null/invalid checks','Are key fact fields valid?','Data quality gate.',lambda df:[f"Negative revenue rows: {int(df.iloc[0]['NegativeRevenue'])}.",f"Negative usage rows: {int(df.iloc[0]['NegativeUsage'])}."],'Block refresh on invalid values.'),
(47,'DQ - orphan refs','Are subscriber/plan references valid?','Integrity gate.',lambda df:[f"Orphan subscriber refs: {int(df.iloc[0]['OrphanSubscriber'])}.",f"Orphan plan refs: {int(df.iloc[0]['OrphanPlan'])}."],'Fix orphan references before publish.'),
(48,'KPI control totals','Do headline KPIs reconcile?','Control totals.',lambda df:[f"Revenue: {money(df.iloc[0]['RevenueUsd'])}.",f"ARPU: {money(df.iloc[0]['ARPUUsd'])}.",f"Churn rate: {df.iloc[0]['ChurnRatePct']:.2f}%."],'Publish only when controls match.'),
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
    ('Subscribers', num(S['subscribers'])),
    ('Subscriber-months', num(S['subscriber_months'])),
    ('Revenue', money(S['revenue'])),
    ('ARPU', money(S['arpu'])),
    ('Churn rate', f"{S['churn_rate_pct']:.2f}%"),
    ('Avg data usage', f"{S['avg_data_usage_gb']:.2f} GB"),
    ('Avg availability', f"{S['avg_availability_pct']:.2f}%"),
    ('DQ issues', str(S['dq_issues'])),
]
kpi_html = '<div class="kpi-grid">' + ''.join(f'<div class="kpi"><span class="label">{esc(k)}</span><span class="value">{esc(v)}</span></div>' for k,v in kpis) + '</div>'

exec_html = f'''<p>Telecom analytics pack (synthetic/practice): <strong>{num(S['subscribers'])} subscribers</strong> across <strong>{num(S['subscriber_months'])} subscriber-months</strong> generated <strong>{money(S['revenue'])}</strong> revenue with ARPU <strong>{money(S['arpu'])}</strong>, churn rate <strong>{S['churn_rate_pct']:.2f}%</strong>, and average network availability <strong>{S['avg_availability_pct']:.2f}%</strong>. Data quality checks recorded <strong>{S['dq_issues']}</strong> issues.</p>
<p><strong>Key findings.</strong> Revenue and churn vary by plan/region/segment; outages, tickets, and packet-loss/latency patterns provide churn-risk signals; usage distribution highlights plan-fit and overage pressure.</p>
<p><strong>Recommendations.</strong> (1) Target high-risk (high-ticket/high-outage) subscribers with proactive retention. (2) Fix worst-availability/latency regions to protect churn and SLA. (3) Rebalance plan allowances/pricing where overage is concentrated. (4) Keep DQ and control totals as publish gates.</p>'''

recon = pd.DataFrame([
    ['Revenue (summary)', money(S['revenue']), 'summary.json'],
    ['Revenue (step 48)', money(load(48).iloc[0]['RevenueUsd']), 'q48_kpi_control_totals.csv'],
    ['Subscribers (summary)', num(S['subscribers']), 'summary.json'],
    ['Subscribers (step 48)', num(load(48).iloc[0]['Subscribers']), 'q48_kpi_control_totals.csv'],
    ['DQ issues', S['dq_issues'], 'automated checks'],
])
recon_html = df_html(recon.rename(columns={0:'Metric',1:'Value',2:'Source'}), max_rows=10)

steps_html=[]
for n,title,question,why,fn,ins in specs:
    df=load(n)
    if n in GROUPS: steps_html.append(f'<div class="group-head"><h2>{esc(GROUPS[n])}</h2></div>')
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
parts.append(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#f6f5f0">
<title>Telecommunications & Technology SQL Analysis Report</title><style>{css}
{extra}</style><link rel="stylesheet" href="{THEME_CSS}"><script src="{THEME_JS}"></script></head><body><main class="wrap">""")
parts.append(f"""
<header>
  <div style="color:{TEAL};font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">Data Analytics Portfolio · Phase 11 · SQL</div>
  <h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid {TEAL};padding-bottom:.7rem;">Telecommunications &amp; Technology SQL Analysis</h1>
  <p style="font-size:1.05rem;color:{MUTED};max-width:78ch;">A 48-step SQL audit covering subscribers, revenue/ARPU, network availability, data usage, churn signals, and service quality.</p>
  <table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;">
    <tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr>
    <tr><td>Date</td><td>{datetime.now().strftime('%Y-%m-%d')}</td></tr>
    <tr><td>Dataset</td><td>TelecomAnalytics (synthetic/practice local model)</td></tr>
    <tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr>
    <tr><td>Scope</td><td>48 business questions across churn, network performance, subscriber revenue, usage, and DQ controls.</td></tr>
  </table>
</header>""")
parts.append(f"""<section><h2>Executive summary</h2>{exec_html}{kpi_html}</section>""")
parts.append(f"""
<section class="pagebreak"><h2>1. Problem statement</h2>
<p>The telecom business needs one reconciled view of subscriber growth, revenue quality, network performance, and churn risk. Subscriber, usage, network, and support signals are fragmented, making churn and service issues hard to act on early.</p>
<ol><li><strong>Churn visibility gap.</strong> Churn must be linked to plans, regions, outages, and support burden.</li><li><strong>Service quality risk.</strong> Availability, latency, packet loss, and dropped calls affect customer experience.</li><li><strong>Revenue concentration.</strong> ARPU/revenue depend on plan and segment mix.</li></ol>
<h3>Objectives</h3><ul><li>Measure subscriber, revenue, ARPU, usage, and churn KPIs.</li><li>Identify churn-risk signals and high-value segments/plans.</li><li>Assess network availability/quality by region and time.</li><li>Deliver a documented 48-step audit with reproducible outputs.</li></ul></section>""")
parts.append(f"""
<section><h2>2. Data &amp; methodology</h2>
<p>Synthetic telecom data was modeled as subscriber-month facts plus daily network facts. The pipeline computes KPIs, writes 48 CSV result files, generates charts, and builds this Phase 1-style report.</p>
<div class="table-wrap"><table class="data"><thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead><tbody>
<tr><td>DimDate</td><td>One row per date</td><td>731</td><td>DateKey, FullDate, Month, Year</td></tr>
<tr><td>DimRegion</td><td>One row per region/city</td><td>8</td><td>RegionID, Region, City</td></tr>
<tr><td>DimPlan</td><td>One row per plan</td><td>5</td><td>PlanID, PlanName, MonthlyFeeUsd</td></tr>
<tr><td>DimSubscriber</td><td>One row per subscriber</td><td>2,500</td><td>SubscriberID, Segment, RegionID, PlanID</td></tr>
<tr><td>FactSubscriberMonthly</td><td>One row per subscriber-month</td><td>42,037</td><td>Usage, ARPU/Revenue, outages, tickets, ChurnFlag</td></tr>
<tr><td>FactNetworkDaily</td><td>One row per region-day</td><td>5,848</td><td>AvailabilityPct, LatencyMs, PacketLossPct, DroppedCalls</td></tr>
</tbody></table></div>
<p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight/action.</p></section>""")
parts.append(f"""
<section><h2>3. Data quality &amp; cleaning decisions</h2>
<p>DQ checks are embedded in the 48-step audit (steps 46-48). The current refresh recorded <strong>{S['dq_issues']}</strong> issues.</p>
<ul><li>Checked null/negative validity for revenue and usage.</li><li>Checked orphan subscriber/plan references.</li><li>Validated KPI control totals against summary outputs.</li><li>Kept churn as a monthly subscriber-month flag for transparent rate calculation.</li></ul></section>""")
parts.append("""
<section><h2>4. Reconciliation &amp; benchmark notes</h2>
<p>Executive KPIs reconcile to the control-total step and summary output.</p>
<div class="table-wrap"><table class="data"><thead><tr><th>Control</th><th>Rule</th></tr></thead><tbody>
<tr><td>Revenue</td><td>SUM(RevenueUsd) from subscriber-month fact</td></tr>
<tr><td>ARPU</td><td>AVG(ARPUUsd) across subscriber-months</td></tr>
<tr><td>Churn rate</td><td>AVG(ChurnFlag) * 100 across subscriber-months</td></tr>
<tr><td>DQ gate</td><td>Steps 46-48 must pass before publish</td></tr>
</tbody></table></div></section>""")
parts.append('<section class="pagebreak"><h2>5. The 48-step analysis</h2><p>Each step below states the business question, provides the exact SQL, shows the result table and any chart, and closes with the interpretation.</p><div class="toc">')
for n,title,question,why,fn,ins in specs: parts.append(f'<div><a href="#step{n}">{n}. {esc(question)}</a></div>')
parts.append('</div></section><section>' + ''.join(steps_html) + '</section>')
parts.append("""
<section class="pagebreak"><h2>6. Dashboards</h2><ul>
<li><strong>DASHBOARD.html</strong> — interactive dashboard for KPI/charts review.</li>
<li><strong>DASHBOARD.xlsx</strong> — Excel dashboard workbook.</li>
<li><strong>sql/01_kpi_and_trends.sql</strong> and <strong>sql/02_advanced_analytics.sql</strong> — 48-step SQL scripts.</li>
<li><strong>outputs/results/</strong> — CSV output for every step (q01-q48).</li>
<li><strong>analysis/</strong> — pipeline/report/dashboard build scripts.</li></ul></section>""")
parts.append("""<section><h2>7. Conclusions &amp; recommendations</h2><ul>
<li><strong>Reduce churn.</strong> Prioritize high-risk ticket/outage cohorts and high-churn plans/regions.</li><li><strong>Protect service quality.</strong> Fix low-availability/high-latency regions and recurring incident days.</li><li><strong>Grow value.</strong> Use plan/segment ARPU and overage signals for pricing and upsell actions.</li><li><strong>Keep DQ gates.</strong> Re-run control totals and integrity checks before every refresh.</li></ul></section>""")
parts.append('<section><h2>Appendix A — Reproducibility</h2><ul><li>SQL: <code>sql/01_kpi_and_trends.sql</code>, <code>sql/02_advanced_analytics.sql</code></li><li>Pipeline: <code>analysis/telecom_pipeline.py</code></li><li>Report builder: <code>analysis/build_report.py</code></li><li>Dashboard builder: <code>analysis/build_dashboard.py</code></li><li>Evidence: <code>outputs/results/</code> (q01-q48 CSVs)</li></ul></section>')
parts.append(f'<section><h2>Validation / control totals</h2>{recon_html}<p class="note">Control totals reconcile the KPI dashboard to the exported result set.</p></section>')
parts.append('<footer style="margin-top:3rem;color:' + MUTED + ';font-size:.8rem;border-top:1px solid #e3ded3;padding-top:1rem;">Built by Nnabo Ikechukwu. Synthetic/practice dataset; figures demonstrate method, not real telecom operations.</footer>')
parts.append('</main></body></html>')
html = ''.join(parts)
(ROOT/'REPORT.html').write_text(html,encoding='utf-8')
print('report written', len(html))
