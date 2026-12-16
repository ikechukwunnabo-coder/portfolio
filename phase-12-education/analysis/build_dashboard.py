from __future__ import annotations
import json, os
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs'; RES=OUT/'results'; CHARTS=OUT/'charts'
DOC_CSS=ROOT.parent/'assets'/'doc.css'; THEME_CSS=Path(os.path.relpath(ROOT.parent/'assets'/'theme.css',ROOT)).as_posix(); THEME_JS=Path(os.path.relpath(ROOT.parent/'assets'/'theme.js',ROOT)).as_posix()
payload=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
S=payload['summary']; R={r['step']:r['name'] for r in payload['results']}
def load(n): return pd.read_csv(RES/f"q{n:02d}_{R[n]}.csv")

def money(x):
    x=float(x); a=abs(x); s='-' if x<0 else ''
    if a>=1e6: return f"{s}${a/1e6:.2f}m"
    if a>=1e3: return f"{s}${a/1e3:.1f}k"
    return f"{s}${a:,.2f}"
def num(x):
    x=float(x); return f"{int(round(x)):,}" if abs(x-round(x))<1e-9 else f"{x:,.2f}"

kpis=[('Students',num(S['students'])),('Enrollments',num(S['enrollments'])),('Avg score',f"{S['avg_score_pct']:.2f}%"),('Pass rate',f"{S['pass_rate_pct']:.2f}%"),('Attendance rate',f"{S['attendance_rate_pct']:.2f}%"),('Fee collected',money(S['fee_paid_usd'])),('Fee balance',money(S['fee_balance_usd'])),('DQ issues',str(S['dq_issues']))]
kpi_html=''.join(f'<div class="kpi"><div class="label">{k}</div><div class="value">{v}</div></div>' for k,v in kpis)
subj=load(7); prog=load(18); teach=load(21).head(10)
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
<title>Phase 12 Education Dashboard</title><style>{css}</style><link rel='stylesheet' href='{THEME_CSS}'><script src='{THEME_JS}'></script></head>
<body><main class='wrap'><p style='color:#0d7a6f;font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:12px'>Phase 12 · SQL / Education</p>
<h1>Education &amp; EdTech Dashboard</h1><p class='note'>Synthetic/practice dataset. Avg score {S['avg_score_pct']:.2f}%, attendance {S['attendance_rate_pct']:.2f}%, fee balance {money(S['fee_balance_usd'])}.</p>
<div class='kpis'>{kpi_html}</div>
<div class='grid'><div class='card'><h2>Enrolment trend</h2><img src='charts/enrolment_trend.png' alt='enrolment'></div>
<div class='card'><h2>Attendance trend</h2><img src='charts/attendance_trend.png' alt='attendance'></div></div>
<div class='grid'><div class='card'><h2>Average score by subject</h2><table><thead><tr><th>Subject</th><th>Avg score %</th><th>Assessments</th></tr></thead><tbody>{rows(subj,['SubjectName','AvgScorePct','Assessments'])}</tbody></table></div>
<div class='card'><h2>Outstanding balance by program</h2><table><thead><tr><th>Program</th><th>Balance USD</th><th>Due USD</th></tr></thead><tbody>{rows(prog,['Program','OutstandingBalanceUsd','AmountDueUsd'])}</tbody></table></div></div>
<div class='grid'><div class='card'><h2>Fee collection</h2><img src='charts/fee_collection.png' alt='fees'></div>
<div class='card'><h2>Teacher effectiveness (top 10)</h2><table><thead><tr><th>Teacher</th><th>Dept</th><th>Avg score %</th></tr></thead><tbody>{rows(teach,['TeacherCode','Department','AvgScorePct'])}</tbody></table></div></div>
<p class='note'>Files: <code>REPORT.html</code>, <code>REPORT.pdf</code>, <code>sql/</code>, <code>outputs/results/</code>.</p></main></body></html>"""
(ROOT/'DASHBOARD.html').write_text(html,encoding='utf-8')
with pd.ExcelWriter(ROOT/'DASHBOARD.xlsx', engine='openpyxl') as w:
    pd.DataFrame(kpis,columns=['KPI','Value']).to_excel(w,index=False,sheet_name='KPIs')
    load(1).to_excel(w,index=False,sheet_name='Enrolment')
    load(7).to_excel(w,index=False,sheet_name='Scores')
    load(17).to_excel(w,index=False,sheet_name='Fees')
    load(21).to_excel(w,index=False,sheet_name='Teachers')
print('dashboard built')
