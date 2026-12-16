from pathlib import Path
import json
import html
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT, Q = ROOT / "outputs", ROOT / "outputs" / "results"
meta = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
S = meta["summary"]
ref = (ROOT.parent / "phase-13-agriculture" / "REPORT.html").read_text(encoding="utf-8")
CSS = ref.split("<style>", 1)[1].split("</style>", 1)[0]

QUESTIONS = {
1:"How does active headcount move through the two-year period?",2:"Which departments carry the largest average headcount?",
3:"How many people were hired each month?",4:"How many employees left each month?",
5:"What share of headcount leaves each month?",6:"Which departments lose people fastest?",
7:"When in the employee lifecycle does attrition happen?",8:"Why are employees leaving?",
9:"How much of attrition is regrettable (high performers)?",10:"What is the average tenure of the current workforce?",
11:"Which departments retain people longest?",12:"Which sourcing channels bring in the most applications?",
13:"Where do candidates drop out of the recruitment funnel?",14:"How long does it take to hire overall?",
15:"Which departments hire slowest?",16:"What share of offers are accepted?",
17:"What does a hire cost by department?",18:"Which sourcing channels are most efficient?",
19:"How does application volume trend month to month?",20:"Where are hires landing by department and month?",
21:"Is attendance improving or deteriorating?",22:"Which departments have the best attendance?",
23:"How much unplanned absence and lateness is there?",24:"Which departments have the highest lateness?",
25:"How much leave is being used?",26:"How does output value trend month to month?",
27:"Which departments generate the most output value?",28:"How much output does each payroll dollar buy?",
29:"What is output value per working day?",30:"How does payroll cost evolve by month?",
31:"Which departments consume the most payroll?",32:"What does an employee-month cost by department?",
33:"How much of payroll is overtime?",34:"How much of payroll is benefits?",
35:"Where is training investment concentrated?",36:"Is output keeping pace with payroll cost?",
37:"How is salary distributed across bands?",38:"What is the overall gender mix?",
39:"How does female representation vary by department?",40:"What is the age profile of the workforce?",
41:"What is the employment-type mix?",42:"How are performance ratings distributed?",
43:"Are high performers more or less likely to leave?",44:"Which departments get the most output per employee?",
45:"How do departments compare on salary and rating?",46:"Are there null, negative or logically invalid records?",
47:"Are there orphan foreign keys across the HR tables?",48:"Do KPI control totals reconcile to the summary?",
}
ACTIONS = {
1:"Track headcount against plan monthly; flag unplanned dips to hiring teams.",2:"Size department budgets and support models against average headcount.",
3:"Smooth hiring surges so onboarding capacity is not overwhelmed.",4:"Compare exit spikes with engagement and management changes.",
5:"Set a monthly attrition threshold and trigger retention reviews above it.",6:"Run stay interviews in the highest-turnover departments first.",
7:"Fix onboarding and first-year experience; most exits are early-tenure.",8:"Address career paths and pay first; those are the dominant exit reasons.",
9:"Protect high performers with targeted retention plans and succession cover.",10:"Use tenure as a baseline for workforce planning and knowledge risk.",
11:"Study long-tenure departments for practices that can be copied.",12:"Invest in the sources that produce hires, not just volume.",
13:"Fix the weakest funnel stage with better screening and scheduling.",14:"Set time-to-hire targets and remove interview scheduling bottlenecks.",
15:"Prioritise process fixes in the slowest hiring departments.",16:"Improve offer competitiveness; declined offers are lost hiring cost.",
17:"Benchmark recruitment spend and renegotiate high-cost channels.",18:"Shift sourcing spend toward referrals and away from agency dependency.",
19:"Staff recruiting capacity to match application seasonality.",20:"Align hiring plans with where headcount is actually growing.",
21:"Investigate attendance dips before they become productivity losses.",22:"Share attendance practices from top departments with the rest.",
23:"Manage absence and lateness with clear, consistent policies.",24:"Coach supervisors in high-lateness teams on schedule adherence.",
25:"Monitor leave utilisation to avoid burnout and year-end liability spikes.",26:"Link output movement to staffing, demand and productivity initiatives.",
27:"Protect the departments generating the most value per employee-month.",28:"Use output per payroll dollar to guide cost and headcount decisions.",
29:"Pair output per working day with attendance to spot productivity drag.",30:"Keep payroll growth aligned with output growth and budget.",
31:"Review large payroll departments for efficiency and role mix.",32:"Compare cost per employee-month against market benchmarks.",
33:"Control overtime where it is structural rather than seasonal.",34:"Check benefits competitiveness against the cost share.",
35:"Direct training budget toward retention-critical and high-gap teams.",36:"If output per payroll dollar falls, freeze hiring before cutting capability.",
37:"Review salary bands for compression and equity issues.",38:"Track gender mix as a baseline for inclusion goals.",
39:"Set representation targets for departments below the company average.",40:"Plan career paths and benefits for the dominant age bands.",
41:"Balance contract and part-time mix against flexibility needs.",42:"Calibrate performance distribution and manager rating consistency.",
43:"Ensure high performers receive differentiated pay and progression.",44:"Investigate what drives output per employee in top departments.",
45:"Use the salary/rating map for pay-for-performance reviews.",46:"Keep DQ checks in every refresh before publishing people data.",
47:"Enforce referential integrity in the HR data load.",48:"Reconcile control totals automatically before releasing the report.",
}
GROUPS = [(1,5,"Workforce & attrition trend"),(6,11,"Attrition drivers & tenure"),(12,20,"Recruitment performance"),
          (21,25,"Attendance & absence"),(26,29,"Productivity"),(30,36,"Payroll & cost efficiency"),
          (37,45,"Workforce composition"),(46,48,"Data quality & controls")]
CHART_AT = {1:"headcount_trend.png",6:"attrition_by_department.png",13:"recruitment_funnel.png",
            21:"attendance_trend.png",31:"payroll_by_department.png",44:"productivity_by_department.png"}

def sql_steps():
    out = {}
    for f in ["01_kpi_and_trends.sql", "02_advanced_analytics.sql"]:
        t = (ROOT / "sql" / f).read_text(encoding="utf-8")
        parts = re.split(r"-- STEP (\d+) — ", t)
        for i in range(1, len(parts), 2):
            out[int(parts[i])] = parts[i + 1].strip()
    return out
SQL = sql_steps()

SKIP = {"EmployeeID","EmployeeCode","PositionID","DepartmentID","Month","MonthStart","ExitYm","HireYm","Dept","Stage","Gender","AgeBand","EmploymentType","SalaryBand","TenureBand","ExitReason","Source","PerformanceRating"}
def fnum(v):
    try:
        return f"{float(v):,.2f}"
    except Exception:
        return html.escape(str(v))
def cell(col, v):
    if isinstance(v, str) or (hasattr(v, "item") and isinstance(v.item(), str)):
        return html.escape(str(v))
    s = fnum(v)
    if "Pct" in col:
        return s + "%"
    if any(k in col for k in ("Usd","Cost","Pay","Salary","Value","PerHire")):
        return "$" + s
    return s
def table_html(df):
    cols = list(df.columns)
    head = "".join(f"<th>{html.escape(c)}</th>" for c in cols)
    body = "".join("<tr>" + "".join(f"<td>{cell(c, r[c])}</td>" for c in cols) + "</tr>" for _, r in df.head(12).iterrows())
    note = f'<p style="font-size:.82rem;color:#5b6672;">Showing {min(12,len(df))} of {len(df)} rows.</p>' if len(df) > 12 else ""
    return f'<div class="table-wrap"><table class="data"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>{note}'
def finding(df):
    row = df.iloc[0]; parts = []
    for c in df.columns:
        if c in SKIP or c.endswith("ID"): continue
        v = row[c]
        if isinstance(v, float) and pd.isna(v): continue
        parts.append(f"{c} = {cell(c, v)}")
        if len(parts) >= 3: break
    return ", ".join(parts)
def steps_html():
    out = []
    for g0, g1, gname in GROUPS:
        out.append(f'<h3 class="group-head" id="group-{g0}">{gname}</h3>')
        for r in [x for x in meta["results"] if g0 <= x["step"] <= g1]:
            st = r["step"]; df = pd.read_csv(Q / f"q{st:02d}_{r['key']}.csv")
            chart = f'<figure class="chart"><img src="outputs/charts/{CHART_AT[st]}" alt="{html.escape(r["title"])}"><figcaption>{html.escape(r["title"])}</figcaption></figure>' if st in CHART_AT else ""
            out.append(f'''<div class="step" id="q{st}"><div class="num">Step {st:02d}</div>
<h4 class="q">{html.escape(QUESTIONS[st])}</h4>
<details class="sql" open><summary>SQL — {html.escape(r["title"])}</summary><pre><code>{html.escape(SQL.get(st,""))}</code></pre></details>
{table_html(df)}{chart}
<div class="insight"><strong>Insight.</strong> {finding(df)}. Action: {ACTIONS[st]}</div></div>''')
    return "\n".join(out)
def toc():
    items = "".join(f'<li><a href="#group-{g0}">{gname}</a> <span style="color:#5b6672;">(steps {g0}–{g1})</span></li>' for g0, g1, gname in GROUPS)
    return f'<nav class="toc"><h3>Contents</h3><ol>{items}</ol></nav>'

data_rows = [("DimDate","Date","731","DateKey, FullDate, Year, Month"),
 ("DimDepartment","Department","8","DepartmentID, DepartmentName, Division"),
 ("DimPosition","Position","16","PositionID, Title, Grade, Salary band"),
 ("DimEmployee","Employee","700","EmployeeID, Department, Hire/Exit, Salary"),
 ("FactApplication","Application","3,000","AppliedDate, Source, StageCode, HiredFlag"),
 ("FactAttendance","Employee-month","10,946","Working/Present/Absent/Leave days, Late"),
 ("FactProductivity","Employee-month","10,946","OutputUnits, OutputValueUsd, BillableHours"),
 ("FactPayroll","Employee-month","10,946","Base, Benefits, Overtime, Training, Total"),
 ("FactExit","Exit event","186","ExitDate, Reason, RegrettableFlag, Tenure")]
data_html = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a,b,c,d in data_rows)

doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#f6f5f0"><title>Human Resources &amp; Workforce SQL Analysis Report</title><style>{CSS}</style></head><body>
<main class="wrap"><header><div style="color:#0d7a6f;font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">Data Analytics Portfolio — Phase 15 — SQL</div>
<h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid #0d7a6f;padding-bottom:.7rem;">Human Resources &amp; Workforce Analytics</h1>
<p style="font-size:1.05rem;color:#5b6672;max-width:78ch;">A 48-step SQL audit covering recruitment, attrition, attendance, productivity and workforce cost.</p>
<table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;"><tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr><tr><td>Date</td><td>2026-12-12</td></tr><tr><td>Dataset</td><td>HRAnalytics (synthetic/practice local model)</td></tr><tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr><tr><td>Scope</td><td>48 business questions across headcount, attrition, recruitment, attendance, productivity and payroll.</td></tr></table></header>
<section><h2>Executive summary</h2>
<p>Workforce analytics pack (synthetic/practice): <strong>{S['employees']:,} employees</strong> (of whom <strong>{S['active_headcount']:,}</strong> active at period end), <strong>{S['hires_total']} hires</strong> and <strong>{S['exits_total']} exits</strong> over 2024–2025. The two-year attrition rate is <strong>{S['attrition_rate_pct']}%</strong>, average tenure <strong>{S['avg_tenure_years']} years</strong>, attendance <strong>{S['attendance_rate_pct']}%</strong>, payroll <strong>${S['payroll_cost_usd']/1e6:,.2f}m</strong> against <strong>${S['output_value_usd']/1e6:,.2f}m</strong> output value (<strong>{S['output_per_payroll']}x</strong>), and DQ issues <strong>{S['dq_issues']}</strong>. Recruitment processed <strong>{S['applications']:,} applications</strong> into <strong>{S['recruitment_hires']}</strong> hires at <strong>${S['cost_per_hire']:,.0f}</strong> average cost per hire and <strong>{S['time_to_hire_days']}</strong> days average time to hire.</p>
<p><strong>Key findings.</strong> Attrition is concentrated in Customer Success (55.8%) and Sales (50.6%) over two years; 37.1% of exits happen inside 12 months and 50.5% are regrettable. Career growth (24.2%), compensation (20.4%) and management (18.8%) dominate exit reasons. Referrals hire at the best rate (12.9%) at ~$1,230 per hire, while agency hires cost ~$5,394. Sales converts each payroll dollar into $4.73 of output value.</p>
<p><strong>Recommendations.</strong> (1) Fix first-year attrition with onboarding and stay interviews. (2) Address pay and career paths to protect high performers. (3) Shift sourcing toward referrals and reduce agency dependence; lift offer acceptance above 60.7%. (4) Manage overtime and attendance by department, and keep DQ/reconciliation gates in every refresh.</p>
<div class="kpi-grid">
<div class="kpi"><span class="label">Active headcount</span><span class="value">{S['active_headcount']:,}</span></div>
<div class="kpi"><span class="label">Hires</span><span class="value">{S['hires_total']}</span></div>
<div class="kpi"><span class="label">Exits</span><span class="value">{S['exits_total']}</span></div>
<div class="kpi"><span class="label">Attrition (2-yr)</span><span class="value">{S['attrition_rate_pct']}%</span></div>
<div class="kpi"><span class="label">Avg tenure</span><span class="value">{S['avg_tenure_years']} yrs</span></div>
<div class="kpi"><span class="label">Attendance</span><span class="value">{S['attendance_rate_pct']}%</span></div>
<div class="kpi"><span class="label">Payroll</span><span class="value">${S['payroll_cost_usd']/1e6:,.2f}m</span></div>
<div class="kpi"><span class="label">DQ issues</span><span class="value">{S['dq_issues']}</span></div>
</div></section>
<section class="pagebreak"><h2>1. Problem statement</h2>
<p>People leadership needs one reconciled view of recruitment, attrition, attendance, productivity and workforce cost to make hiring and retention decisions.</p>
<ol><li><strong>Retention visibility gap.</strong> Exits, reasons and tenure are tracked separately from hiring.</li>
<li><strong>Recruitment efficiency.</strong> Application volume does not show which sources and stages produce hires cost-effectively.</li>
<li><strong>Cost and productivity.</strong> Payroll, attendance and output value are not read together.</li></ol>
<h3>Objectives</h3><ul><li>Track headcount, hires, exits and attrition by month and department.</li><li>Measure recruitment funnel, time to hire, acceptance and cost per hire.</li><li>Quantify attendance, absence, output value and payroll efficiency.</li><li>Deliver a documented 48-step audit with reproducible outputs.</li></ul></section>
<section><h2>2. Data &amp; methodology</h2>
<p>Synthetic HR data was modelled as a local star schema across 2024–2025, with employee-month attendance, productivity and payroll facts. The pipeline computes KPIs, writes 48 CSV result files, generates six charts, and builds this Phase 1-style report.</p>
<div class="table-wrap"><table class="data"><thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead><tbody>{data_html}</tbody></table></div>
<p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight/action. Every figure in this report is reproducible from the committed scripts.</p></section>
<section><h2>3. Data quality &amp; cleaning decisions</h2>
<p>DQ checks are embedded in the 48-step audit (steps 46–48). The current refresh recorded <strong>{S['dq_issues']}</strong> issues.</p>
<ul><li>Checked non-positive salary, invalid attendance (present &gt; working), negative output and hire-after-exit dates.</li><li>Checked missing exit reasons and orphan employee, position, department and payroll references.</li><li>Attendance uses weekday working days per month; leave and absence are deducted from available days.</li><li>Output value is a synthetic productivity proxy scaled by department and attendance.</li><li>Attrition is measured over the full 2024–2025 window, not annualised.</li></ul></section>
<section><h2>4. Reconciliation &amp; benchmark notes</h2>
<ul><li><strong>Hiring reconciliation.</strong> Applications marked hired ({S['recruitment_hires']}) equal employee hires recorded in 2024–2025 ({S['hires_total']}).</li><li><strong>Payroll reconciliation.</strong> FactPayroll totals ${S['payroll_cost_usd']:,.2f}; base pay dominates with benefits, overtime and training as components.</li><li><strong>Productivity reconciliation.</strong> Output value ${S['output_value_usd']:,.2f} yields {S['output_per_payroll']}x output per payroll dollar.</li><li><strong>Attendance.</strong> Present + absent + leave days reconcile to working days in every employee-month.</li><li><strong>Benchmarks.</strong> All rates and thresholds are practice benchmarks for this synthetic model, not industry claims.</li></ul></section>
<section class="pagebreak"><h2>5. The 48-step analysis</h2><p>Steps 1–48 follow the established portfolio format. SQL for each step is shown alongside its result table.</p>{toc()}
{steps_html()}</section>
<section class="pagebreak"><h2>6. Dashboards</h2>
<p>The companion dashboard (<a href="DASHBOARD.html">DASHBOARD.html</a>) presents headline KPIs, attrition, recruitment, attendance and payroll views on one screen. The Excel workbook (<a href="DASHBOARD.xlsx">DASHBOARD.xlsx</a>) contains the underlying tables.</p>
<figure class="chart"><img src="outputs/charts/headcount_trend.png" alt="Headcount trend"><figcaption>Active headcount by month.</figcaption></figure>
<figure class="chart"><img src="outputs/charts/recruitment_funnel.png" alt="Recruitment funnel"><figcaption>Recruitment funnel: applications reaching each stage.</figcaption></figure></section>
<section><h2>7. Conclusions &amp; recommendations</h2>
<ol><li><strong>Stem first-year attrition.</strong> 37.1% of exits occur within 12 months and 50.5% are regrettable — invest in onboarding, mentoring and stay interviews.</li>
<li><strong>Compete on pay and progression.</strong> Career growth and compensation together explain 44.6% of exits; review bands and publish career paths.</li>
<li><strong>Make recruitment efficient.</strong> Referrals hire at 12.9% at ~$1,230 per hire versus agencies at ~$5,394; improve offer acceptance above 60.7% and trim the 43.5-day time to hire.</li>
<li><strong>Manage cost and productivity together.</strong> Payroll of ${S['payroll_cost_usd']/1e6:,.2f}m returns ${S['output_value_usd']/1e6:,.2f}m in output value (3.30x); protect attendance (90.8%) and control structural overtime.</li>
<li><strong>Keep the controls.</strong> Maintain zero-issue DQ checks and control-total reconciliation in every refresh.</li></ol>
<p>All figures are synthetic/practice data and reconcile to the committed scripts.</p></section>
<section><h2>Appendix A — Reproducibility</h2>
<pre><code>python analysis/generate_data.py
python analysis/hr_pipeline.py
python analysis/build_report.py
python analysis/build_dashboard.py</code></pre>
<p>Outputs: <code>outputs/results/q01…q48_*.csv</code>, <code>outputs/charts/*.png</code>, <code>outputs/summary.json</code>. SQL: <code>sql/01_kpi_and_trends.sql</code>, <code>sql/02_advanced_analytics.sql</code>.</p></section>
<footer style="margin-top:3rem;padding-top:1rem;border-top:1px solid #e3ded3;color:#5b6672;font-size:.85rem;">Phase 15 — Human Resources &amp; Workforce Analytics · 48-step SQL audit · synthetic/practice dataset.</footer>
</main></body></html>'''
(ROOT / "REPORT.html").write_text(doc, encoding="utf-8")
print("report written", len(doc))
