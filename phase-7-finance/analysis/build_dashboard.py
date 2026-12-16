from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'; RES=OUT/'results'
s=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))

def load(step):
    name=s['results_index'][str(step)]; return pd.read_csv(RES/f'q{step:02d}_{name}.csv')

def money(x):
    x=float(x); a=abs(x); sign='-' if x<0 else ''
    if a>=1e9: return f'{sign}${a/1e9:.2f}bn'
    if a>=1e6: return f'{sign}${a/1e6:.2f}m'
    if a>=1e3: return f'{sign}${a/1e3:.1f}k'
    return f'{sign}${a:,.2f}'

def build_html():
    pnl=load(3); cash=load(4); dep=load(7); ar=load(10); ap=load(12)
    fig=make_subplots(rows=2,cols=2,subplot_titles=('Monthly P&L','Cash movement','Department net income','AR vs AP aging'))
    fig.add_trace(go.Scatter(x=pnl['MonthStart'],y=pnl['Revenue'],name='Revenue',line=dict(color='#B86B3A')),1,1)
    fig.add_trace(go.Scatter(x=pnl['MonthStart'],y=pnl['Expenses'],name='Expenses',line=dict(color='#4C6472')),1,1)
    fig.add_trace(go.Scatter(x=pnl['MonthStart'],y=pnl['NetIncome'],name='Net income',line=dict(color='#1F6F66')),1,1)
    fig.add_trace(go.Bar(x=cash['MonthStart'],y=cash['NetCash'],name='Net cash',marker_color='#1F6F66'),1,2)
    fig.add_trace(go.Bar(x=dep['DepartmentName'],y=dep['NetIncome'],name='Dept net income',marker_color='#B86B3A'),2,1)
    fig.add_trace(go.Bar(x=ar['AgingBucket'].astype(str),y=ar['Outstanding'],name='AR',marker_color='#B4554A'),2,2)
    fig.add_trace(go.Bar(x=ap['AgingBucket'].astype(str),y=ap['Outstanding'],name='AP',marker_color='#4C6472'),2,2)
    fig.update_layout(height=760,template='plotly_white',margin=dict(l=30,r=20,t=50,b=30),legend=dict(orientation='h'))
    chart=fig.to_html(full_html=False,include_plotlyjs='cdn')
    kpis=[('Revenue',money(s['revenue'])),('Expenses',money(s['expenses'])),('Net income',money(s['net_income'])),('Margin',f"{s['margin_pct']:.2f}%"),('AR outstanding',money(s['ar_outstanding'])),('AP outstanding',money(s['ap_outstanding'])),('Net cash',money(s['net_cash'])),('DQ issues',str(s['dq_issues']))]
    cards=''.join(["<div class='card'><div class='k'>%s</div><div class='v'>%s</div></div>" % (k,v) for k,v in kpis])
    html = """<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>FinanceAnalytics Dashboard</title>
<style>
body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#F7F4EE;color:#2B2620}
.wrap{max-width:1200px;margin:0 auto;padding:24px} h1{margin:0 0 6px;font-family:Georgia,serif} .sub{color:#5A534A;margin:0 0 20px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0 24px} .card{background:#fff;border:1px solid #E7E1D6;border-radius:10px;padding:14px}
.k{font-size:12px;color:#5A534A} .v{font-size:24px;font-weight:700;margin-top:4px}
.panel{background:#fff;border:1px solid #E7E1D6;border-radius:10px;padding:10px} .links a{margin-right:12px;color:#1F6F66}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,1fr)}}
</style></head><body><div class='wrap'>
<h1>Finance Analytics Dashboard</h1>
<p class='sub'>Phase 7 — P&L, cash, AR/AP, budget control (synthetic FinanceAnalytics dataset).</p>
<div class='links'><a href='REPORT.html'>48-step report</a><a href='REPORT.pdf'>Report PDF</a><a href='README.md'>Case study</a></div>
<div class='grid'>__CARDS__</div>
<div class='panel'>__CHART__</div>
</div></body></html>""".replace('__CARDS__', cards).replace('__CHART__', chart)
    (ROOT/'DASHBOARD.html').write_text(html,encoding='utf-8')

def build_excel():
    with pd.ExcelWriter(ROOT/'DASHBOARD.xlsx', engine='openpyxl') as xw:
        pd.DataFrame([{k:v for k,v in s.items() if k not in ('results','results_index','tables')}]).to_excel(xw, sheet_name='summary', index=False)
        for step in [1,2,3,4,5,6,7,10,12,16,17,18,43,47,48]:
            name=s['results_index'][str(step)]; df=load(step)
            sheet=f"q{step:02d}_{name}"[:31]
            df.to_excel(xw, sheet_name=sheet, index=False)

if __name__=='__main__':
    build_html(); build_excel(); print('dashboard built')
