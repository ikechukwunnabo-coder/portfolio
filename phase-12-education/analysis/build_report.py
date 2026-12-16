from __future__ import annotations
import base64, json, os
from datetime import datetime
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"; RES = OUT / "results"; CHARTS = OUT / "charts"; SQL_DIR = ROOT / "sql"
DOC_CSS = ROOT.parent / "assets" / "doc.css"
THEME_CSS = Path(os.path.relpath(ROOT.parent / "assets" / "theme.css", ROOT)).as_posix()
THEME_JS = Path(os.path.relpath(ROOT.parent / "assets" / "theme.js", ROOT)).as_posix()
_payload = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
S = _payload['summary']; RESULTS = _payload['results']; RESULTS_INDEX = {r['step']: r['name'] for r in RESULTS}
INK, TEAL, OCHRE, MUTED, GRID = "#1d232b", "#0d7a6f", "#b26a1f", "#5b6672", "#e3ded3"
def load(step:int)->pd.DataFrame: return pd.read_csv(RES / f"q{step:02d}_{RESULTS_INDEX[step]}.csv")
def money(x):
    try: x=float(x)
    except Exception: return str(x)
    a=abs(x); sign="-" if x<0 else ""
    if a>=1e6: return f"{sign}${a/1e6:.2f}m"
    if a>=1e3: return f"{sign}${a/1e3:.1f}k"
    return f"{sign}${a:,.2f}"
def num(x):
    try:
        x=float(x); return f"{int(round(x)):,}" if abs(x-round(x))<1e-9 else f"{x:,.2f}"
    except Exception: return str(x)
def esc(s): return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"','&quot;')
def parse_sql_steps():
    steps={}; import re
    for name in ('01_kpi_and_trends.sql','02_advanced_analytics.sql'):
        p=SQL_DIR/name
        if not p.exists(): continue
        text=p.read_text(encoding='utf-8', errors='ignore').replace('\r\n','\n')
        blocks=re.split(r"/\* STEP (\d+):", text)
        for i in range(1,len(blocks),2):
            n=int(blocks[i]); rest=blocks[i+1]; body=rest.split('*/',1)[1] if '*/' in rest else rest
            body=re.sub(r"\nGO\s*(?=\n|$)","\n",body,flags=re.I).strip(); steps[n]=(f"STEP {n}", body, name)
    return steps
STEP_SQL=parse_sql_steps()
def df_html(df:pd.DataFrame, max_rows=12):
    view=df.head(max_rows).copy()
    for c in view.columns:
        if pd.api.types.is_float_dtype(view[c]): view[c]=view[c].map(lambda v: f"{v:,.2f}")
    head=''.join(f'<th>{esc(c)}</th>' for c in view.columns)
    body=''.join('<tr>'+''.join(f'<td>{esc(v)}</td>' for v in row)+'</tr>' for row in view.itertuples(index=False,name=None))
    return '<div class="table-wrap"><table class="data"><thead><tr>'+head+'</tr></thead><tbody>'+body+'</tbody></table></div>'
def img_data_uri(path:Path):
    if not path.exists(): return ''
    return 'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
GROUPS={1:'Enrolment & demand',7:'Academic performance',13:'Attendance & engagement',17:'Fees & collections',25:'Risk, drivers & quality'}
CHART_MAP={1:'enrolment_trend.png',7:'score_by_subject.png',13:'attendance_trend.png',17:'fee_collection.png',21:'teacher_effectiveness.png',26:'attendance_vs_score.png'}
specs=[
(1,'Enrolment by term','How is enrolment changing by term?','Demand trend.',lambda df:[f"Latest term students: {num(df.iloc[-1]['EnrolledStudents'])}.",f"Latest records: {num(df.iloc[-1]['EnrollmentRecords'])}."],'Plan capacity for peak terms.'),
(2,'New vs returning by term','Are we growing with new students or retaining existing ones?','Growth mix.',lambda df:[f"Latest new: {num(df.iloc[-1]['NewEnrollments'])}.",f"Latest returning: {num(df.iloc[-1]['ReturningEnrollments'])}."],'Balance acquisition and retention.'),
(3,'Enrolment by program and term','Which programs drive enrolment?','Program demand.',lambda df:[f"Rows: {len(df)} program-term rows."],'Staff high-demand programs.'),
(4,'Enrolment by subject/term','Which subjects are most enrolled?','Subject demand.',lambda df:[f"Top row: {df.iloc[0]['SubjectName']} ({int(df.iloc[0]['Enrollments'])})."],'Align teachers/rooms to demand.'),
(5,'Average class fill rate','How full are classes?','Capacity utilization.',lambda df:[f"Latest fill rate: {df.iloc[-1]['AvgFillRatePct']:.2f}%."],'Rebalance over/under-filled classes.'),
(6,'Student status mix','What is the student lifecycle mix?','Population health.',lambda df:[f"Top status: {df.iloc[0]['EnrollmentStatus']} ({int(df.iloc[0]['Students'])})."],'Monitor withdrawn/graduated mix.'),
(7,'Average score by subject','Which subjects perform strongest/weakest?','Academic outcome.',lambda df:[f"Top subject: {df.iloc[0]['SubjectName']} ({df.iloc[0]['AvgScorePct']:.2f}%)."],'Support low-scoring subjects.'),
(8,'Average score by term','Is performance improving over time?','Trend.',lambda df:[f"Latest avg score: {df.iloc[-1]['AvgScorePct']:.2f}%."],'Investigate term dips.'),
(9,'Pass rate by subject','Where are pass-rate risks?','Pass-rate risk.',lambda df:[f"Lowest pass rate: {df.iloc[-1]['SubjectName']} ({df.iloc[-1]['PassRatePct']:.2f}%)."],'Target interventions in low-pass subjects.'),
(10,'Top 10 students by score','Who are top performers?','Recognition list.',lambda df:[f"Top student: {df.iloc[0]['StudentCode']} ({df.iloc[0]['AvgScorePct']:.2f}%)."],'Use for scholarships/mentoring.'),
(11,'Bottom 10 students by score','Who is academically at risk?','Risk list.',lambda df:[f"Lowest avg: {df.iloc[0]['StudentCode']} ({df.iloc[0]['AvgScorePct']:.2f}%)."],'Trigger academic support.'),
(12,'Score distribution buckets','How are scores distributed?','Performance distribution.',lambda df:[f"Largest bucket: {df.iloc[0]['ScoreBucket']} ({int(df.iloc[0]['Assessments'])})."],'Track fail/distinction shares.'),
(13,'Attendance rate by term','Is attendance stable?','Engagement trend.',lambda df:[f"Latest attendance: {df.iloc[-1]['AttendanceRatePct']:.2f}%.",f"Latest late rate: {df.iloc[-1]['LateRatePct']:.2f}%."],'Act on attendance declines early.'),
(14,'Attendance rate by subject','Which subjects have weakest attendance?','Subject engagement.',lambda df:[f"Lowest attendance: {df.iloc[0]['SubjectName']} ({df.iloc[0]['AttendanceRatePct']:.2f}%)."],'Review timetable/content for low-attendance subjects.'),
(15,'Attendance rate by program','Which programs need engagement support?','Program engagement.',lambda df:[f"Lowest attendance program: {df.iloc[0]['Program']} ({df.iloc[0]['AttendanceRatePct']:.2f}%)."],'Target engagement interventions.'),
(16,'Low-attendance students','Which students are below 75% attendance?','Attendance risk.',lambda df:[f"Rows: {len(df)} students below 75%."],'Outreach to low-attendance students.'),
(17,'Fee collection by term','How much was billed, collected, outstanding?','Collections health.',lambda df:[f"Latest collected: {money(df.iloc[-1]['AmountPaidUsd'])}.",f"Latest balance: {money(df.iloc[-1]['BalanceUsd'])}."],'Prioritize overdue collections.'),
(18,'Outstanding balance by program','Which programs carry balances?','Balance concentration.',lambda df:[f"Top balance program: {df.iloc[0]['Program']} ({money(df.iloc[0]['OutstandingBalanceUsd'])})."],'Focus follow-up by program.'),
(19,'Payment status distribution','What is the paid/partial/unpaid mix?','Collections mix.',lambda df:[f"Top status: {df.iloc[0]['PaymentStatus']} ({int(df.iloc[0]['Records'])})."],'Reduce unpaid/partial share.'),
(20,'Top outstanding student balances','Which students owe most?','Collections list.',lambda df:[f"Top balance: {df.iloc[0]['StudentCode']} ({money(df.iloc[0]['BalanceUsd'])})."],'Use for targeted follow-up.'),
(21,'Teacher effectiveness','Which teachers have strongest outcomes?','Teaching effectiveness.',lambda df:[f"Top teacher: {df.iloc[0]['TeacherCode']} ({df.iloc[0]['AvgScorePct']:.2f}%)."],'Share best practices from top teachers.'),
(22,'Teacher workload','How is teaching load distributed?','Workload view.',lambda df:[f"Highest workload: {df.iloc[0]['TeacherCode']} ({int(df.iloc[0]['Enrollments'])} enrolments)."],'Balance workload to protect quality.'),
(23,'Teacher attendance outcomes','Do classes differ by attendance rate?','Engagement by teacher.',lambda df:[f"Top attendance: {df.iloc[0]['TeacherCode']} ({df.iloc[0]['AttendanceRatePct']:.2f}%)."],'Investigate low-attendance classes.'),
(24,'Department performance summary','How do departments compare?','Department benchmark.',lambda df:[f"Top department: {df.iloc[0]['Department']} ({df.iloc[0]['AvgScorePct']:.2f}%)."],'Set department targets and support plans.'),
(25,'Attendance vs score (student level)','Do attendance and scores move together?','Driver relationship.',lambda df:[f"Rows: {len(df)} students."],'Use attendance as early warning for performance.'),
(26,'Attendance bucket vs avg score','How much does attendance matter?','Risk threshold.',lambda df:[f"Best bucket: {df.loc[df['AvgScorePct'].idxmax(),'AttendanceBucket']}."],'Intervene below 75% attendance.'),
(27,'Late attendance by term','Is lateness improving?','Punctuality trend.',lambda df:[f"Latest late rate: {df.iloc[-1]['LateRatePct']:.2f}%."],'Address chronic lateness.'),
(28,'Performance by assessment type','Which assessments are hardest?','Assessment profile.',lambda df:[f"Lowest avg type: {df.iloc[-1]['AssessmentType']} ({df.iloc[-1]['AvgScorePct']:.2f}%)."],'Calibrate assessment difficulty.'),
(29,'Subject difficulty proxy','Which subjects have lowest pass rates?','Difficulty ranking.',lambda df:[f"Lowest pass rate: {df.iloc[0]['SubjectName']} ({df.iloc[0]['PassRatePct']:.2f}%)."],'Provide tutoring/support in hardest subjects.'),
(30,'Program performance comparison','Which programs perform best?','Program benchmark.',lambda df:[f"Top program: {df.iloc[0]['Program']} ({df.iloc[0]['AvgScorePct']:.2f}%)."],'Replicate successful program practices.'),
(31,'Gender performance comparison','Is there a performance gap by gender?','Equity check.',lambda df:[f"Rows: {len(df)} groups."],'Monitor equity gaps over time.'),
(32,'Teacher value-add proxy','Who outperforms department average?','Relative effectiveness.',lambda df:[f"Top vs dept: {df.iloc[0]['TeacherCode']} ({df.iloc[0]['VsDeptPct']:.2f} pts)."],'Use for coaching and recognition.'),
(33,'Students at academic risk','Who has low score or low attendance?','Intervention list.',lambda df:[f"Risk students flagged: {len(df)}."],'Prioritize outreach/support.'),
(34,'Fee collection rate trend','Is collection rate improving?','Collections trend.',lambda df:[f"Latest collection rate: {df.iloc[-1]['CollectionRatePct']:.2f}%."],'Escalate overdue balances.'),
(35,'Discount impact','How much discount is given?','Discount cost.',lambda df:[f"Latest discounts: {money(df.iloc[-1]['DiscountUsd'])}."],'Review discount policy effectiveness.'),
(36,'Unpaid balance aging proxy','Where is balance concentrated by status/term?','Balance risk.',lambda df:[f"Latest total balance: {money(df.iloc[-1]['TotalBalanceUsd'])}."],'Focus on unpaid/partial balances.'),
(37,'Revenue at risk students','Which owing students also show weak attendance?','Combined risk.',lambda df:[f"Top balance: {df.iloc[0]['StudentCode']} ({money(df.iloc[0]['BalanceUsd'])})."],'Coordinate finance + student support.'),
(38,'Delivery mode performance','Does delivery mode affect outcomes?','Mode comparison.',lambda df:[f"Rows: {len(df)} modes."],'Improve weaker delivery modes.'),
(39,'Capacity utilization by subject','Which subjects are over/under-filled?','Capacity planning.',lambda df:[f"Highest fill: {df.iloc[0]['SubjectName']} ({df.iloc[0]['FillRatePct']:.2f}%)."],'Adjust sections/capacity.'),
(40,'Retention proxy','Do students return next term?','Retention trend.',lambda df:[f"Latest retention: {df.iloc[-1]['RetentionPct']:.2f}%."],'Investigate term-to-term drop-off.'),
(41,'Best performing classes','Which classes lead performance?','Positive outliers.',lambda df:[f"Best class: {df.iloc[0]['ClassCode']} ({df.iloc[0]['AvgScorePct']:.2f}%)."],'Replicate practices.'),
(42,'Worst performing classes','Which classes need support?','Negative outliers.',lambda df:[f"Worst class: {df.iloc[0]['ClassCode']} ({df.iloc[0]['AvgScorePct']:.2f}%)."],'Intervene with teacher/class support.'),
(43,'Monthly attendance trend','How does attendance move monthly?','Monthly engagement.',lambda df:[f"Latest month: {df.iloc[-1]['MonthName']} {int(df.iloc[-1]['Year'])} ({df.iloc[-1]['AttendanceRatePct']:.2f}%)."],'Track monthly attendance targets.'),
(44,'Monthly fee collection trend','How do collections move monthly?','Monthly collections.',lambda df:[f"Latest paid: {money(df.iloc[-1]['AmountPaidUsd'])}."],'Forecast cash collections.'),
(45,'Discount share','How common are discounts?','Discount mix.',lambda df:[f"Rows: {len(df)}."],'Ensure discounts are controlled.'),
(46,'DQ - null/invalid checks','Are scores/student refs valid?','DQ gate.',lambda df:[f"Invalid scores: {int(df.iloc[0]['InvalidScores'])}."],'Block refresh on invalid values.'),
(47,'DQ - orphan keys','Are enrollment keys valid?','Integrity gate.',lambda df:[f"Orphan students: {int(df.iloc[0]['OrphanEnrollmentStudents'])}.",f"Orphan classes: {int(df.iloc[0]['OrphanEnrollmentClasses'])}."],'Fix orphan keys before publish.'),
(48,'KPI control totals','Do headline KPIs reconcile?','Control totals.',lambda df:[f"Avg score: {df.iloc[0]['AvgScorePct']:.2f}%.",f"Attendance: {df.iloc[0]['AttendanceRatePct']:.2f}%.",f"Fee balance: {money(df.iloc[0]['FeeBalanceUsd'])}."],'Publish only when controls match.'),
]
def step_card(step,title,question,why,findings,df,insight):
    _title,sql,src = STEP_SQL.get(step,(title,'-- SQL not found',''))
    insight_text = ' '.join(findings) + ' Action: ' + insight
    chart=''
    if step in CHART_MAP:
        p=CHARTS/CHART_MAP[step]
        if p.exists(): chart='<figure class="chart"><img alt="chart" src="'+img_data_uri(p)+'"></figure>'
    return '<div class="step" id="step'+str(step)+'"><h3><span class="num">Step '+str(step)+'.</span> '+esc(title)+'</h3><div class="q">'+esc(question)+'</div><details class="sql" open><summary>SQL - Step '+str(step)+'</summary><pre><code>'+esc(sql)+'</code></pre></details>'+df_html(df)+chart+'<div class="insight"><strong>Insight.</strong> '+esc(insight_text)+'</div></div>'
kpis=[('Students',num(S['students'])),('Enrollments',num(S['enrollments'])),('Avg score',f"{S['avg_score_pct']:.2f}%"),('Pass rate',f"{S['pass_rate_pct']:.2f}%"),('Attendance rate',f"{S['attendance_rate_pct']:.2f}%"),('Fee collected',money(S['fee_paid_usd'])),('Fee balance',money(S['fee_balance_usd'])),('DQ issues',str(S['dq_issues']))]
kpi_html='<div class="kpi-grid">' + ''.join(f'<div class="kpi"><span class="label">{esc(k)}</span><span class="value">{esc(v)}</span></div>' for k,v in kpis) + '</div>'
avg=f"{S['avg_score_pct']:.2f}%"; pr=f"{S['pass_rate_pct']:.2f}%"; ar=f"{S['attendance_rate_pct']:.2f}%"; cr=f"{S['collection_rate_pct']:.2f}%"
exec_html='<p>Education analytics pack (synthetic/practice): <strong>'+num(S['students'])+' students</strong> and <strong>'+num(S['enrollments'])+' enrollments</strong> with average score <strong>'+avg+'</strong>, pass rate <strong>'+pr+'</strong>, attendance <strong>'+ar+'</strong>, and fee collection <strong>'+money(S['fee_paid_usd'])+'</strong> of <strong>'+money(S['fee_due_usd'])+'</strong> ('+cr+'). DQ issues: <strong>'+str(S['dq_issues'])+'</strong>.</p><p><strong>Key findings.</strong> Performance and attendance vary by subject/program/term; low attendance aligns with lower scores; fee balances concentrate in identifiable segments; teacher outcomes vary around department averages.</p><p><strong>Recommendations.</strong> (1) Intervene on low-attendance/low-score students early. (2) Support low-pass subjects and classes. (3) Prioritize collections for high-balance segments. (4) Use teacher/department benchmarks for coaching and workload balance.</p>'
recon=pd.DataFrame([['Avg score (summary)',avg,'summary.json'],['Avg score (step 48)',f"{load(48).iloc[0]['AvgScorePct']:.2f}%",'q48_kpi_control_totals.csv'],['Fee balance (summary)',money(S['fee_balance_usd']),'summary.json'],['Fee balance (step 48)',money(load(48).iloc[0]['FeeBalanceUsd']),'q48_kpi_control_totals.csv'],['DQ issues',S['dq_issues'],'automated checks']], columns=['Metric','Value','Source'])
recon_html=df_html(recon,max_rows=10)
steps_html=[]
for n,title,question,why,fn,ins in specs:
    df=load(n)
    if n in GROUPS: steps_html.append(f'<div class="group-head"><h2>{esc(GROUPS[n])}</h2></div>')
    steps_html.append(step_card(n,title,question,why,fn(df),df,ins))
css=DOC_CSS.read_text(encoding='utf-8')
extra = '''
.kpi-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:.9rem; margin:1.6rem 0 2.2rem; }
.kpi { background:#fff; border:1px solid #e3ded3; border-radius:9px; padding:.9rem 1rem; }
.kpi .label { color:#5b6672; font-size:.78rem; display:block; }
.kpi .value { font-family:Georgia,serif; font-size:1.35rem; display:block; margin-top:.25rem; }
.step { margin:2.2rem 0 2.6rem; padding-top:.4rem; }
.step h3 { margin:.2rem 0 .5rem; font-size:1.22rem; color:#1d232b; }
.step .q { color:#0d7a6f; font-weight:600; margin:.2rem 0 .8rem; }
.step .num { font-family:Georgia,serif; color:#b26a1f; font-weight:700; }
details.sql { margin:.8rem 0; border:1px solid #e3ded3; border-radius:8px; background:#fff; }
details.sql summary { cursor:pointer; padding:.55rem .9rem; font-size:.85rem; font-weight:600; color:#5b6672; }
details.sql pre { margin:0; border-radius:0 0 8px 8px; max-width:100%; overflow:auto; max-height:420px; white-space:pre; -webkit-overflow-scrolling:touch; }
.chart img { width:100%; height:auto; border:1px solid #e3ded3; border-radius:8px; background:#fff; }
figure.chart { margin:1rem 0 1.2rem; }
.table-wrap { overflow:auto; max-width:100%; max-height:420px; margin:.8rem 0 1rem; -webkit-overflow-scrolling:touch; }
.insight { background:#f1ede4; border-left:4px solid #b26a1f; padding:.7rem 1rem; margin:.9rem 0; }
.group-head { margin-top:3rem; padding:.5rem 0 .3rem; border-top:2px solid #0d7a6f; }
.group-head h2 { border:none; margin:.2rem 0; padding:0; font-size:1.4rem; }
.toc { columns:2; column-gap:2rem; font-size:.9rem; }
.toc a { border:none; }
.meta-table td:first-child { color:#5b6672; width:34%; }
@media print { .pagebreak { page-break-before:always; } .kpi-grid { grid-template-columns:repeat(4,1fr); } }
'''
html = []
html.append('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#f6f5f0"><title>Education & EdTech SQL Analysis Report</title><style>'+css+'\n'+extra+'</style><link rel="stylesheet" href="'+THEME_CSS+'"><script src="'+THEME_JS+'"></script></head><body><main class="wrap">')
html.append('<header><div style="color:'+TEAL+';font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">Data Analytics Portfolio · Phase 12 · SQL</div><h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid '+TEAL+';padding-bottom:.7rem;">Education &amp; EdTech SQL Analysis</h1><p style="font-size:1.05rem;color:'+MUTED+';max-width:78ch;">A 48-step SQL audit covering student enrolment, attendance, academic performance, fee collection, and teacher effectiveness.</p><table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;"><tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr><tr><td>Date</td><td>'+datetime.now().strftime('%Y-%m-%d')+'</td></tr><tr><td>Dataset</td><td>EducationAnalytics (synthetic/practice local model)</td></tr><tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr><tr><td>Scope</td><td>48 business questions across enrolment, attendance, performance, fees, and teacher effectiveness.</td></tr></table></header>')
html.append('<section><h2>Executive summary</h2>'+exec_html+kpi_html+'</section>')
html.append('<section class="pagebreak"><h2>1. Problem statement</h2><p>The institution needs a single reconciled view of enrolment, attendance, academic outcomes, fee collection, and teacher effectiveness. Data is split across enrollment, assessments, attendance, and finance records.</p><ol><li><strong>Performance visibility gap.</strong> Outcomes must be tracked by subject, program, class, and term.</li><li><strong>Attendance-risk gap.</strong> Low attendance needs to be linked to performance risk.</li><li><strong>Collections pressure.</strong> Fee balances and unpaid status require prioritised follow-up.</li></ol><h3>Objectives</h3><ul><li>Measure enrolment, performance, attendance, and fee KPIs.</li><li>Identify at-risk students/classes/subjects.</li><li>Evaluate teacher and department effectiveness.</li><li>Deliver a documented 48-step audit with reproducible outputs.</li></ul></section>')
html.append('<section><h2>2. Data &amp; methodology</h2><p>Synthetic education data was modeled as a local star schema. The pipeline computes KPIs, writes 48 CSV result files, generates charts, and builds this Phase 1-style report.</p><div class="table-wrap"><table class="data"><thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead><tbody><tr><td>DimDate</td><td>One row per date</td><td>731</td><td>DateKey, FullDate, Month, Year</td></tr><tr><td>DimStudent</td><td>One row per student</td><td>900</td><td>StudentID, Program, Status</td></tr><tr><td>DimTeacher</td><td>One row per teacher</td><td>40</td><td>TeacherID, Department</td></tr><tr><td>DimSubject/Class</td><td>Reference</td><td>10 / 60</td><td>SubjectID, ClassID, Term</td></tr><tr><td>FactEnrollment</td><td>Student-class-term</td><td>16,516</td><td>StudentID, ClassID, Term, Status</td></tr><tr><td>FactAssessment</td><td>Assessment record</td><td>63,833</td><td>Score, MaxScore, Term</td></tr><tr><td>FactAttendance</td><td>Attendance record</td><td>192,000</td><td>PresentFlag, LateFlag, DateKey</td></tr><tr><td>FactFeePayment</td><td>Student-term fee</td><td>3,300</td><td>AmountDueUsd, AmountPaidUsd, BalanceUsd</td></tr></tbody></table></div><p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight/action.</p></section>')
html.append('<section><h2>3. Data quality &amp; cleaning decisions</h2><p>DQ checks are embedded in the 48-step audit (steps 46-48). The current refresh recorded <strong>'+str(S['dq_issues'])+'</strong> issues.</p><ul><li>Checked null/invalid assessment scores and key refs.</li><li>Checked orphan enrollment student/class keys.</li><li>Validated KPI control totals against summary outputs.</li><li>Used score percentage (Score/MaxScore) for comparable performance metrics.</li></ul></section>')
html.append('<section><h2>4. Reconciliation &amp; benchmark notes</h2><p>Executive KPIs reconcile to the control-total step and summary output.</p>'+recon_html+'</section>')
html.append('<section class="pagebreak"><h2>5. The 48-step analysis</h2><p>Each step below states the business question, provides the exact SQL, shows the result table and any chart, and closes with the interpretation.</p><div class="toc">')
for n,title,question,why,fn,ins in specs: html.append('<div><a href="#step'+str(n)+'">'+str(n)+'. '+esc(question)+'</a></div>')
html.append('</div></section><section>' + ''.join(steps_html) + '</section>')
html.append('<section class="pagebreak"><h2>6. Dashboards</h2><ul><li><strong>DASHBOARD.html</strong> — interactive dashboard for KPI/charts review.</li><li><strong>DASHBOARD.xlsx</strong> — Excel dashboard workbook.</li><li><strong>sql/01_kpi_and_trends.sql</strong> and <strong>sql/02_advanced_analytics.sql</strong> — 48-step SQL scripts.</li><li><strong>outputs/results/</strong> — CSV output for every step (q01-q48).</li><li><strong>analysis/</strong> — pipeline/report/dashboard build scripts.</li></ul></section>')
html.append('<section><h2>7. Conclusions &amp; recommendations</h2><ul><li><strong>Intervene early.</strong> Use attendance + score risk flags to trigger student support.</li><li><strong>Improve outcomes.</strong> Focus on low-pass subjects/classes and share top-teacher practices.</li><li><strong>Protect cash.</strong> Prioritize overdue balances and monitor collection rate by term.</li><li><strong>Keep DQ gates.</strong> Re-run control totals and integrity checks before every refresh.</li></ul></section>')
html.append('<section><h2>Appendix A — Reproducibility</h2><ul><li>SQL: <code>sql/01_kpi_and_trends.sql</code>, <code>sql/02_advanced_analytics.sql</code></li><li>Pipeline: <code>analysis/education_pipeline.py</code></li><li>Report builder: <code>analysis/build_report.py</code></li><li>Dashboard builder: <code>analysis/build_dashboard.py</code></li><li>Evidence: <code>outputs/results/</code> (q01-q48 CSVs)</li></ul></section>')
html.append('<section><h2>Validation / control totals</h2>'+recon_html+'<p class="note">Control totals reconcile the KPI dashboard to the exported result set.</p></section>')
html.append('<footer style="margin-top:3rem;color:'+MUTED+';font-size:.8rem;border-top:1px solid #e3ded3;padding-top:1rem;">Built by Nnabo Ikechukwu. Synthetic/practice dataset; figures demonstrate method, not real education operations.</footer>')
html.append('</main></body></html>')
(ROOT/'REPORT.html').write_text(''.join(html),encoding='utf-8')
print('report written')
