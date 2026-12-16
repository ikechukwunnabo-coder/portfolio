from __future__ import annotations
import json, os
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs'; RES=OUT/'results'; CHARTS=OUT/'charts'
DOC_CSS=ROOT.parent/'assets'/'doc.css'; THEME_CSS=Path(os.path.relpath(ROOT.parent/'assets'/'theme.css',ROOT)).as_posix(); THEME_JS=Path(os.path.relpath(ROOT.parent/'assets'/'theme.js',ROOT)).as_posix()
S=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))['summary']
R={r['step']:r['name'] for r in json.loads((OUT/'summary.json').read_text(encoding='utf-8'))['results']}
def load(n): return pd.read_csv(RES/f"q{n:02d}_{R[n]}.csv")

def money(x):
    x=float(x); a=abs(x); s='-' if x<0 else ''
    if a>=1e6: return f"{s}${a/1e6:.2f}m"
    if a>=1e3: return f"{s}${a/1e3:.1f}k"
    return f"{s}${a:,.2f}"
def num(x):
    x=float(x); return f"{int(round(x)):,}" if abs(x-round(x))<1e-9 else f"{x:,.2f}"

kpis=[('Subscribers',num(S['subscribers'])),('Subscriber-months',num(S['subscriber_months'])),('Revenue',money(S['revenue'])),('ARPU',money(S['arpu'])),('Churn rate',f"{S['churn_rate_pct']:.2f}%"),('Avg data usage',f"{S['avg_data_usage_gb']:.2f} GB"),('Avg availability',f"{S['avg_availability_pct']:.2f}%"),('DQ issues',str(S['dq_issues']))]
kpi_html=''.join(f'<div class="kpi"><div class="label">{k}</div><div class="value">{v}</div></div>' for k,v in kpis)

rev=load(2); rev['Month']=rev['Year'].astype(str)+'-'+rev['MonthNum'].astype(str).str.zfill(2)
ch=load(34); ch['Month']=ch['Year'].astype(str)+'-'+ch['MonthNum'].astype(str).str.zfill(2)
plan=load(4); reg=load(16); risk=load(39)
rows=lambda df,cols: ''.join('<tr>'+''.join(f'<td>{c}</td>' for c in row)+'</tr>' for row in df[cols].head(8).astype(str).values.tolist())

css=DOC_CSS.read_text(encoding='utf-8') + """
body{margin:0;background:#f6f5f0;color:#1d232b;font-family:Segoe UI,Arial,sans-serif}.wrap{max-width:1200px;margin:0 auto;padding:24px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}.kpi{background:#fff;border:1px solid #e3ded3;border-radius:10px;padding:14px}.label{font-size:12px;color:#5b6672}.value{font-size:28px;font-weight:700;margin-top:6px;font-family:Georgia,serif}
.grid{display:grid;grid-template-columns:1.2fr 1fr;gap:16px;margin:16px 0}.card{background:#fff;border:1px solid #e3ded3;border-radius:10px;padding:16px} h1{margin:0 0 6px;font-family:Georgia,serif} h2{margin:0 0 10px;font-size:18px;font-family:Georgia,serif}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{padding:8px;border-bottom:1px solid #ece7dc;text-align:left} th{color:#5b6672}
img{width:100%;border:1px solid #e3ded3;border-radius:8px;background:#fff}.note{color:#5b6672;font-size:13px}
@media(max-width:900px){.kpis{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}}
"""
html=f"""<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><meta name='theme-color' content='#f6f5f0'>
<title>Phase 11 Telecom Dashboard</title><style>{css}</style><link rel='stylesheet' href='{THEME_CSS}'><script src='{THEME_JS}'></script></head>
<body><main class='wrap'><p style='color:#0d7a6f;font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:12px'>Phase 11 · SQL / Telecom</p>
<h1>Telecommunications &amp; Technology Dashboard</h1><p class='note'>Synthetic/practice dataset. Revenue {money(S['revenue'])}, ARPU {money(S['arpu'])}, churn rate {S['churn_rate_pct']:.2f}%.</p>
<div class='kpis'>{kpi_html}</div>
<div class='grid'><div class='card'><h2>Revenue / churn trend</h2><img src='charts/monthly_revenue_churn.png' alt='trend'></div>
<div class='card'><h2>Network quality trend</h2><img src='charts/network_availability_latency.png' alt='network'></div></div>
<div class='grid'><div class='card'><h2>Revenue by plan</h2><table><thead><tr><th>Plan</th><th>Revenue</th><th>ARPU</th></tr></thead><tbody>{rows(plan,['PlanName','RevenueUsd','ARPUUsd'])}</tbody></table></div>
<div class='card'><h2>Churn risk proxy</h2><table><thead><tr><th>Risk bucket</th><th>Sub-months</th><th>Churn rate %</th></tr></thead><tbody>{rows(risk,['RiskBucket','SubscriberMonths','ChurnRatePct'])}</tbody></table></div></div>
<div class='grid'><div class='card'><h2>Revenue by region</h2><img src='charts/revenue_by_region.png' alt='region'></div>
<div class='card'><h2>Top regions (revenue)</h2><table><thead><tr><th>Region</th><th>Revenue</th></tr></thead><tbody>{rows(reg,['Region','RevenueUsd'])}</tbody></table></div></div>
<p class='note'>Files: <code>REPORT.html</code>, <code>REPORT.pdf</code>, <code>sql/</code>, <code>outputs/results/</code>.</p></main></body></html>"""
(ROOT/'DASHBOARD.html').write_text(html,encoding='utf-8')
# xlsx
with pd.ExcelWriter(ROOT/'DASHBOARD.xlsx', engine='openpyxl') as w:
    pd.DataFrame(kpis,columns=['KPI','Value']).to_excel(w,index=False,sheet_name='KPIs')
    load(2).to_excel(w,index=False,sheet_name='Revenue_Trend')
    load(4).to_excel(w,index=False,sheet_name='Revenue_By_Plan')
    load(39).to_excel(w,index=False,sheet_name='Churn_Risk')
    load(16).to_excel(w,index=False,sheet_name='Revenue_By_Region')
print('dashboard built')
