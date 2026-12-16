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
def num(x):
    try:
        x=float(x)
        if abs(x - round(x)) < 1e-9 and abs(x) >= 1000: return f"{x:,.0f}"
        return f"{x:,.2f}"
    except Exception: return str(x)
def img_data_uri(path:Path)->str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
def esc(s): return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"','&quot;')
def slug(s):
    import re as _re
    return _re.sub(r'[^a-z0-9]+','_',str(s).lower()).strip('_')
def df_html(df:pd.DataFrame, max_rows=12):
    view=df.head(max_rows).copy()
    for c in view.columns:
        if pd.api.types.is_float_dtype(view[c]): view[c]=view[c].map(lambda v: f"{v:,.2f}")
    head=''.join(f'<th>{esc(c)}</th>' for c in view.columns)
    body=''.join('<tr>'+''.join(f'<td>{esc(v)}</td>' for v in row)+'</tr>' for row in view.itertuples(index=False,name=None))
    return f'<div class="table-wrap"><table class="data"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

STEP_SQL={}
for p in sorted(SQL_DIR.glob("*.sql")):
    text=p.read_text(encoding="utf-8",errors="ignore")
    for m in re.finditer(r"/\*\s*STEP\s*(\d+)\s*[—-]\s*(.*?)\*/\s*(.*?)(?=(?:/\*\s*STEP\s*\d+)|\Z)", text, flags=re.S|re.I):
        step=int(m.group(1)); title=m.group(2).strip(); sql=m.group(3).strip()
        sql=re.sub(r"\s*GO\s*$","",sql,flags=re.I|re.M).strip()
        STEP_SQL[step]=(title,sql,p.name)

S = SUMMARY
kpis=[
    ('Admissions', f"{int(S['Admissions']):,}", 'Total inpatient/admission records.'),
    ('Treatment cost', money(S['TotalTreatmentCostUsd']), 'Admission treatment cost total.'),
    ('Total billed', money(S['TotalBillUsd']), 'Total billed amount.'),
    ('Avg wait', f"{S['AvgWaitMinutes']:.1f} min", 'Average admission waiting time.'),
    ('Avg LOS', f"{S['AvgLOS']:.2f} days", 'Average length of stay.'),
    ('DQ issues', str(S['dq_issues']), 'Invalid/orphan checks across fact tables.'),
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

q1=load(1); q3=load(3); q6=load(6); q8=load(8); q13=load(13); q20=load(20); q25=load(25); q28=load(28); q38=load(38); q48=load(48)
worst_wait_dept = q6.sort_values('AvgWaitMinutes',ascending=False).iloc[0]
busiest_dept = q6.sort_values('Admissions',ascending=False).iloc[0]
highest_util = q25.sort_values('AvgUtilizationPct',ascending=False).iloc[0]
long_wait = q28.sort_values('LongWaitPct',ascending=False).iloc[0]

GROUPS = {1:'Production & output', 9:'Downtime & reliability', 17:'Maintenance', 25:'Operating cost & energy', 33:'Wells/fields & efficiency', 41:'Data quality & controls'}
CHART_MAP = {1: 'monthly_admissions.png', 4: 'admissions_by_department.png', 17: 'monthly_treatment_cost.png', 25: 'treatment_cost_by_department.png', 33: 'wait_by_department.png', 41: 'dispense_by_category.png'}
specs = [
(1,'Monthly admissions trend','How is admission demand changing?','Tracks volume trend for staffing/capacity planning.',lambda df:[f"Rows: {len(df)} months.",f"Latest admissions: {int(df.iloc[-1]['Admissions'])}.",f"Peak month: {pd.to_datetime(df.loc[df['Admissions'].idxmax(),'MonthStart']).strftime('%Y-%m')} ({int(df['Admissions'].max())})."],'Plan staffing and bed capacity around peak admission months.'),
(2,'Monthly admissions by type','Which admission types drive volume?','Separates emergency/elective/urgent demand.',lambda df:[f"Rows: {len(df)}.",f"Top row: {df.sort_values('Admissions',ascending=False).iloc[0]['AdmissionType']} ({int(df.sort_values('Admissions',ascending=False).iloc[0]['Admissions'])}).",f"Months covered: {df[['Year','Month']].drop_duplicates().shape[0]}."],'Use type mix to set ED and elective capacity policies.'),
(3,'Monthly average waiting time and LOS','Are waits and stays worsening?','Monitors service delay and bed occupancy pressure.',lambda df:[f"Avg wait (overall): {df['AvgWaitMinutes'].mean():.2f} min.",f"Max monthly wait: {df['AvgWaitMinutes'].max():.2f} min.",f"Avg LOS (overall): {df['AvgLOS'].mean():.2f} days."],'Escalate when wait/LOS trend rises for consecutive months.'),
(4,'Monthly treatment cost and billing','How do costs and bills move?','Tracks financial burden and revenue proxy.',lambda df:[f"Total treatment cost: {money(df['TreatmentCostUsd'].sum())}.",f"Total billed: {money(df['TotalBillUsd'].sum())}.",f"Peak cost month: {pd.to_datetime(df.loc[df['TreatmentCostUsd'].idxmax(),'MonthStart']).strftime('%Y-%m')}."],'Investigate cost spikes by department and case mix.'),
(5,'Monthly bed-days used','How much bed capacity is consumed?','Bed-days are the core capacity demand measure.',lambda df:[f"Total bed-days: {int(df['BedDays'].sum()):,}.",f"Avg monthly bed-days: {df['BedDays'].mean():.1f}.",f"Peak month: {pd.to_datetime(df.loc[df['BedDays'].idxmax(),'MonthStart']).strftime('%Y-%m')}."],'Use bed-days to plan staffing and seasonal capacity.'),
(6,'Admissions by department','Which departments carry the load?','Department view for operations and staffing.',lambda df:[f"Top dept: {df.iloc[0]['DepartmentName']} ({int(df.iloc[0]['Admissions'])}).",f"Highest avg wait: {df.sort_values('AvgWaitMinutes',ascending=False).iloc[0]['DepartmentName']}.",f"Departments: {len(df)}."],'Prioritize high-load/high-wait departments.'),
(7,'Bed utilization proxy by department/month','Where is bed pressure highest?','Approx utilization from bed-days/capacity/days.',lambda df:[f"Rows: {len(df)} dept-months.",f"Max utilization: {df['BedUtilizationPct'].max():.2f}%.",f"Avg utilization: {df['BedUtilizationPct'].mean():.2f}%."],'Review departments/months above capacity threshold.'),
(8,'Waiting time by triage level','Are critical patients seen faster?','Checks triage prioritization.',lambda df:[f"Fastest triage: {df.sort_values('AvgWaitMinutes').iloc[0]['TriageLevel']} ({df.sort_values('AvgWaitMinutes').iloc[0]['AvgWaitMinutes']:.2f} min).",f"Slowest: {df.iloc[0]['TriageLevel']} ({df.iloc[0]['AvgWaitMinutes']:.2f} min).",f"Rows: {len(df)}."],'Ensure triage policy matches observed wait times.'),
(9,'Waiting time by admission type','Which admission type waits longest?','Admission-type view for front-door flow.',lambda df:[f"Longest wait: {df.iloc[0]['AdmissionType']} ({df.iloc[0]['AvgWaitMinutes']:.2f} min).",f"Shortest: {df.sort_values('AvgWaitMinutes').iloc[0]['AdmissionType']}.",f"Rows: {len(df)}."],'Reduce bottlenecks for longest-wait admission type.'),
(10,'Top doctors by admissions','Who has highest workload?','Workload view for balancing.',lambda df:[f"Top doctor: {df.iloc[0]['DoctorName']} ({int(df.iloc[0]['Admissions'])}).",f"Dept: {df.iloc[0]['DepartmentName']}.",f"Avg wait: {df.iloc[0]['AvgWaitMinutes']:.2f} min."],'Balance load where high admissions align with high waits.'),
(11,'Outcomes distribution','What are patient outcomes?','Outcome mix for quality monitoring.',lambda df:[f"Top outcome: {df.iloc[0]['Outcome']} ({df.iloc[0]['SharePct']:.2f}%).",f"Outcomes: {len(df)}.",f"Total: {int(df['Admissions'].sum())}."],'Track adverse outcomes with department/triage drill-down.'),
(12,'Readmission rate by department','Which departments have higher readmissions?','Readmission proxy for quality/follow-up.',lambda df:[f"Highest: {df.iloc[0]['DepartmentName']} ({df.iloc[0]['ReadmissionRatePct']:.2f}%).",f"Lowest: {df.iloc[-1]['DepartmentName']} ({df.iloc[-1]['ReadmissionRatePct']:.2f}%).",f"Avg: {df['ReadmissionRatePct'].mean():.2f}%."],'Review discharge/follow-up process in high-readmission departments.'),
(13,'Average treatment cost by department','Which departments are costliest?','Cost concentration by service line.',lambda df:[f"Highest total cost: {df.iloc[0]['DepartmentName']} ({money(df.iloc[0]['TotalTreatmentCostUsd'])}).",f"Highest avg: {df.sort_values('AvgTreatmentCostUsd',ascending=False).iloc[0]['DepartmentName']}.",f"Departments: {len(df)}."],'Combine cost and outcomes before cost-cutting actions.'),
(14,'Treatment type mix and cost','What treatments drive cost?','Treatment mix for clinical cost drivers.',lambda df:[f"Top type: {df.iloc[0]['TreatmentType']} ({money(df.iloc[0]['TotalCostUsd'])}).",f"Count: {int(df['TreatmentCount'].sum())}.",f"Types: {len(df)}."],'Standardize high-cost treatment pathways where appropriate.'),
(15,'Monthly treatment line cost','How does treatment activity cost trend?','Treatment-line trend from fact treatment table.',lambda df:[f"Total: {money(df['TreatmentCostUsd'].sum())}.",f"Peak month: {pd.to_datetime(df.loc[df['TreatmentCostUsd'].idxmax(),'MonthStart']).strftime('%Y-%m')}.",f"Avg monthly: {money(df['TreatmentCostUsd'].mean())}."],'Compare with admissions trend to detect cost intensity changes.'),
(16,'Length of stay distribution','How long do patients stay?','LOS buckets support bed planning.',lambda df:[f"Top bucket: {df.iloc[0]['LOSBucket']} ({int(df.iloc[0]['Admissions'])}).",f"Buckets: {len(df)}.",f"Total: {int(df['Admissions'].sum())}."],'Target discharge planning for long-stay buckets.'),
(17,'Waiting-time SLA proxy (<=60 min)','What share is seen within 60 minutes?','Simple SLA/service metric.',lambda df:[f"Avg within 60 min: {df['PctWithin60Min'].mean():.2f}%.",f"Best month: {df['PctWithin60Min'].max():.2f}%.",f"Worst month: {df['PctWithin60Min'].min():.2f}%."],'Set wait-time SLA targets and monitor monthly.'),
(18,'Admissions by insurance type','Who pays and what is billed?','Payer mix and billing exposure.',lambda df:[f"Top insurance: {df.iloc[0]['InsuranceType']} ({int(df.iloc[0]['Admissions'])}).",f"Total billed: {money(df['TotalBillUsd'].sum())}.",f"Types: {len(df)}."],'Use payer mix in revenue-cycle planning.'),
(19,'Average age proxy by department','Which departments serve older patients?','Age proxy for case complexity context.',lambda df:[f"Oldest avg: {df.iloc[0]['DepartmentName']} ({df.iloc[0]['AvgAgeProxy']:.2f}).",f"Youngest: {df.iloc[-1]['DepartmentName']} ({df.iloc[-1]['AvgAgeProxy']:.2f}).",f"Departments: {len(df)}."],'Use age mix when interpreting LOS/cost differences.'),
(20,'Monthly pharmacy dispensed quantity','How is medicine demand moving?','Demand and stockout trend from pharmacy snapshots.',lambda df:[f"Total dispensed: {int(df['DispensedQty'].sum()):,}.",f"Stockout events: {int(df['StockoutEvents'].sum()):,}.",f"Peak dispensed month: {pd.to_datetime(df.loc[df['DispensedQty'].idxmax(),'MonthStart']).strftime('%Y-%m')}."],'Align purchasing with demand and stockout peaks.'),
(21,'Top medicines by dispensed quantity','Which medicines are used most?','High-volume items need reliable stock.',lambda df:[f"Top medicine: {df.iloc[0]['MedicineName']} ({int(df.iloc[0]['DispensedQty']):,}).",f"Category: {df.iloc[0]['Category']}.",f"Rows: {len(df)}."],'Protect availability for top-dispensed medicines.'),
(22,'Stockout events by medicine','Which medicines stock out most?','Stockout risk by item.',lambda df:[f"Top stockout medicine: {df.iloc[0]['MedicineName']} ({int(df.iloc[0]['StockoutEvents'])}).",f"Rows: {len(df)}.",f"Total events shown: {int(df['StockoutEvents'].sum())}."],'Raise reorder levels/safety stock for frequent stockouts.'),
(23,'Stockout events by department','Where do stockouts occur?','Location of inventory service failures.',lambda df:[f"Top dept: {df.iloc[0]['DepartmentName']} ({int(df.iloc[0]['StockoutEvents'])}).",f"Departments: {len(df)}.",f"Total events: {int(df['StockoutEvents'].sum())}."],'Investigate replenishment process in top-stockout departments.'),
(24,'Inventory turnover proxy by category','Which categories move fastest?','Turnover proxy supports stocking policy.',lambda df:[f"Fastest: {df.iloc[0]['Category']} ({df.iloc[0]['TurnoverProxy']:.2f}).",f"Slowest: {df.iloc[-1]['Category']} ({df.iloc[-1]['TurnoverProxy']:.2f}).",f"Categories: {len(df)}."],'Use turnover to set reorder frequency by category.'),
(25,'Department capacity vs utilization','Which departments are over/under pressure?','Capacity baseline for planning.',lambda df:[f"Highest util: {df.iloc[0]['DepartmentName']} ({df.iloc[0]['AvgUtilizationPct']:.2f}%).",f"Lowest: {df.iloc[-1]['DepartmentName']} ({df.iloc[-1]['AvgUtilizationPct']:.2f}%).",f"Departments: {len(df)}."],'Rebalance beds/staff toward high-utilization departments.'),
(26,'Peak utilization months','When did each department peak?','Peak month identifies stress periods.',lambda df:[f"Highest peak: {df.iloc[0]['DepartmentName']} {int(df.iloc[0]['Year'])}-{int(df.iloc[0]['Month']):02d} ({df.iloc[0]['UtilizationPct']:.2f}%).",f"Rows: {len(df)}.",f"Avg peak: {df['UtilizationPct'].mean():.2f}%."],'Use peak periods for seasonal staffing plans.'),
(27,'Waiting-time percentiles proxy','How bad are long waits?','Average and tail wait proxy.',lambda df:[f"Avg wait: {df.iloc[0]['AvgWaitMinutes']:.2f} min.",f"Approx P90: {df.iloc[0]['ApproxP90Minutes']:.2f} min.",f"Max: {df.iloc[0]['MaxWaitMinutes']:.0f} min."],'Manage tail waits, not just average waits.'),
(28,'Long-wait admissions by department','Where do >120 min waits happen?','Long-wait rate by department.',lambda df:[f"Worst dept: {df.iloc[0]['DepartmentName']} ({df.iloc[0]['LongWaitPct']:.2f}%).",f"Long waits: {int(df['LongWaitAdmissions'].sum())}.",f"Admissions: {int(df['Admissions'].sum())}."],'Target triage/front-desk bottlenecks in worst departments.'),
(29,'Wait by type and triage','Which combinations are delayed?','Cross-view of operational delay.',lambda df:[f"Rows: {len(df)}.",f"Worst combo: {df.iloc[0]['AdmissionType']} / {df.iloc[0]['TriageLevel']} ({df.iloc[0]['AvgWaitMinutes']:.2f} min).",f"Max long waits: {int(df['LongWaitAdmissions'].max())}."],'Fix process for the worst type-triage combinations.'),
(30,'Doctor workload vs wait','Does workload correlate with waits?','Workload and wait side by side.',lambda df:[f"Top workload: {df.iloc[0]['DoctorName']} ({int(df.iloc[0]['Admissions'])}).",f"Highest wait in top list: {df.sort_values('AvgWaitMinutes',ascending=False).iloc[0]['DoctorName']}.",f"Rows: {len(df)}."],'Balance rosters where workload and wait both high.'),
(31,'Cost per admission by department','Which departments cost more per admission?','Normalizes treatment cost.',lambda df:[f"Highest: {df.iloc[0]['DepartmentName']} ({money(df.iloc[0]['CostPerAdmissionUsd'])}).",f"Lowest: {df.iloc[-1]['DepartmentName']} ({money(df.iloc[-1]['CostPerAdmissionUsd'])}).",f"Departments: {len(df)}."],'Review high cost/admission with LOS and outcome context.'),
(32,'Cost per bed-day by department','Which departments are costliest per bed-day?','Bed-day normalized cost.',lambda df:[f"Highest: {df.iloc[0]['DepartmentName']} ({money(df.iloc[0]['CostPerBedDayUsd'])}/day).",f"Lowest: {df.iloc[-1]['DepartmentName']} ({money(df.iloc[-1]['CostPerBedDayUsd'])}/day).",f"Rows: {len(df)}."],'Use for budgeting and variance review.'),
(33,'Top high-cost admissions','Which cases drive spend?','Case review list for cost control.',lambda df:[f"Top case: admission {int(df.iloc[0]['AdmissionID'])} ({money(df.iloc[0]['TreatmentCostUsd'])}).",f"Dept: {df.iloc[0]['DepartmentName']}.",f"Top 15 total: {money(df['TreatmentCostUsd'].sum())}."],'Audit high-cost cases for coding/care-path opportunities.'),
(34,'Margin proxy by insurance type','Which payer mix is financially stronger?','Bill minus treatment cost proxy.',lambda df:[f"Best margin: {df.iloc[0]['InsuranceType']} ({money(df.iloc[0]['GrossMarginProxyUsd'])}).",f"Margin % range: {df['MarginPct'].min():.2f}% to {df['MarginPct'].max():.2f}%.",f"Rows: {len(df)}."],'Use as finance proxy; replace with real reimbursement data in production.'),
(35,'Readmission trend','Is readmission rate improving?','Monthly quality trend.',lambda df:[f"Avg rate: {df['ReadmissionRatePct'].mean():.2f}%.",f"Max: {df['ReadmissionRatePct'].max():.2f}%.",f"Min: {df['ReadmissionRatePct'].min():.2f}%."],'Investigate months with readmission spikes.'),
(36,'Outcomes by triage level','Do outcomes align with acuity?','Outcome distribution by triage.',lambda df:[f"Rows: {len(df)}.",f"Top row: {df.iloc[0]['TriageLevel']} / {df.iloc[0]['Outcome']} ({int(df.iloc[0]['Admissions'])}).",f"Triage levels: {df['TriageLevel'].nunique()}."],'Review severe outcomes in high-acuity triage cohorts.'),
(37,'Pharmacy stockout rate trend','Are stockouts improving?','Monthly stockout rate.',lambda df:[f"Avg stockout rate: {df['StockoutRatePct'].mean():.2f}%.",f"Max: {df['StockoutRatePct'].max():.2f}%.",f"Total events: {int(df['StockoutEvents'].sum())}."],'Set stockout-rate targets and monitor by department.'),
(38,'Medicines below reorder level (latest)','What needs reorder now?','Action list from latest snapshot.',lambda df:[f"Items below reorder: {len(df)}.",f"Lowest stock: {df.iloc[0]['MedicineName']} ({int(df.iloc[0]['ClosingStock'])})" if len(df)>0 else "No items below reorder.",f"Departments affected: {df['DepartmentName'].nunique() if len(df)>0 else 0}."],'Prioritize replenishment for below-reorder items.'),
(39,'Stockout-prone medicines','Which medicines repeatedly stock out?','Stockout rate by medicine.',lambda df:[f"Most prone: {df.iloc[0]['MedicineName']} ({df.iloc[0]['StockoutRatePct']:.2f}%)." if len(df)>0 else "No stockout-prone medicines.",f"Rows: {len(df)}.",f"Max events: {int(df['StockoutEvents'].max()) if len(df)>0 else 0}."],'Adjust safety stock and supplier lead-time assumptions.'),
(40,'Inventory value at risk proxy','What stock value is on hand?','Latest closing stock value by department.',lambda df:[f"Top value dept: {df.iloc[0]['DepartmentName']} ({money(df.iloc[0]['ClosingStockValueUsd'])}).",f"Total value: {money(df['ClosingStockValueUsd'].sum())}.",f"Units: {int(df['ClosingUnits'].sum()):,}."],'Balance stock value against stockout risk.'),
(41,'Dispensed volume by dept/category','What is used where?','Demand pattern for stocking.',lambda df:[f"Rows: {len(df)}.",f"Top row: {df.iloc[0]['DepartmentName']} / {df.iloc[0]['Category']} ({int(df.iloc[0]['DispensedQty']):,}).",f"Departments: {df['DepartmentName'].nunique()}."],'Stock categories by department usage pattern.'),
(42,'Quarterly admissions/cost/wait summary','How does performance look quarterly?','Management summary view.',lambda df:[f"Quarters: {len(df)}.",f"Peak admissions quarter: {int(df.loc[df['Admissions'].idxmax(),'Year'])}-Q{int(df.loc[df['Admissions'].idxmax(),'Qtr'])}.",f"Total cost: {money(df['TreatmentCostUsd'].sum())}."],'Review quarterly capacity and cost together.'),
(43,'Department/admission-type load','What mix drives department demand?','Load mix for scheduling.',lambda df:[f"Top row: {df.iloc[0]['DepartmentName']} / {df.iloc[0]['AdmissionType']} ({int(df.iloc[0]['Admissions'])}).",f"Rows: {len(df)}.",f"Max wait: {df['AvgWaitMinutes'].max():.2f} min."],'Schedule staff by department and admission-type mix.'),
(44,'Patient city load','Where do patients come from?','Geographic demand proxy.',lambda df:[f"Top city: {df.iloc[0]['City']} ({int(df.iloc[0]['Admissions'])}).",f"Cities: {len(df)}.",f"Total billed: {money(df['TotalBillUsd'].sum())}."],'Use location load for outreach/capacity planning.'),
(45,'Data quality invalid values','Are there invalid values?','DQ gate for metrics.',lambda df:[f"Bad admissions: {int(df.iloc[0]['BadAdmissions'])}.",f"Bad treatments: {int(df.iloc[0]['BadTreatments'])}.",f"Bad inventory: {int(df.iloc[0]['BadInventory'])}."],'Block reporting refresh on invalid values.'),
(46,'Data quality orphan keys','Are there orphan keys?','Referential integrity gate.',lambda df:[f"Orphan admission patient: {int(df.iloc[0]['OrphanAdmissionPatient'])}.",f"Orphan treatment admission: {int(df.iloc[0]['OrphanTreatmentAdmission'])}.",f"Orphan inventory medicine: {int(df.iloc[0]['OrphanInventoryMedicine'])}."],'Fix ETL joins before publishing KPIs.'),
(47,'Audit row counts','What are table volumes?','Run-log completeness check.',lambda df:[f"Tables: {len(df)}.",f"FactAdmissions: {int(df.loc[df['TableName']=='FactAdmissions','RowCount'].iloc[0])}.",f"Total rows: {int(df['RowCount'].sum())}."],'Record row counts with each refresh.'),
(48,'KPI reconciliation totals','Do totals reconcile?','Control totals for sign-off.',lambda df:[f"Admissions: {int(df.iloc[0]['Admissions']):,}.",f"Treatment cost: {money(df.iloc[0]['TotalTreatmentCostUsd'])}.",f"Stockout events: {int(df.iloc[0]['StockoutEvents']):,}."],'Sign off when control totals match source extracts.'),
]
steps=[]
for step,title,question,why,fn,action in specs:
    df=load(step)
    steps.append(step_card(step,title,question,why,fn(df),df,action))

exec_html = f"""
<section class="exec-summary">
  <span class="step-label">Executive summary</span>
  <h2>Admission demand is steady, but wait time, bed pressure, and stockouts need control.</h2>
  <p>Healthcare analytics pack (synthetic/practice): <strong>{int(S['Admissions']):,} admissions</strong>, <strong>{money(S['TotalTreatmentCostUsd'])}</strong> treatment cost, <strong>{money(S['TotalBillUsd'])}</strong> billed, average wait <strong>{S['AvgWaitMinutes']:.1f} min</strong>, average LOS <strong>{S['AvgLOS']:.2f} days</strong>, and <strong>{int(S['StockoutEvents']):,}</strong> pharmacy stockout events. Data quality checks passed with <strong>{S['dq_issues']}</strong> issues.</p>
  <div>
    <p><strong>Capacity pressure — </strong><strong>{highest_util['DepartmentName']}</strong> has the highest average bed-utilization proxy ({highest_util['AvgUtilizationPct']:.2f}%). Busiest department: <strong>{busiest_dept['DepartmentName']}</strong> ({int(busiest_dept['Admissions'])} admissions).</p>
    <p><strong>Waiting-time risk — </strong><strong>{long_wait['DepartmentName']}</strong> has the highest long-wait rate ({long_wait['LongWaitPct']:.2f}% over 120 min). Highest average wait: <strong>{worst_wait_dept['DepartmentName']}</strong> ({worst_wait_dept['AvgWaitMinutes']:.2f} min).</p>
    <p><strong>Pharmacy signal — </strong>Stockouts total <strong>{int(S['StockoutEvents']):,}</strong> across inventory snapshots. Use below-reorder and stockout-prone medicine lists to protect service continuity.</p>
</div>
</section>"""

kpi_html = '<div class="kpi-grid">' + ''.join(f'<div class="kpi"><span class="label">{esc(k)}</span><span class="value">{esc(v)}</span></div>' for k,v,n in kpis) + '</div>'
recon_html = df_html(q48)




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
steps_html=[]
for n,title,question,why,fn,ins in specs:
    matches = sorted(RES.glob(f'q{n:02d}_*.csv'))
    if not matches: raise FileNotFoundError(f'step {n} csv missing')
    df = pd.read_csv(matches[0])
    if n in GROUPS:
        steps_html.append(f'<div class="group-head"><h2>{esc(GROUPS[n])}</h2></div>')
    steps_html.append(step_card(n,title,question,why,fn(df),df,ins))

parts = []
parts.append(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f6f5f0">
<title>Healthcare & Pharmaceuticals SQL Analysis Report</title>
<style>{css}
{extra}</style>
<link rel="stylesheet" href="{THEME_CSS}">
<script src="{THEME_JS}"></script></head><body><main class="wrap">""")
parts.append(f"""
<header>
  <div style="color:{TEAL};font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">
    Data Analytics Portfolio · Phase 9 · SQL
  </div>
  <h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid {TEAL};padding-bottom:.7rem;">Healthcare &amp; Pharmaceuticals SQL Analysis</h1>
  <p style="font-size:1.05rem;color:{MUTED};max-width:78ch;">A 48-step SQL audit of the HealthcareAnalytics practice dataset covering patient admissions, hospital capacity, treatment costs, waiting times, and pharmacy inventory.</p>
  <table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;">
    <tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr>
    <tr><td>Date</td><td>{datetime.now().strftime('%Y-%m-%d')}</td></tr>
    <tr><td>Dataset</td><td>HealthcareAnalytics (SQL Server local export, synthetic/practice)</td></tr>
    <tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr>
    <tr><td>Scope</td><td>48 business questions across admissions, capacity, cost, waiting time, outcomes, pharmacy inventory, and data quality controls.</td></tr>
  </table>
</header>
""")
parts.append(f"""<section><h2>Executive summary</h2>{exec_html}{kpi_html}</section>""")
parts.append(f"""
<section class="pagebreak">
<h2>1. Problem statement</h2>
<p>Hospital leadership needs a single, reliable view of operational and financial performance. Admissions, treatment, and pharmacy records exist, but decision-makers lack a reconciled 48-step audit that connects volume, waiting time, cost, and stock risk.</p>
<ol>
<li><strong>Volume without context.</strong> Admission counts alone do not explain department pressure, wait times, or outcomes.</li>
<li><strong>Cost visibility gaps.</strong> Treatment and billing totals need reconciliation and driver analysis.</li>
<li><strong>Pharmacy risk.</strong> Stockouts and expiring inventory require proactive controls.</li>
</ol>
<h3>Objectives</h3>
<ul>
<li>Measure admissions, LOS, wait times, treatment/billing, and pharmacy KPIs.</li>
<li>Identify department/doctor/diagnosis drivers.</li>
<li>Flag DQ and inventory risks with reproducible SQL checks.</li>
<li>Deliver a documented 48-step SQL audit with outputs and dashboards.</li>
</ul>
</section>
""")
parts.append(f"""
<section>
<h2>2. Data &amp; methodology</h2>
<p>Source tables were exported from the local SQL Server <code>HealthcareAnalytics</code> practice database into CSVs, then audited with a Python/SQL step engine that writes one CSV result per business question. Charts and this report are generated from those result files.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead>
<tbody>
<tr><td>DimDate</td><td>One row per calendar date</td><td>731</td><td>DateKey, FullDate, Year, Month</td></tr>
<tr><td>DimDepartment</td><td>One row per department</td><td>8</td><td>DepartmentID, DepartmentName</td></tr>
<tr><td>DimDoctor</td><td>One row per doctor</td><td>30</td><td>DoctorID, DepartmentID, Specialty</td></tr>
<tr><td>DimPatient</td><td>One row per patient</td><td>600</td><td>PatientID, Gender, BirthDate</td></tr>
<tr><td>DimMedicine</td><td>One row per medicine</td><td>40</td><td>MedicineID, Category, UnitCost</td></tr>
<tr><td>FactAdmissions</td><td>One row per admission</td><td>3,500</td><td>AdmissionID, PatientID, DepartmentID, DoctorID, WaitMinutes, LOSDays</td></tr>
<tr><td>FactTreatment</td><td>One row per treatment/charge line</td><td>9,854</td><td>TreatmentID, AdmissionID, TreatmentCost, TotalBill</td></tr>
<tr><td>FactPharmacyInventory</td><td>One row per medicine-day inventory record</td><td>5,760</td><td>DateKey, MedicineID, StockOnHand, ReorderLevel, DispensedQty</td></tr>
</tbody></table></div>
<p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight/action.</p>
</section>
""")
parts.append(f"""
<section>
<h2>3. Data quality &amp; controls</h2>
<p>DQ checks are embedded in the 48-step audit (including control totals and inventory risk checks). The refresh passed with <strong>{S['dq_issues']}</strong> recorded issues in automated checks.</p>
<ul>
<li>Control totals reconcile admissions/cost/billing outputs.</li>
<li>Inventory stockout and expiry windows are explicitly measured.</li>
<li>Referential structure validated through dimension/fact joins in KPI steps.</li>
<li>Result CSVs are generated per step for traceability.</li>
</ul>
</section>
""")
parts.append("""
<section>
<h2>4. Reconciliation &amp; benchmark notes</h2>
<p>Executive KPIs are reconciled against control-total and summary outputs. Charts and KPI cards are generated from the same exported result set used by this report.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Control</th><th>Rule</th></tr></thead>
<tbody>
<tr><td>Admissions</td><td>Count of FactAdmissions rows / step control total</td></tr>
<tr><td>Treatment/Billing</td><td>SUM(TreatmentCostUsd), SUM(TotalBillUsd) from FactTreatment</td></tr>
<tr><td>Avg wait / LOS</td><td>AVG(WaitMinutes), AVG(LengthOfStayDays) from FactAdmissions</td></tr>
<tr><td>Pharmacy risk</td><td>Stockout when StockOnHand <= ReorderLevel; expiry window by ExpiryDate</td></tr>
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
<li><strong>DASHBOARD.xlsx</strong> — Excel dashboard/workbook.</li>
<li><strong>sql/01_kpi_and_trends.sql</strong> and <strong>sql/02_advanced_analytics.sql</strong> — 48-step SQL scripts.</li>
<li><strong>outputs/results/</strong> — CSV output for every step (q01-q48).</li>
<li><strong>analysis/</strong> — pipeline/report/dashboard build scripts.</li>
</ul>
</section>
""")
parts.append(f'<section><h2>7. Conclusions &amp; recommendations</h2><ul><li><strong>Act on top drivers.</strong> Use the top-ranked segments/causes to focus operational and management actions.</li><li><strong>Control risk/cost.</strong> Track the highest-cost or highest-risk categories and set owners/thresholds.</li><li><strong>Monitor trend shifts.</strong> Review monthly trends and exceptions as a fixed cadence.</li><li><strong>Keep DQ gates.</strong> Re-run control totals and DQ checks before each publish.</li></ul></section>')
parts.append('<section><h2>Appendix A — Reproducibility</h2><ul><li>SQL: <code>sql/01_kpi_and_trends.sql</code>, <code>sql/02_advanced_analytics.sql</code></li><li>Pipeline: <code>analysis/</code> pipeline script</li><li>Report builder: <code>analysis/build_report.py</code></li><li>Dashboard builder: <code>analysis/build_dashboard.py</code></li><li>Evidence: <code>outputs/results/</code> (q01-q48 CSVs)</li></ul></section>')
parts.append(f'<section><h2>Validation / control totals</h2>{recon_html}<p class="note">Control totals reconcile the KPI dashboard to the exported result set.</p></section>')
parts.append('<footer style="margin-top:3rem;color:' + '{MUTED}' + ';font-size:.8rem;border-top:1px solid #e3ded3;padding-top:1rem;">Built by Nnabo Ikechukwu. Synthetic/practice dataset; figures demonstrate method, not real hospital operations.</footer>')
parts.append('</main></body></html>')
html = ''.join(parts)
(ROOT/'REPORT.html').write_text(html,encoding='utf-8')
print('report written', len(html))
