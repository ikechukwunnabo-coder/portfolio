from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "outputs"
Q, CH = OUT / "results", OUT / "charts"
Q.mkdir(parents=True, exist_ok=True)
CH.mkdir(parents=True, exist_ok=True)
R = lambda n: pd.read_csv(DATA / f"{n}.csv")
date, dept, pos, emp = R("DimDate"), R("DimDepartment"), R("DimPosition"), R("DimEmployee")
app, att, prod, pay, exits = R("FactApplication"), R("FactAttendance"), R("FactProductivity"), R("FactPayroll"), R("FactExit")
dname = dict(zip(dept.DepartmentID, dept.DepartmentName))
pname = dict(zip(pos.PositionID, pos.PositionTitle))
emp["Dept"] = emp.DepartmentID.map(dname)
emp["Hire"] = pd.to_datetime(emp.HireDate)
emp["Exit"] = pd.to_datetime(emp.ExitDate)
app["AP"] = pd.to_datetime(app.AppliedDate)
app["Dept"] = app.DepartmentID.map(dname)
exits["Exit"] = pd.to_datetime(exits.ExitDate)
exits["Dept"] = exits.DepartmentID.map(dname)
att["Dept"] = att.DepartmentID.map(dname)
prod["Dept"] = prod.DepartmentID.map(dname)
pay["Dept"] = pay.DepartmentID.map(dname)
months = sorted(att.MonthStart.unique())
ms_end = {m: pd.Period(m, freq="M").to_timestamp(how="end") for m in months}

res = []
def add(step, key, title, df):
    df.to_csv(Q / f"q{step:02d}_{key}.csv", index=False)
    res.append({"step": step, "key": key, "title": title, "rows": int(len(df)), "cols": list(df.columns)})

end = pd.Timestamp("2025-12-31")
active = emp[(emp.Exit.isna()) | (emp.Exit > end)]
hc_rows, hc_dept_rows = [], []
for m in months:
    me = ms_end[m]
    a = emp[(emp.Hire <= me) & ((emp.Exit.isna()) | (emp.Exit > me))]
    hc_rows.append({"Month": m[:7], "Active": len(a)})
    for d, c in a.groupby("Dept").size().items():
        hc_dept_rows.append({"Month": m[:7], "Dept": d, "Active": int(c)})
hc = pd.DataFrame(hc_rows)
hc_dept = pd.DataFrame(hc_dept_rows)
add(1, "headcount_by_month", "Headcount by month", hc)
add(2, "headcount_by_department", "Headcount by department", hc_dept.groupby("Dept").Active.mean().round(1).rename("AvgHeadcount").reset_index().sort_values("AvgHeadcount", ascending=False))
emp["HireYm"] = emp.Hire.dt.strftime("%Y-%m")
hires_m = emp[emp.Hire >= "2024-01-01"].groupby("HireYm").size().rename("Hires").reset_index()
add(3, "monthly_hires", "Monthly hires trend", hires_m)
exits["ExitYm"] = exits.Exit.dt.strftime("%Y-%m")
exits_m = exits.groupby("ExitYm").size().rename("Exits").reset_index()
add(4, "monthly_attrition", "Monthly attrition (exits)", exits_m)
prev = hc.copy()
prev["Prev"] = prev.Active.shift(1)
prev.loc[prev.index[0], "Prev"] = int(((emp.Hire <= pd.Timestamp("2023-12-31")) & ((emp.Exit.isna()) | (emp.Exit > pd.Timestamp("2023-12-31")))).sum())
att_m = exits_m.merge(prev[["Month", "Prev"]], left_on="ExitYm", right_on="Month", how="left")
att_m["AttritionRatePct"] = (100 * att_m.Exits / att_m.Prev).round(2)
add(5, "attrition_rate_by_month", "Attrition rate by month", att_m[["ExitYm", "Exits", "Prev", "AttritionRatePct"]].rename(columns={"Prev": "HeadcountStart"}))
dept_avg = hc_dept.groupby("Dept").Active.mean().rename("AvgHeadcount")
ex_d = exits.groupby("Dept").size().rename("Exits").reset_index()
att_d = ex_d.merge(dept_avg.reset_index(), on="Dept")
att_d["AttritionRatePct"] = (100 * att_d.Exits / att_d.AvgHeadcount).round(2)
add(6, "attrition_by_department", "Attrition rate by department", att_d.sort_values("AttritionRatePct", ascending=False))
tb = pd.cut(exits.TenureMonths, [0, 12, 24, 36, 200], labels=["<12 months", "12-24 months", "24-36 months", "36+ months"])
ten_att = tb.value_counts().rename("Exits").reset_index()
ten_att.columns = ["TenureBand", "Exits"]
ten_att["SharePct"] = (100 * ten_att.Exits / ten_att.Exits.sum()).round(2)
add(7, "attrition_by_tenure", "Attrition by tenure band", ten_att)
er = exits.ExitReason.value_counts().rename("Exits").reset_index()
er.columns = ["ExitReason", "Exits"]
er["SharePct"] = (100 * er.Exits / er.Exits.sum()).round(2)
add(8, "attrition_by_reason", "Attrition by exit reason", er)
reg = pd.DataFrame({"Exits": [len(exits)], "RegrettableExits": [int(exits.RegrettableFlag.sum())]})
reg["RegrettableSharePct"] = (100 * reg.RegrettableExits / reg.Exits).round(2)
add(9, "regrettable_attrition", "Regrettable attrition share", reg)
ten = ((end - active.Hire).dt.days / 365.25)
add(10, "average_tenure", "Average tenure (active employees)", pd.DataFrame({"ActiveEmployees": [len(active)], "AvgTenureYears": [round(ten.mean(), 2)], "MedianTenureYears": [round(ten.median(), 2)]}))
emp["TenureYears"] = ((end - emp.Hire).dt.days / 365.25)
hired_emps = emp[emp.Hire >= "2024-01-01"]
ten_d = active.assign(TenureYears=((end - active.Hire).dt.days / 365.25)).groupby("Dept").TenureYears.mean().round(2).rename("AvgTenureYears").reset_index().sort_values("AvgTenureYears", ascending=False)
add(11, "tenure_by_department", "Average tenure by department", ten_d)

src = app.groupby("Source").agg(Applications=("ApplicationID", "count"), Hires=("HiredFlag", "sum")).reset_index()
src["HireRatePct"] = (100 * src.Hires / src.Applications).round(2)
src = src.sort_values("Applications", ascending=False)
add(12, "applications_by_source", "Applications by source", src)
fn = pd.DataFrame({"Stage": ["Applied", "Screened", "Interview", "Offer", "Hired"],
                   "Count": [int((app.StageCode >= k).sum()) for k in range(1, 6)]})
fn["ConversionFromPreviousPct"] = (100 * fn.Count / fn.Count.shift(1)).round(2)
add(13, "recruitment_funnel", "Recruitment funnel", fn)
tth = app[app.HiredFlag == 1].TimeToHireDays
add(14, "time_to_hire_overall", "Time to hire (overall)", pd.DataFrame({"Hires": [int(len(tth))], "AvgDays": [round(tth.mean(), 1)], "MedianDays": [round(tth.median(), 1)], "MinDays": [int(tth.min())], "MaxDays": [int(tth.max())]}))
tth_d = app[app.HiredFlag == 1].groupby("Dept").TimeToHireDays.mean().round(1).rename("AvgTimeToHireDays").reset_index().sort_values("AvgTimeToHireDays")
add(15, "time_to_hire_by_department", "Time to hire by department", tth_d)
offers = int((app.StageCode >= 4).sum())
acc = pd.DataFrame({"Offers": [offers], "Hires": [int(app.HiredFlag.sum())]})
acc["OfferAcceptancePct"] = (100 * acc.Hires / acc.Offers).round(2)
add(16, "offer_acceptance_rate", "Offer acceptance rate", acc)
hired = app[app.HiredFlag == 1]
cph_d = hired.groupby("Dept").agg(Hires=("ApplicationID", "count"), CostPerHire=("RecruitmentCostUsd", "mean")).reset_index()
cph_d["CostPerHire"] = cph_d.CostPerHire.round(2)
add(17, "cost_per_hire_by_department", "Cost per hire by department", cph_d.sort_values("CostPerHire", ascending=False))
sp = app.groupby("Source").agg(Applications=("ApplicationID", "count"), Offers=("StageCode", lambda s: int((s >= 4).sum())), Hires=("HiredFlag", "sum")).reset_index()
sp = sp.merge(hired.groupby("Source").agg(AvgTimeToHire=("TimeToHireDays", "mean"), AvgCostPerHire=("RecruitmentCostUsd", "mean")), on="Source", how="left")
sp["HireRatePct"] = (100 * sp.Hires / sp.Applications).round(2)
for c in ["AvgTimeToHire", "AvgCostPerHire"]:
    sp[c] = sp[c].round(1)
add(18, "recruitment_performance_by_source", "Recruitment performance by source", sp.sort_values("HireRatePct", ascending=False))
app["APYm"] = app.AP.dt.strftime("%Y-%m")
app_m = app.groupby("APYm").size().rename("Applications").reset_index()
add(19, "monthly_applications", "Monthly applications trend", app_m)
hires_d = emp[emp.Hire >= "2024-01-01"].groupby(["HireYm", "Dept"]).size().rename("Hires").reset_index()
add(20, "monthly_hires_by_department", "Monthly hires by department", hires_d)

attm = att.groupby("MonthStart").agg(WorkingDays=("WorkingDays", "sum"), PresentDays=("PresentDays", "sum"), AbsentDays=("AbsentDays", "sum"), LeaveDays=("LeaveDays", "sum"), LateArrivals=("LateArrivals", "sum")).reset_index()
attm["AttendanceRatePct"] = (100 * attm.PresentDays / attm.WorkingDays).round(2)
attm["AbsenceRatePct"] = (100 * attm.AbsentDays / attm.WorkingDays).round(2)
add(21, "attendance_trend", "Attendance rate by month", attm[["MonthStart", "AttendanceRatePct", "AbsenceRatePct"]])
att_dpt = att.groupby("Dept").agg(WorkingDays=("WorkingDays", "sum"), PresentDays=("PresentDays", "sum"), AbsentDays=("AbsentDays", "sum"), LateArrivals=("LateArrivals", "sum")).reset_index()
att_dpt["AttendanceRatePct"] = (100 * att_dpt.PresentDays / att_dpt.WorkingDays).round(2)
add(22, "attendance_by_department", "Attendance rate by department", att_dpt.sort_values("AttendanceRatePct", ascending=False))
attm["LateRatePct"] = (100 * attm.LateArrivals / attm.PresentDays).round(2)
add(23, "absence_rate_by_month", "Absence rate by month", attm[["MonthStart", "AbsenceRatePct", "LateRatePct"]])
late_d = att.groupby("Dept").agg(LateArrivals=("LateArrivals", "sum"), PresentDays=("PresentDays", "sum")).reset_index()
late_d["LateRatePct"] = (100 * late_d.LateArrivals / late_d.PresentDays).round(2)
add(24, "late_arrival_by_department", "Late arrival rate by department", late_d.sort_values("LateRatePct", ascending=False))
attm["LeaveUtilizationPct"] = (100 * attm.LeaveDays / attm.WorkingDays).round(2)
add(25, "leave_utilization", "Leave utilization by month", attm[["MonthStart", "LeaveDays", "WorkingDays", "LeaveUtilizationPct"]])

prm = prod.groupby("MonthStart").agg(OutputUnits=("OutputUnits", "sum"), OutputValueUsd=("OutputValueUsd", "sum"), BillableHours=("BillableHours", "sum")).reset_index()
prm["OutputValueUsd"] = prm.OutputValueUsd.round(2)
add(26, "productivity_by_month", "Output value by month", prm)
pr_d = prod.groupby("Dept").agg(OutputUnits=("OutputUnits", "sum"), OutputValueUsd=("OutputValueUsd", "sum"), EmployeeMonths=("EmployeeID", "count")).reset_index()
pr_d["OutputValuePerEmployeeMonth"] = (pr_d.OutputValueUsd / pr_d.EmployeeMonths).round(2)
add(27, "productivity_by_department", "Output value by department", pr_d.sort_values("OutputValueUsd", ascending=False))
pv = prod.groupby("Dept").OutputValueUsd.sum().rename("OutputValueUsd").reset_index()
pv = pv.merge(pay.groupby("Dept").TotalCostUsd.sum().rename("PayrollCostUsd").reset_index(), on="Dept")
pv["RevenuePerPayrollDollar"] = (pv.OutputValueUsd / pv.PayrollCostUsd).round(2)
add(28, "revenue_per_payroll_by_department", "Output value per payroll dollar by department", pv.sort_values("RevenuePerPayrollDollar", ascending=False))
pd_days = prod.merge(att[["EmployeeID", "MonthStart", "PresentDays"]], on=["EmployeeID", "MonthStart"])
pdd = pd_days.groupby("Dept").agg(OutputValueUsd=("OutputValueUsd", "sum"), PresentDays=("PresentDays", "sum")).reset_index()
pdd["OutputValuePerWorkingDay"] = (pdd.OutputValueUsd / pdd.PresentDays).round(2)
add(29, "output_per_working_day", "Output value per working day by department", pdd.sort_values("OutputValuePerWorkingDay", ascending=False))
pym = pay.groupby("MonthStart").agg(BasePayUsd=("BasePayUsd", "sum"), BenefitsUsd=("BenefitsUsd", "sum"), OvertimePayUsd=("OvertimePayUsd", "sum"), TrainingCostUsd=("TrainingCostUsd", "sum"), TotalCostUsd=("TotalCostUsd", "sum")).reset_index().round(2)
add(30, "payroll_cost_by_month", "Payroll cost by month", pym)
pyd = pay.groupby("Dept").agg(BasePayUsd=("BasePayUsd", "sum"), BenefitsUsd=("BenefitsUsd", "sum"), OvertimePayUsd=("OvertimePayUsd", "sum"), TrainingCostUsd=("TrainingCostUsd", "sum"), TotalCostUsd=("TotalCostUsd", "sum"), EmployeeMonths=("EmployeeID", "count")).reset_index().round(2)
add(31, "payroll_by_department", "Payroll cost by department", pyd.sort_values("TotalCostUsd", ascending=False))
pyd["AvgMonthlyCostPerEmployee"] = (pyd.TotalCostUsd / pyd.EmployeeMonths).round(2)
add(32, "cost_per_employee_by_department", "Average monthly cost per employee by department", pyd[["Dept", "EmployeeMonths", "AvgMonthlyCostPerEmployee"]].sort_values("AvgMonthlyCostPerEmployee", ascending=False))
pyd["OvertimeSharePct"] = (100 * pyd.OvertimePayUsd / pyd.TotalCostUsd).round(2)
add(33, "overtime_share", "Overtime share of payroll by department", pyd[["Dept", "OvertimePayUsd", "TotalCostUsd", "OvertimeSharePct"]].sort_values("OvertimeSharePct", ascending=False))
pyd["BenefitsSharePct"] = (100 * pyd.BenefitsUsd / pyd.TotalCostUsd).round(2)
add(34, "benefits_share", "Benefits share of payroll by department", pyd[["Dept", "BenefitsUsd", "TotalCostUsd", "BenefitsSharePct"]].sort_values("BenefitsSharePct", ascending=False))
tr = pay.groupby("Dept").TrainingCostUsd.sum().rename("TrainingCostUsd").reset_index().sort_values("TrainingCostUsd", ascending=False)
tr["TrainingCostUsd"] = tr.TrainingCostUsd.round(2)
add(35, "training_investment", "Training investment by department", tr)
prm2 = prm[["MonthStart", "OutputValueUsd"]].merge(pym[["MonthStart", "TotalCostUsd"]], on="MonthStart")
prm2["OutputPerPayrollDollar"] = (prm2.OutputValueUsd / prm2.TotalCostUsd).round(2)
add(36, "output_vs_payroll_trend", "Output value versus payroll cost by month", prm2)
bands = pd.cut(emp.MonthlySalaryUsd, [0, 3000, 5000, 8000, 100000], labels=["< $3k", "$3-5k", "$5-8k", "$8k+"])
sb = bands.value_counts().rename("Employees").reset_index()
sb.columns = ["SalaryBand", "Employees"]
sb["SharePct"] = (100 * sb.Employees / sb.Employees.sum()).round(2)
add(37, "salary_band_distribution", "Salary band distribution", sb)
g = emp.Gender.value_counts().rename("Employees").reset_index()
g.columns = ["Gender", "Employees"]
g["SharePct"] = (100 * g.Employees / g.Employees.sum()).round(2)
add(38, "gender_distribution", "Gender diversity (overall)", g)
gd = emp.groupby(["Dept", "Gender"]).size().unstack(fill_value=0)
gd["FemaleSharePct"] = (100 * gd.get("Female", 0) / gd.sum(axis=1)).round(2)
add(39, "gender_by_department", "Female representation by department", gd[["FemaleSharePct"]].reset_index().sort_values("FemaleSharePct", ascending=False))
ab = emp.AgeBand.value_counts().rename("Employees").reset_index()
ab.columns = ["AgeBand", "Employees"]
ab["SharePct"] = (100 * ab.Employees / ab.Employees.sum()).round(2)
order = {"20-29": 1, "30-39": 2, "40-49": 3, "50+": 4}
ab["o"] = ab.AgeBand.map(order)
add(40, "age_band_distribution", "Age band distribution", ab.sort_values("o").drop(columns="o"))
et = emp.EmploymentType.value_counts().rename("Employees").reset_index()
et.columns = ["EmploymentType", "Employees"]
et["SharePct"] = (100 * et.Employees / et.Employees.sum()).round(2)
add(41, "employment_type_mix", "Employment type mix", et)
pf = emp.PerformanceRating.value_counts().sort_index().rename("Employees").reset_index()
pf.columns = ["PerformanceRating", "Employees"]
pf["SharePct"] = (100 * pf.Employees / pf.Employees.sum()).round(2)
add(42, "performance_distribution", "Performance rating distribution", pf)
ep = exits.groupby("PerformanceRating") if "PerformanceRating" in exits else exits.merge(emp[["EmployeeID", "PerformanceRating"]], on="EmployeeID").groupby("PerformanceRating")
epr = ep.size().rename("Exits").reset_index()
epr = epr.merge(emp.groupby("PerformanceRating").size().rename("Headcount").reset_index(), on="PerformanceRating")
epr["ExitRatePct"] = (100 * epr.Exits / epr.Headcount).round(2)
add(43, "attrition_by_performance", "Attrition by performance rating", epr)
pr_d["OutputValuePerEmployee"] = (pr_d.OutputValueUsd / pr_d.EmployeeMonths).round(2)
add(44, "output_per_employee", "Output value per employee by department", pr_d[["Dept", "EmployeeMonths", "OutputValuePerEmployee"]].sort_values("OutputValuePerEmployee", ascending=False))
md = emp.groupby("Dept").agg(Employees=("EmployeeID", "count"), AvgSalary=("MonthlySalaryUsd", "mean"), AvgRating=("PerformanceRating", "mean")).reset_index()
md["AvgSalary"] = md.AvgSalary.round(2)
md["AvgRating"] = md.AvgRating.round(2)
add(45, "workforce_cost_profile", "Workforce cost profile by department", md.sort_values("AvgSalary", ascending=False))
dep = emp[["DepartmentID", "PositionID"]].drop_duplicates()
dq1 = pd.DataFrame({"NegativeSalary": [int((emp.MonthlySalaryUsd <= 0).sum())],
                    "BadAttendance": [int((att.PresentDays > att.WorkingDays).sum() + (att.PresentDays < 0).sum())],
                    "NegativeOutput": [int((prod.OutputValueUsd < 0).sum())],
                    "MissingExitReason": [int(((emp.ExitDate != "") & (emp.ExitReason == "")).sum())],
                    "HireAfterExit": [int(((emp.ExitDate != "") & (emp.HireDate > emp.ExitDate)).sum())]})
add(46, "dq_null_invalid", "Data quality: null and invalid records", dq1)
dq2 = pd.DataFrame({"OrphanEmployeeDept": [int((~emp.DepartmentID.isin(dept.DepartmentID)).sum())],
                    "OrphanEmployeePosition": [int((~emp.PositionID.isin(pos.PositionID)).sum())],
                    "OrphanAttendanceEmployee": [int((~att.EmployeeID.isin(emp.EmployeeID)).sum())],
                    "OrphanPayrollEmployee": [int((~pay.EmployeeID.isin(emp.EmployeeID)).sum())],
                    "OrphanApplicationDept": [int((~app.DepartmentID.isin(dept.DepartmentID)).sum())]})
add(47, "dq_orphans", "Data quality: orphan foreign keys", dq2)
ctrl = pd.DataFrame({"Employees": [len(emp)], "ActiveEmployees": [len(active)], "Hires": [int(len(hired_emps))],
                     "Exits": [len(exits)], "Applications": [len(app)], "RecruitmentHires": [int(app.HiredFlag.sum())],
                     "PayrollCostUsd": [round(pay.TotalCostUsd.sum(), 2)], "OutputValueUsd": [round(prod.OutputValueUsd.sum(), 2)],
                     "AvgTimeToHireDays": [round(app[app.HiredFlag == 1].TimeToHireDays.mean(), 1)]})
add(48, "kpi_control_totals", "KPI control totals", ctrl)

plt.rcParams.update({"figure.dpi": 140, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9})
def save(fig, name):
    fig.tight_layout(); fig.savefig(CH / name); plt.close(fig)
fig, ax = plt.subplots(figsize=(8, 3.4))
x = np.arange(len(hc)); ax.plot(x, hc.Active, color="#0f766e"); ax.set_xticks(x[::3]); ax.set_xticklabels(hc.Month[::3], rotation=45, ha="right"); ax.set_title("Active headcount by month")
save(fig, "headcount_trend.png")
fig, ax = plt.subplots(figsize=(7, 3.4))
s = att_d.sort_values("AttritionRatePct"); ax.barh(s.Dept, s.AttritionRatePct, color="#b45309"); ax.set_title("Attrition rate by department (%)")
save(fig, "attrition_by_department.png")
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.bar(fn.Stage, fn.Count, color="#0f766e"); ax.set_title("Recruitment funnel (applications reaching stage)")
save(fig, "recruitment_funnel.png")
fig, ax = plt.subplots(figsize=(8, 3.4))
x = np.arange(len(attm)); ax.plot(x, attm.AttendanceRatePct, color="#0f766e"); ax.set_xticks(x[::3]); ax.set_xticklabels(attm.MonthStart[::3], rotation=45, ha="right"); ax.set_title("Attendance rate by month (%)")
save(fig, "attendance_trend.png")
fig, ax = plt.subplots(figsize=(7, 3.4))
s = pyd.sort_values("TotalCostUsd"); ax.barh(s.Dept, s.TotalCostUsd / 1000, color="#7c3aed"); ax.set_title("Payroll cost by department ($k)")
save(fig, "payroll_by_department.png")
fig, ax = plt.subplots(figsize=(7, 3.4))
s = pr_d.sort_values("OutputValuePerEmployee"); ax.barh(s.Dept, s.OutputValuePerEmployee / 1000, color="#b45309"); ax.set_title("Output value per employee-month by department ($k)")
save(fig, "productivity_by_department.png")

summary = {
    "employees": int(len(emp)), "active_headcount": int(len(active)), "avg_headcount": int(round(hc.Active.mean())),
    "hires_total": int(len(hired_emps)), "exits_total": int(len(exits)),
    "attrition_rate_pct": round(100 * len(exits) / hc.Active.mean(), 2),
    "avg_tenure_years": round(float(ten.mean()), 2),
    "applications": int(len(app)), "recruitment_hires": int(app.HiredFlag.sum()),
    "time_to_hire_days": round(float(app[app.HiredFlag == 1].TimeToHireDays.mean()), 1),
    "offer_acceptance_pct": round(100 * app.HiredFlag.sum() / offers, 2),
    "attendance_rate_pct": round(100 * att.PresentDays.sum() / att.WorkingDays.sum(), 2),
    "payroll_cost_usd": round(float(pay.TotalCostUsd.sum()), 2),
    "output_value_usd": round(float(prod.OutputValueUsd.sum()), 2),
    "output_per_payroll": round(float(prod.OutputValueUsd.sum() / pay.TotalCostUsd.sum()), 2),
    "cost_per_hire": round(float(hired.RecruitmentCostUsd.mean()), 2),
    "dq_issues": int(dq1.values.sum() + dq2.values.sum()),
}
meta = {"phase": 15, "title": "Human Resources & Workforce Analytics", "steps": len(res), "results": res, "summary": summary}
(OUT / "summary.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print("results", len(res))
print(json.dumps(summary, indent=1))
