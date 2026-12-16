from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT, Q = ROOT / "outputs", ROOT / "outputs" / "results"
meta = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
S = meta["summary"]
ref = (ROOT.parent / "phase-13-agriculture" / "REPORT.html").read_text(encoding="utf-8")
CSS = ref.split("<style>", 1)[1].split("</style>", 1)[0] + """
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:1.6rem 0}
.kpis .kpi{background:#fff;border:1px solid #e3ded3;border-radius:8px;padding:14px 16px}
.kpis .label{display:block;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:#5b6672}
.kpis .value{display:block;font-family:Georgia,serif;font-size:1.5rem;margin-top:4px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:1rem 0}
.card{background:#fff;border:1px solid #e3ded3;border-radius:8px;padding:16px}
.card h2{margin:0 0 10px;font-size:1rem;border:0;padding:0}
.card img{width:100%;height:auto;border-radius:4px}
.card table{font-size:.8rem;margin:0}
.note{color:#5b6672;font-size:.92rem}
@media(max-width:720px){.kpis{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}}
"""
q = lambda n: pd.read_csv(Q / f"{n}.csv")
att = q("q06_attrition_by_department")[["Dept", "Exits", "AvgHeadcount", "AttritionRatePct"]].sort_values("AttritionRatePct", ascending=False)
rec = q("q18_recruitment_performance_by_source")[["Source", "Applications", "Hires", "HireRatePct", "AvgTimeToHire", "AvgCostPerHire"]].sort_values("HireRatePct", ascending=False)
cost = q("q31_payroll_by_department")[["Dept", "TotalCostUsd", "EmployeeMonths"]].copy()
cost["AvgCostPerEmployee"] = (cost.TotalCostUsd / cost.EmployeeMonths).round(0)
eff = q("q28_revenue_per_payroll_by_department")[["Dept", "RevenuePerPayrollDollar"]]
cost = cost.merge(eff, on="Dept").sort_values("TotalCostUsd", ascending=False)
att_html = "".join(f"<tr><td>{r.Dept}</td><td>{r.Exits}</td><td>{r.AvgHeadcount:,.0f}</td><td>{r.AttritionRatePct:.1f}%</td></tr>" for r in att.itertuples())
rec_html = "".join(f"<tr><td>{r.Source}</td><td>{r.Applications:,}</td><td>{r.Hires}</td><td>{r.HireRatePct:.1f}%</td><td>${r.AvgCostPerHire:,.0f}</td></tr>" for r in rec.itertuples())
cost_html = "".join(f"<tr><td>{r.Dept}</td><td>${r.TotalCostUsd/1e6:,.1f}m</td><td>${r.AvgCostPerEmployee:,.0f}</td><td>{r.RevenuePerPayrollDollar:.2f}x</td></tr>" for r in cost.itertuples())

doc = f'''<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><meta name='theme-color' content='#f6f5f0'>
<title>Phase 15 HR Dashboard</title><style>{CSS}</style></head>
<body><main class='wrap'><p style='color:#0d7a6f;font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:12px'>Phase 15 — SQL / Human Resources</p>
<h1>HR &amp; Workforce Analytics Dashboard</h1>
<p class='note'>Synthetic/practice dataset. {S['employees']:,} employees · {S['exits_total']} exits · payroll ${S['payroll_cost_usd']/1e6:,.1f}m · <a href="REPORT.html">Open 48-step report</a></p>
<div class='kpis'>
<div class="kpi"><div class="label">Active headcount</div><div class="value">{S['active_headcount']:,}</div></div>
<div class="kpi"><div class="label">Hires</div><div class="value">{S['hires_total']}</div></div>
<div class="kpi"><div class="label">Exits</div><div class="value">{S['exits_total']}</div></div>
<div class="kpi"><div class="label">Attrition (2-yr)</div><div class="value">{S['attrition_rate_pct']}%</div></div>
<div class="kpi"><div class="label">Avg tenure</div><div class="value">{S['avg_tenure_years']} yrs</div></div>
<div class="kpi"><div class="label">Attendance</div><div class="value">{S['attendance_rate_pct']}%</div></div>
<div class="kpi"><div class="label">Output / payroll</div><div class="value">{S['output_per_payroll']}x</div></div>
<div class="kpi"><div class="label">DQ issues</div><div class="value">{S['dq_issues']}</div></div>
</div>
<div class='grid'><div class='card'><h2>Headcount trend</h2><img src='outputs/charts/headcount_trend.png' alt='headcount'></div>
<div class='card'><h2>Attrition by department</h2><img src='outputs/charts/attrition_by_department.png' alt='attrition'></div></div>
<div class='grid'><div class='card'><h2>Recruitment funnel</h2><img src='outputs/charts/recruitment_funnel.png' alt='funnel'></div>
<div class='card'><h2>Attendance trend</h2><img src='outputs/charts/attendance_trend.png' alt='attendance'></div></div>
<div class='grid'><div class='card'><h2>Attrition by department</h2>
<table><thead><tr><th>Department</th><th>Exits</th><th>Avg HC</th><th>Rate</th></tr></thead><tbody>{att_html}</tbody></table></div>
<div class='card'><h2>Recruitment by source</h2>
<table><thead><tr><th>Source</th><th>Apps</th><th>Hires</th><th>Hire rate</th><th>Cost/hire</th></tr></thead><tbody>{rec_html}</tbody></table></div></div>
<div class='grid'><div class='card'><h2>Payroll by department</h2><img src='outputs/charts/payroll_by_department.png' alt='payroll'></div>
<div class='card'><h2>Cost &amp; efficiency</h2>
<table><thead><tr><th>Department</th><th>Payroll</th><th>Cost/emp-month</th><th>Output/$</th></tr></thead><tbody>{cost_html}</tbody></table></div></div>
<p class='note'>Deliverables: <a href="REPORT.html">48-step report</a> · <a href="REPORT.pdf">PDF</a> · <a href="DASHBOARD.xlsx">Excel workbook</a> · <a href="README.md">README</a></p>
</main></body></html>'''
(ROOT / "DASHBOARD.html").write_text(doc, encoding="utf-8")

with pd.ExcelWriter(ROOT / "DASHBOARD.xlsx", engine="openpyxl") as w:
    pd.DataFrame([{"KPI": k, "Value": v} for k, v in S.items()]).to_excel(w, sheet_name="Summary", index=False)
    att.to_excel(w, sheet_name="AttritionByDept", index=False)
    rec.to_excel(w, sheet_name="RecruitmentBySource", index=False)
    q("q09_regrettable_attrition").to_excel(w, sheet_name="RegrettableAttrition", index=False)
    q("q27_productivity_by_department").to_excel(w, sheet_name="Productivity", index=False)
    cost.to_excel(w, sheet_name="PayrollEfficiency", index=False)
print("dashboard built", (ROOT / "DASHBOARD.xlsx").exists())
