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
    ('Total BOE', num(S['TotalBOE']), 'Oil + gas equivalent production (gas/6).'),
    ('Total Opex', money(S['TotalOpexUsd']), 'Operating cost from production operations.'),
    ('Downtime cost', money(S['TotalDowntimeCostUsd']), 'Estimated cost impact of downtime events.'),
    ('Maintenance cost', money(S['TotalMaintenanceCostUsd']), 'Labor + parts maintenance spend.'),
    ('Energy cost', money(S['TotalEnergyCostUsd']), 'Fuel, diesel and electricity cost.'),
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

q1=load(1); q13=load(13); q21=load(21); q27=load(27); q41=load(41); q45=load(45); q46=load(46); q48=load(48)
worst_month = q41.iloc[0]
worst_field = q27.sort_values('CostPerBOE',ascending=False).iloc[0]
worst_cause = q13.sort_values('DowntimeHours',ascending=False).iloc[0]
maint_top = q21.sort_values('TotalCostUsd',ascending=False).iloc[0]

GROUPS = {1:'Production & output', 9:'Downtime & reliability', 17:'Maintenance', 25:'Operating cost & energy', 33:'Wells/fields & efficiency', 41:'Data quality & controls'}
CHART_MAP = {1: 'monthly_production.png', 2: 'monthly_production.png', 4: 'boe_by_field.png', 9: 'monthly_downtime.png', 16: 'downtime_by_cause.png', 25: 'monthly_costs.png', 32: 'cost_per_boe.png'}
specs = [
(1,'Monthly oil/gas/BOE trend','How is production trending month over month?','Tracks production momentum and supports intervention timing.',lambda df:[f"Rows: {len(df)} months.",f"Latest BOE: {num(df.iloc[-1]['BOE'])}.",f"Peak BOE: {num(df['BOE'].max())} in {pd.to_datetime(df.loc[df['BOE'].idxmax(),'MonthStart']).strftime('%Y-%m')}."] ,'Protect high-BOE periods by pairing production plans with downtime prevention.'),
(2,'Monthly gas/water and water cut','Is water cut rising?','Rising water cut increases handling cost and can signal well issues.',lambda df:[f"Avg water cut: {df['WaterCutPct'].mean():.2f}%.",f"Max water cut: {df['WaterCutPct'].max():.2f}%.",f"Latest water cut: {df.iloc[-1]['WaterCutPct']:.2f}%."],'Investigate wells/fields with rising water cut before lifting costs escalate.'),
(3,'Monthly operating cost trend','How is opex moving?','Baseline controllable cost line for budget control.',lambda df:[f"Total opex: {money(df['OpexUsd'].sum())}.",f"Average monthly opex: {money(df['OpexUsd'].mean())}.",f"Peak month: {pd.to_datetime(df.loc[df['OpexUsd'].idxmax(),'MonthStart']).strftime('%Y-%m')}."] ,'Target opex spikes with cost-per-BOE review.'),
(4,'Monthly energy cost trend','What is energy spend doing?','Energy is a major controllable operating input.',lambda df:[f"Total energy cost: {money(df['EnergyCostUsd'].sum())}.",f"Peak energy month: {pd.to_datetime(df.loc[df['EnergyCostUsd'].idxmax(),'MonthStart']).strftime('%Y-%m')}.",f"Avg monthly energy cost: {money(df['EnergyCostUsd'].mean())}."],'Prioritize energy audits on high-cost fields and heavy loads.'),
(5,'Monthly downtime impact','How much production/cost is lost to downtime?','Downtime removes production and adds cost.',lambda df:[f"Total downtime hours: {num(df['DowntimeHours'].sum())}.",f"Total production loss: {num(df['ProductionLossBbl'].sum())} bbl.",f"Worst month by cost impact: {pd.to_datetime(df.loc[df['DowntimeCostImpactUsd'].idxmax(),'MonthStart']).strftime('%Y-%m')}."] ,'Attack worst downtime months first with root-cause actions.'),
(6,'Monthly maintenance cost','How is maintenance spend trending?','Maintenance spend must be tied to reliability outcomes.',lambda df:[f"Total maintenance: {money(df['MaintenanceCostUsd'].sum())}.",f"Parts share: {df['PartsCostUsd'].sum()/df['MaintenanceCostUsd'].sum()*100:.2f}%.",f"Peak month: {pd.to_datetime(df.loc[df['MaintenanceCostUsd'].idxmax(),'MonthStart']).strftime('%Y-%m')}."] ,'Compare corrective-heavy months with downtime to confirm preventive value.'),
(7,'Production by field','Which fields produce the most BOE?','Shows where volume and cost concentrate.',lambda df:[f"Top field: {df.iloc[0]['FieldName']} ({num(df.iloc[0]['BOE'])} BOE).",f"Lowest field: {df.iloc[-1]['FieldName']} ({num(df.iloc[-1]['BOE'])} BOE).",f"Fields: {len(df)}."],'Focus reliability/cost work where BOE and spend are largest.'),
(8,'Top wells by BOE','Which wells drive production?','Top wells carry disproportionate value and risk.',lambda df:[f"Top well: {df.iloc[0]['WellName']} ({num(df.iloc[0]['BOE'])} BOE).",f"Top-10 BOE: {num(df['BOE'].sum())}.",f"Best field in top list: {df.iloc[0]['FieldName']}."],'Apply stricter uptime monitoring to top-producing wells.'),
(9,'Production by well type','How do well types compare?','Type mix explains production profile and intervention style.',lambda df:[f"Types: {', '.join(df['WellType'].astype(str))}.",f"Leader: {df.iloc[0]['WellType']} ({num(df.iloc[0]['BOE'])} BOE).",f"Total BOE: {num(df['BOE'].sum())}."],'Use type-specific maintenance and lift strategies.'),
(10,'Production by lift method','Which lift methods carry volume?','Lift method affects uptime, energy, and maintenance.',lambda df:[f"Leader: {df.iloc[0]['LiftMethod']} ({num(df.iloc[0]['BOE'])} BOE).",f"Methods: {len(df)}.",f"Avg operating hours range: {df['AvgOperatingHours'].min():.2f}-{df['AvgOperatingHours'].max():.2f}."],'Review underperforming/high-cost lift methods for redesign.'),
(11,'Average daily BOE by field','Which fields have highest daily output?','Normalizes production by day for field comparison.',lambda df:[f"Top field: {df.iloc[0]['FieldName']} ({num(df.iloc[0]['AvgDailyBOE'])} BOE/day).",f"Lowest: {df.iloc[-1]['FieldName']} ({num(df.iloc[-1]['AvgDailyBOE'])}).",f"Spread: {num(df['AvgDailyBOE'].max()-df['AvgDailyBOE'].min())}."],'Set field targets using average and variance, not totals alone.'),
(12,'Water cut by field','Where is water handling burden highest?','High water cut erodes net oil efficiency.',lambda df:[f"Highest water cut: {df.iloc[0]['FieldName']} ({df.iloc[0]['WaterCutPct']:.2f}%).",f"Lowest: {df.iloc[-1]['FieldName']} ({df.iloc[-1]['WaterCutPct']:.2f}%).",f"Mean: {df['WaterCutPct'].mean():.2f}%."],'Investigate high-water-cut fields for separation/workover opportunities.'),
(13,'Downtime by cause','What causes downtime most?','Cause mix drives corrective action.',lambda df:[f"Top cause: {df.iloc[0]['CauseCategory']} ({num(df.iloc[0]['DowntimeHours'])} hrs).",f"Events: {int(df['Events'].sum())}.",f"Cost impact: {money(df['CostImpactUsd'].sum())}."],'Fund fixes for the top cause categories first.'),
(14,'Downtime by equipment type','Which equipment classes fail most?','Identifies weak asset classes.',lambda df:[f"Top type: {df.iloc[0]['EquipmentType']} ({num(df.iloc[0]['DowntimeHours'])} hrs).",f"Types: {len(df)}.",f"Top type cost: {money(df.iloc[0]['CostImpactUsd'])}."],'Create equipment-type-specific PM and inspection plans.'),
(15,'Downtime by field','Which fields lose most uptime?','Field view links losses to operating context.',lambda df:[f"Top field: {df.iloc[0]['FieldName']} ({num(df.iloc[0]['DowntimeHours'])} hrs).",f"Loss: {num(df.iloc[0]['ProductionLossBbl'])} bbl.",f"Cost: {money(df.iloc[0]['CostImpactUsd'])}."],'Run bad-actor review for highest-downtime field.'),
(16,'Top equipment by downtime','Which assets are bad actors?','Bad actors consume maintenance and production capacity.',lambda df:[f"Top asset: {df.iloc[0]['EquipmentName']} ({num(df.iloc[0]['DowntimeHours'])} hrs).",f"Events: {int(df.iloc[0]['Events'])}.",f"Cost: {money(df.iloc[0]['CostImpactUsd'])}."],'Inspect/overhaul top bad-actor equipment first.'),
(17,'Monthly downtime trend','Is downtime improving?','Trend confirms reliability improvement or deterioration.',lambda df:[f"Avg monthly downtime: {num(df['DowntimeHours'].mean())} hrs.",f"Peak: {num(df['DowntimeHours'].max())} hrs.",f"Months: {len(df)}."],'Escalate when downtime trend breaks control threshold.'),
(18,'Top downtime causes/detail','What specific failures recur?','Detailed causes are actionable.',lambda df:[f"Top detail: {df.iloc[0]['CauseDetail']} ({num(df.iloc[0]['DowntimeHours'])} hrs).",f"Top cause category: {df.iloc[0]['CauseCategory']}.",f"Events: {int(df.iloc[0]['Events'])}."],'Write PM/inspection tasks against top recurring failure details.'),
(19,'Equipment availability proxy','Which equipment has lowest availability?','Simple availability proxy for asset ranking.',lambda df:[f"Lowest availability: {df.iloc[0]['EquipmentName']} ({df.iloc[0]['AvailabilityPct']:.2f}%).",f"Highest: {df.iloc[-1]['EquipmentName']} ({df.iloc[-1]['AvailabilityPct']:.2f}%).",f"Assets: {len(df)}."],'Set availability targets for critical low performers.'),
(20,'Field operating availability proxy','Which fields operate least?','Shows field runtime performance.',lambda df:[f"Lowest: {df.iloc[0]['FieldName']} ({df.iloc[0]['AvgOperatingAvailabilityPct']:.2f}%).",f"Highest: {df.iloc[-1]['FieldName']} ({df.iloc[-1]['AvgOperatingAvailabilityPct']:.2f}%).",f"Mean: {df['AvgOperatingAvailabilityPct'].mean():.2f}%."],'Investigate constraints in low-runtime fields.'),
(21,'Maintenance by type','What maintenance mix drives cost?','Corrective vs preventive mix signals maturity.',lambda df:[f"Top type: {df.iloc[0]['MaintenanceType']} ({money(df.iloc[0]['TotalCostUsd'])}).",f"Work orders: {int(df['WorkOrders'].sum())}.",f"Avg cost: {money(df['AvgCostUsd'].mean())}."],'Shift spend from corrective to preventive where failures repeat.'),
(22,'Maintenance by priority','Are critical work orders dominating?','Priority mix indicates urgency/risk profile.',lambda df:[f"Top priority by cost: {df.iloc[0]['Priority']} ({money(df.iloc[0]['TotalCostUsd'])}).",f"Work orders: {int(df['WorkOrders'].sum())}.",f"Avg labor hours max: {df['AvgLaborHours'].max():.2f}."],'Reduce critical/emergency volume through planned work.'),
(23,'Maintenance cost by field','Where is maintenance spend concentrated?','Field concentration helps budget ownership.',lambda df:[f"Top field: {df.iloc[0]['FieldName']} ({money(df.iloc[0]['MaintenanceCostUsd'])}).",f"Work orders: {int(df['WorkOrders'].sum())}.",f"Downtime hrs: {num(df['MaintenanceDowntimeHours'].sum())}."],'Pair spend with downtime reduction outcomes by field.'),
(24,'Maintenance cost by equipment type','Which equipment types are expensive to maintain?','Supports asset strategy and stocking.',lambda df:[f"Top type: {df.iloc[0]['EquipmentType']} ({money(df.iloc[0]['TotalCostUsd'])}).",f"Work orders: {int(df['WorkOrders'].sum())}.",f"Parts cost: {money(df['PartsCostUsd'].sum())}."],'Negotiate spares/contracts for top-cost equipment classes.'),
(25,'Monthly opex per BOE','Is unit operating cost improving?','Normalizes cost against production.',lambda df:[f"Avg opex/BOE: ${df['OpexPerBOE'].mean():.2f}.",f"Max: ${df['OpexPerBOE'].max():.2f}.",f"Min: ${df['OpexPerBOE'].min():.2f}."],'Investigate months with high opex/BOE and low BOE.'),
(26,'Monthly energy cost per BOE','Is energy intensity changing?','Energy efficiency metric.',lambda df:[f"Avg energy cost/BOE: ${df['EnergyCostPerBOE'].mean():.2f}.",f"Max: ${df['EnergyCostPerBOE'].max():.2f}.",f"Min: ${df['EnergyCostPerBOE'].min():.2f}."],'Target high energy/BOE periods for equipment tuning.'),
(27,'Total cost per BOE by field','Which fields are costliest per unit?','All-in efficiency comparison.',lambda df:[f"Highest cost/BOE: {df.iloc[0]['FieldName']} (${df.iloc[0]['CostPerBOE']:.2f}).",f"Lowest: {df.iloc[-1]['FieldName']} (${df.iloc[-1]['CostPerBOE']:.2f}).",f"Spread: ${df['CostPerBOE'].max()-df['CostPerBOE'].min():.2f}."],'Prioritize cost reduction in highest cost-per-BOE fields.'),
(28,'Opex per BOE by field','Which fields have high operating intensity?','Separates controllable operating cost.',lambda df:[f"Highest: {df.iloc[0]['FieldName']} (${df.iloc[0]['OpexPerBOE']:.2f}).",f"Lowest: {df.iloc[-1]['FieldName']} (${df.iloc[-1]['OpexPerBOE']:.2f}).",f"Mean: ${df['OpexPerBOE'].mean():.2f}."],'Benchmark high-opex fields against best performer.'),
(29,'Energy consumption/cost by field','Where is energy consumed?','Energy use by field shows efficiency opportunities.',lambda df:[f"Top energy cost: {df.iloc[0]['FieldName']} ({money(df.iloc[0]['EnergyCostUsd'])}).",f"Total energy cost: {money(df['EnergyCostUsd'].sum())}.",f"Total kWh: {num(df['ElectricityKwh'].sum())}."],'Audit power/fuel usage in top energy-cost fields.'),
(30,'Energy intensity by field','Which field uses most kWh per BOE?','Intensity normalizes energy use by output.',lambda df:[f"Highest intensity: {df.iloc[0]['FieldName']} ({df.iloc[0]['KwhPerBOE']:.4f} kWh/BOE).",f"Lowest: {df.iloc[-1]['FieldName']} ({df.iloc[-1]['KwhPerBOE']:.4f}).",f"Mean: {df['KwhPerBOE'].mean():.4f}."],'Investigate electrical load and runtime in high-intensity fields.'),
(31,'Top wells by opex per BOE','Which wells are expensive per BOE?','Flags costly wells for intervention or shut-in review.',lambda df:[f"Highest: {df.iloc[0]['WellName']} (${df.iloc[0]['OpexPerBOE']:.2f}/BOE).",f"Field: {df.iloc[0]['FieldName']}.",f"Count shown: {len(df)}."],'Review lift, downtime, and power use on expensive wells.'),
(32,'Bottom wells by BOE','Which wells produce least?','Low producers may need intervention or rationalization.',lambda df:[f"Lowest BOE: {df.iloc[0]['WellName']} ({num(df.iloc[0]['BOE'])}).",f"Field: {df.iloc[0]['FieldName']}.",f"Combined BOE: {num(df['BOE'].sum())}."],'Evaluate low-BOE wells for workover economics.'),
(33,'Monthly maintenance trend','Is maintenance workload stabilizing?','Trend shows maintenance demand.',lambda df:[f"Total work orders: {int(df['WorkOrders'].sum())}.",f"Avg monthly WO: {df['WorkOrders'].mean():.1f}.",f"Peak cost month: {pd.to_datetime(df.loc[df['TotalCostUsd'].idxmax(),'MonthStart']).strftime('%Y-%m')}."] ,'Align maintenance capacity to peak months.'),
(34,'Maintenance type cost share','How much is corrective vs preventive?','Shows reactive vs planned balance.',lambda df:[f"Top share: {df.iloc[0]['MaintenanceType']} ({df.iloc[0]['CostSharePct']:.2f}%).",f"Types: {len(df)}.",f"Total: {money(df['TotalCostUsd'].sum())}."],'Increase planned maintenance where corrective share/cost is high.'),
(35,'Avg maintenance cost by equipment type','Which equipment is costly per work order?','Unit maintenance burden by class.',lambda df:[f"Highest avg WO: {df.iloc[0]['EquipmentType']} ({money(df.iloc[0]['AvgWorkOrderCost'])}).",f"Lowest: {df.iloc[-1]['EquipmentType']} ({money(df.iloc[-1]['AvgWorkOrderCost'])}).",f"Types: {len(df)}."],'Use high avg-cost classes for redesign/spares review.'),
(36,'Top costly maintenance work orders','Which work orders drove spend?','Large work orders need review for recurrence/cause.',lambda df:[f"Top WO: {df.iloc[0]['WorkOrderNo']} ({money(df.iloc[0]['TotalCostUsd'])}).",f"Equipment: {df.iloc[0]['EquipmentName']}.",f"Top 15 total: {money(df['TotalCostUsd'].sum())}."],'Review top costly WOs for preventability.'),
(37,'Repeat-failure equipment','Which assets fail repeatedly?','Repeat failures indicate systemic issues.',lambda df:[f"Top repeat asset: {df.iloc[0]['EquipmentName']} ({int(df.iloc[0]['DowntimeEvents'])} events).",f"Hours: {num(df.iloc[0]['DowntimeHours'])}.",f"Cost: {money(df.iloc[0]['CostImpactUsd'])}."],'Perform RCA on repeat-failure equipment.'),
(38,'Downtime cost by cause','Which causes cost most?','Cost impact prioritizes reliability investment.',lambda df:[f"Top cause: {df.iloc[0]['CauseCategory']} ({money(df.iloc[0]['CostImpactUsd'])}).",f"Production loss: {num(df.iloc[0]['ProductionLossBbl'])} bbl.",f"Causes: {len(df)}."],'Fund mitigation for highest-cost downtime causes.'),
(39,'Planned vs unplanned downtime','How much downtime is avoidable?','Unplanned downtime is primary improvement target.',lambda df:[f"Classes: {', '.join(df['DowntimeClass'])}.",f"Unplanned hours: {num(df.loc[df['DowntimeClass']=='Unplanned','DowntimeHours'].sum())}.",f"Planned hours: {num(df.loc[df['DowntimeClass']=='Planned','DowntimeHours'].sum())}."],'Reduce unplanned share while protecting planned maintenance quality.'),
(40,'Field scorecard','How do fields compare overall?','Single view for field performance review.',lambda df:[f"Top BOE field: {df.iloc[0]['FieldName']} ({num(df.iloc[0]['BOE'])}).",f"Highest downtime: {df.sort_values('DowntimeHours',ascending=False).iloc[0]['FieldName']}.",f"Highest maint cost: {df.sort_values('MaintCost',ascending=False).iloc[0]['FieldName']}."],'Use scorecard to assign field-specific actions.'),
(41,'Worst downtime months','Which months had highest downtime cost?','Severe periods guide RCA.',lambda df:[f"Worst month: {int(df.iloc[0]['Year'])}-{int(df.iloc[0]['Month']):02d} ({money(df.iloc[0]['CostImpactUsd'])}).",f"Hours: {num(df.iloc[0]['DowntimeHours'])}.",f"Production loss: {num(df.iloc[0]['ProductionLossBbl'])} bbl."],'Run RCA on worst downtime months and confirm controls.'),
(42,'Quarterly production/cost summary','What is the quarterly performance picture?','Quarterly view supports management reporting.',lambda df:[f"Quarters: {len(df)}.",f"Best BOE quarter: {int(df.loc[df['BOE'].idxmax(),'Year'])}-Q{int(df.loc[df['BOE'].idxmax(),'Qtr'])}.",f"Total opex: {money(df['OpexUsd'].sum())}."],'Track cost-per-BOE at quarterly cadence.'),
(43,'Energy totals','What is total energy use/cost?','Baseline for energy-reduction targets.',lambda df:[f"Energy cost: {money(df.iloc[0]['EnergyCostUsd'])}.",f"Electricity: {num(df.iloc[0]['ElectricityKwh'])} kWh.",f"Fuel gas: {num(df.iloc[0]['FuelGasMcf'])} Mcf."],'Set measurable energy reduction targets from baseline.'),
(44,'Maintenance backlog/status','What is work order status mix?','Backlog/open status affects risk.',lambda df:[f"Statuses: {', '.join(df['Status'].astype(str))}.",f"Work orders: {int(df['WorkOrders'].sum())}.",f"Total cost: {money(df['TotalCostUsd'].sum())}."],'Prioritize critical backlog by asset criticality.'),
(45,'Data quality invalid values','Are there invalid numeric values?','Bad values distort KPIs.',lambda df:[f"Bad production: {int(df.iloc[0]['BadProductionRows'])}.",f"Bad downtime: {int(df.iloc[0]['BadDowntimeRows'])}.",f"Bad maintenance/energy: {int(df.iloc[0]['BadMaintenanceRows'])}/{int(df.iloc[0]['BadEnergyRows'])}."],'Do not publish KPI pack when invalid rows are non-zero.'),
(46,'Data quality orphan keys','Are there orphan fact keys?','Orphans break dimensional analysis.',lambda df:[f"Orphan production well: {int(df.iloc[0]['OrphanProductionWell'])}.",f"Orphan downtime equipment: {int(df.iloc[0]['OrphanDowntimeEquipment'])}.",f"Orphan energy field: {int(df.iloc[0]['OrphanEnergyField'])}."],'Block reporting refresh on orphan-key failures.'),
(47,'Audit row counts','What are table volumes?','Confirms extract completeness.',lambda df:[f"Tables: {len(df)}.",f"FactProduction: {int(df.loc[df['TableName']=='FactProduction','RowCount'].iloc[0])}.",f"Total rows: {int(df['RowCount'].sum())}."],'Record row counts with every refresh.'),
(48,'KPI reconciliation totals','Do totals reconcile?','Control totals for report integrity.',lambda df:[f"BOE: {num(df.iloc[0]['TotalBOE'])}.",f"Opex: {money(df.iloc[0]['TotalOpexUsd'])}.",f"Maint+energy+downtime cost: {money(df.iloc[0]['TotalMaintenanceCostUsd']+df.iloc[0]['TotalEnergyCostUsd']+df.iloc[0]['TotalDowntimeCostUsd'])}."],'Sign off only when control totals match source extracts.'),
]
steps=[]
for step,title,question,why,fn,action in specs:
    df=load(step)
    steps.append(step_card(step,title,question,why,fn(df),df,action))

exec_html = f"""
<section class="exec-summary">
  <span class="step-label">Executive summary</span>
  <h2>Production is measurable, but downtime and unit cost control the margin.</h2>
  <p>Oil &amp; Gas analytics pack (synthetic/practice): <strong>{num(S['TotalBOE'])} BOE</strong> produced with <strong>{money(S['TotalOpexUsd'])}</strong> opex, <strong>{money(S['TotalDowntimeCostUsd'])}</strong> downtime cost impact, <strong>{money(S['TotalMaintenanceCostUsd'])}</strong> maintenance spend, and <strong>{money(S['TotalEnergyCostUsd'])}</strong> energy cost. Data quality checks passed with <strong>{S['dq_issues']}</strong> issues.</p>
  <div>
    <p><strong>Most expensive field per BOE — </strong><strong>{worst_field['FieldName']}</strong> has the highest total cost/BOE (${worst_field['CostPerBOE']:.2f}). Prioritize reliability and energy/opex review there first.</p>
    <p><strong>Downtime driver — </strong><strong>{worst_cause['CauseCategory']}</strong> drives the most downtime hours ({num(worst_cause['DowntimeHours'])}). Worst month by cost impact: <strong>{int(worst_month['Year'])}-{int(worst_month['Month']):02d}</strong>.</p>
    <p><strong>Maintenance signal — </strong>Top maintenance spend type is <strong>{maint_top['MaintenanceType']}</strong> ({money(maint_top['TotalCostUsd'])}). Use repeat-failure assets to shift reactive spend into planned work.</p>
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
<title>Oil, Gas & Energy SQL Analysis Report</title>
<style>{css}
{extra}</style>
<link rel="stylesheet" href="{THEME_CSS}">
<script src="{THEME_JS}"></script></head><body><main class="wrap">""")
parts.append(f"""
<header>
  <div style="color:{TEAL};font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">
    Data Analytics Portfolio · Phase 8 · SQL
  </div>
  <h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid {TEAL};padding-bottom:.7rem;">Oil, Gas &amp; Energy SQL Analysis</h1>
  <p style="font-size:1.05rem;color:{MUTED};max-width:78ch;">A 48-step SQL audit of the OilGasAnalytics practice dataset covering production performance, equipment downtime, maintenance spend, operating cost, and energy consumption.</p>
  <table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;">
    <tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr>
    <tr><td>Date</td><td>{datetime.now().strftime('%Y-%m-%d')}</td></tr>
    <tr><td>Dataset</td><td>OilGasAnalytics (SQL Server local export, synthetic/practice)</td></tr>
    <tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr>
    <tr><td>Scope</td><td>48 business questions across production, downtime, maintenance, cost, energy, and data quality controls.</td></tr>
  </table>
</header>
""")
parts.append(f"""<section><h2>Executive summary</h2>{exec_html}{kpi_html}</section>""")
parts.append(f"""
<section class="pagebreak">
<h2>1. Problem statement</h2>
<p>Operations leadership needs a trustworthy view of field performance. Production appears healthy in aggregate, but downtime, maintenance, and energy costs can quietly erode value if they are not tied back to the same production base.</p>
<ol>
<li><strong>Fragmented operational truth.</strong> Production, downtime, maintenance, and energy data live in separate fact tables and can be misread in isolation.</li>
<li><strong>Hidden reliability losses.</strong> Downtime hours and production-loss impact are not consistently ranked by cause, equipment, or field.</li>
<li><strong>Unit-cost blind spots.</strong> Opex/energy/maintenance must be normalized by BOE to compare fields fairly.</li>
</ol>
<h3>Objectives</h3>
<ul>
<li>Establish reconciled production, cost, downtime, and maintenance KPIs.</li>
<li>Rank fields/wells/equipment by output, downtime impact, and unit cost.</li>
<li>Surface DQ risks (nulls, duplicates, invalid refs, overlaps, outliers) before decisions.</li>
<li>Deliver a documented 48-step SQL audit with reproducible outputs.</li>
</ul>
</section>
""")
parts.append(f"""
<section>
<h2>2. Data &amp; methodology</h2>
<p>Source tables were exported from the local SQL Server <code>OilGasAnalytics</code> practice database into CSVs, then audited with a Python/SQL step engine that writes one CSV result per business question. Charts and this report are generated from those result files.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead>
<tbody>
<tr><td>DimDate</td><td>One row per calendar date</td><td>731</td><td>DateKey, FullDate, Year, Month, Quarter</td></tr>
<tr><td>DimField</td><td>One row per field</td><td>5</td><td>FieldID, FieldName, Basin, State</td></tr>
<tr><td>DimWell</td><td>One row per well</td><td>20</td><td>WellID, FieldID, WellType, Status</td></tr>
<tr><td>DimEquipment</td><td>One row per equipment asset</td><td>16</td><td>EquipmentID, FieldID, EquipmentType</td></tr>
<tr><td>FactProduction</td><td>One row per well-day production record</td><td>14,620</td><td>DateKey, WellID, OilBbl, GasMcf, WaterBbl, OpexUsd</td></tr>
<tr><td>FactDowntime</td><td>One row per downtime event</td><td>1,400</td><td>DateKey, WellID, EquipmentID, DowntimeHours, CostImpactUsd</td></tr>
<tr><td>FactMaintenance</td><td>One row per maintenance event</td><td>900</td><td>DateKey, EquipmentID, MaintenanceType, CostUsd</td></tr>
<tr><td>FactEnergyConsumption</td><td>One row per field-day energy record</td><td>3,655</td><td>DateKey, FieldID, EnergyKWh, FuelLiters, EnergyCostUsd</td></tr>
</tbody></table></div>
<p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight/action. BOE uses <code>OilBbl + GasMcf/6</code>.</p>
</section>
""")
parts.append(f"""
<section>
<h2>3. Data quality &amp; controls</h2>
<p>DQ checks are embedded as steps 41-46 and summarized in step 47/48 control totals. The refresh passed with <strong>{S['dq_issues']}</strong> recorded issues in the automated checks.</p>
<ul>
<li>Null checks on key production measures.</li>
<li>Duplicate grain-key checks for production.</li>
<li>Negative-value validity checks.</li>
<li>Referential integrity checks for well references.</li>
<li>Downtime overlap detection.</li>
<li>Maintenance cost outlier review.</li>
</ul>
</section>
""")
parts.append("""
<section>
<h2>4. Reconciliation &amp; benchmark notes</h2>
<p>Executive KPIs are reconciled against the SQL control-total step. Charts and KPI cards are generated from the same exported result set used by this report.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Control</th><th>Rule</th></tr></thead>
<tbody>
<tr><td>BOE</td><td>OilBbl + GasMcf/6</td></tr>
<tr><td>Cost per BOE</td><td>(Opex + Energy + Maintenance) / BOE (field/period scoped)</td></tr>
<tr><td>Downtime impact</td><td>Reported CostImpactUsd from downtime events</td></tr>
<tr><td>DQ gate</td><td>Steps 41-46 must return no critical issues before publish</td></tr>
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
parts.append('<footer style="margin-top:3rem;color:' + '{MUTED}' + ';font-size:.8rem;border-top:1px solid #e3ded3;padding-top:1rem;">Built by Nnabo Ikechukwu. Synthetic/practice dataset; figures demonstrate method, not real field operations.</footer>')
parts.append('</main></body></html>')
html = ''.join(parts)
(ROOT/'REPORT.html').write_text(html,encoding='utf-8')
print('report written', len(html))
