from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'outputs'; RES=OUT/'results'
payload = json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
S = payload['summary']
R = {r['step']: r['name'] for r in payload['results']}

def load(i): return pd.read_csv(RES/f"q{i:02d}_{R[i]}.csv")
def money(x):
    x=float(x); a=abs(x); s='-' if x<0 else ''
    if a>=1e6: return f"{s}${a/1e6:.2f}m"
    if a>=1e3: return f"{s}${a/1e3:.1f}k"
    return f"{s}${a:,.0f}"

kpis=[('Deliveries',f"{int(S['deliveries']):,}"),('On-time %',f"{S['on_time_pct']:.2f}%"),('Revenue',money(S['revenue'])),('Ops Cost',money(S['ops_cost'])),('Fuel Cost',money(S['fuel_cost'])),('DQ Issues',str(S['dq_issues']))]
trend=load(1); trend['Month']=trend['Year'].astype(str)+'-'+trend['MonthNum'].astype(str).str.zfill(2)
ont=load(2); ont['Month']=ont['Year'].astype(str)+'-'+ont['MonthNum'].astype(str).str.zfill(2)
wh=load(5); whot=load(6); routes=load(34); util=load(26)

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
<title>Logistics Analytics Dashboard</title>
<link rel='stylesheet' href='../assets/theme.css'/>
<style>{css}</style></head><body><div class='wrap'>
<div style='display:flex;justify-content:space-between;gap:12px;align-items:flex-start'><div><div style='font:700 11px Aptos,sans-serif;color:var(--accent);letter-spacing:.1em;text-transform:uppercase'>Phase 10 · Logistics, Transportation & Supply Chain</div><h1>Fleet, Delivery & Warehouse Dashboard</h1><p class='sub'>LogisticsAnalytics practice dataset · {int(S['deliveries']):,} deliveries · DQ issues {S['dq_issues']}</p></div><div></div></div>
<div class='kpis'>{kpi_html}</div>
<div class='grid'>
  <div class='panel'><h2>Monthly revenue & deliveries</h2>{table(trend,['Month','Deliveries','Delivered','RevenueUsd'],12)}</div>
  <div class='panel'><h2>Monthly on-time rate</h2>{table(ont,['Month','OnTimePct','LateDeliveries'],12)}</div>
  <div class='panel'><h2>Revenue by warehouse</h2>{table(wh,['WarehouseName','Region','RevenueUsd','Deliveries'],10)}</div>
  <div class='panel'><h2>On-time % by warehouse</h2>{table(whot,['WarehouseName','Deliveries','OnTimePct'],10)}</div>
  <div class='panel'><h2>Worst routes by margin proxy</h2>{table(routes,['RouteName','MarginProxyUsd','RevenueUsd'],10)}</div>
  <div class='panel'><h2>Warehouse utilization</h2>{table(util,['WarehouseName','AvgUtilizationPct','PeakUtilizationPct'],10)}</div>
</div>
<p class='note'>Synthetic/practice dataset. Ops cost = fuel + maintenance + toll. Margin proxy = revenue - ops cost.</p>
</div><script src='../assets/theme.js'></script></body></html>"""
(ROOT/'DASHBOARD.html').write_text(html,encoding='utf-8')

with pd.ExcelWriter(ROOT/'DASHBOARD.xlsx', engine='openpyxl') as w:
    pd.DataFrame(kpis,columns=['KPI','Value']).to_excel(w,sheet_name='KPIs',index=False)
    load(1).to_excel(w,sheet_name='Monthly_Deliveries',index=False)
    load(2).to_excel(w,sheet_name='Monthly_OnTime',index=False)
    load(3).to_excel(w,sheet_name='Monthly_Costs',index=False)
    load(5).to_excel(w,sheet_name='Warehouse_Revenue',index=False)
    load(6).to_excel(w,sheet_name='Warehouse_OnTime',index=False)
    load(10).to_excel(w,sheet_name='Late_Routes',index=False)
    load(13).to_excel(w,sheet_name='Vehicle_Maintenance',index=False)
    load(26).to_excel(w,sheet_name='Warehouse_Utilization',index=False)
    load(34).to_excel(w,sheet_name='Worst_Routes_Margin',index=False)
    load(45).to_excel(w,sheet_name='Late_Cost_Exposure',index=False)
    load(48).to_excel(w,sheet_name='Control_Totals',index=False)
print('dashboard ok')
