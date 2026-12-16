from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'outputs'; RES=OUT/'results'
S = json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
R = {int(k):v for k,v in S['results_index'].items()}

def load(i): return pd.read_csv(RES/f"q{i:02d}_{R[i]}.csv")

def money(x):
    x=float(x); a=abs(x); s='-' if x<0 else ''
    if a>=1e6: return f"{s}${a/1e6:.2f}m"
    if a>=1e3: return f"{s}${a/1e3:.1f}k"
    return f"{s}${a:,.0f}"

kpis=[('Admissions',f"{int(S['Admissions']):,}"),('Treatment Cost',money(S['TotalTreatmentCostUsd'])),('Total Bill',money(S['TotalBillUsd'])),('Avg Wait (min)',f"{S['AvgWaitMinutes']:.1f}"),('Avg LOS (days)',f"{S['AvgLOS']:.2f}"),('Stockout Events',f"{int(S['StockoutEvents']):,}")]
trend=load(1); trend['Month']=pd.to_datetime(trend['MonthStart']).dt.strftime('%Y-%m')
dept=load(6); util=load(25); waits=load(28); meds=load(38); stock=load(22)

def table(df,cols=None,n=10):
    df=df.head(n).copy()
    if cols: df=df[cols]
    head=''.join(f'<th>{c}</th>' for c in df.columns)
    body=''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in df.itertuples(index=False,name=None))
    return f'<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'

css = """
body{margin:0;font:15px/1.5 'Aptos','Segoe UI',Arial,sans-serif;background:var(--bg);color:var(--text)}
.wrap{max-width:1200px;margin:0 auto;padding:18px}
h1{margin:0;font:700 30px/1.2 Georgia,serif} .sub{color:var(--muted);margin:6px 0 14px}
.kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin:14px 0}
.kpi{background:var(--surface);border:1px solid var(--line);padding:12px} .kpi .l{font:700 10px/1.2 'Aptos',sans-serif;color:var(--muted);text-transform:uppercase;letter-spacing:.08em} .kpi .v{font:700 24px/1.1 Georgia,serif;color:var(--accent);margin-top:6px}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.panel{background:var(--surface);border:1px solid var(--line);padding:14px} .panel h2{margin:0 0 8px;font:700 18px Georgia,serif}
table{width:100%;border-collapse:collapse;font-size:12px} th,td{padding:6px 7px;border-bottom:1px solid var(--line);text-align:left} th{background:var(--surface2);font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
.note{margin-top:12px;color:var(--muted);font-size:12px}
@media(max-width:900px){.kpis{grid-template-columns:repeat(3,1fr)}.grid{grid-template-columns:1fr}}
"""
kpi_html=''.join(f"<div class='kpi'><div class='l'>{k}</div><div class='v'>{v}</div></div>" for k,v in kpis)
html=f"""<!doctype html><html lang='en'><head><meta charset='utf-8'/><meta name='viewport' content='width=device-width,initial-scale=1'/>
<title>Healthcare Analytics Dashboard</title>
<link rel='stylesheet' href='../assets/theme.css'/>
<style>{css}</style></head><body><div class='wrap'>
<div style='display:flex;justify-content:space-between;gap:12px;align-items:flex-start'><div><div style='font:700 11px Aptos,sans-serif;color:var(--accent);letter-spacing:.1em;text-transform:uppercase'>Phase 9 · Healthcare & Pharmaceuticals</div><h1>Admissions, Capacity & Pharmacy Dashboard</h1><p class='sub'>HealthcareAnalytics practice dataset · {int(S['Admissions']):,} admissions · DQ issues {S['dq_issues']}</p></div><div></div></div>
<div class='kpis'>{kpi_html}</div>
<div class='grid'>
  <div class='panel'><h2>Monthly admissions</h2>{table(trend,['Month','Admissions'],12)}</div>
  <div class='panel'><h2>Department load and wait</h2>{table(dept,['DepartmentName','Admissions','AvgWaitMinutes','TotalBillUsd'],10)}</div>
  <div class='panel'><h2>Bed utilization proxy (avg)</h2>{table(util,['DepartmentName','BedCapacity','AvgMonthlyBedDays','AvgUtilizationPct'],10)}</div>
  <div class='panel'><h2>Long waits (&gt;120 min) by department</h2>{table(waits,['DepartmentName','LongWaitAdmissions','Admissions','LongWaitPct'],10)}</div>
  <div class='panel'><h2>Stockout-prone medicines</h2>{table(stock,['MedicineName','Category','StockoutEvents','DispensedQty'],10)}</div>
  <div class='panel'><h2>Below reorder level (latest snapshot)</h2>{table(meds,['MedicineName','DepartmentName','ClosingStock','ReorderLevel'],10)}</div>
</div>
<p class='note'>Synthetic/practice dataset. Bed utilization is a proxy from bed-days/capacity/month days. Stockout signals come from inventory snapshots.</p>
</div><script src='../assets/theme.js'></script></body></html>"""
(ROOT/'DASHBOARD.html').write_text(html,encoding='utf-8')

with pd.ExcelWriter(ROOT/'DASHBOARD.xlsx', engine='openpyxl') as w:
    pd.DataFrame(kpis,columns=['KPI','Value']).to_excel(w,sheet_name='KPIs',index=False)
    trend.to_excel(w,sheet_name='Monthly_Admissions',index=False)
    load(3).to_excel(w,sheet_name='Wait_LOS',index=False)
    load(4).to_excel(w,sheet_name='Cost_Billing',index=False)
    dept.to_excel(w,sheet_name='Department_Load',index=False)
    util.to_excel(w,sheet_name='Bed_Utilization',index=False)
    waits.to_excel(w,sheet_name='Long_Waits',index=False)
    load(13).to_excel(w,sheet_name='Dept_Cost',index=False)
    load(20).to_excel(w,sheet_name='Pharmacy_Demand',index=False)
    stock.to_excel(w,sheet_name='Stockout_Medicines',index=False)
    meds.to_excel(w,sheet_name='Below_Reorder',index=False)
    load(45).to_excel(w,sheet_name='DQ_Invalid',index=False)
    load(46).to_excel(w,sheet_name='DQ_Orphans',index=False)
    load(48).to_excel(w,sheet_name='Reconciliation',index=False)
print('dashboard ok')
