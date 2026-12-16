from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1] / "data"
root.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(1504)
dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")
DimDate = pd.DataFrame({"DateKey": dates.strftime("%Y%m%d").astype(int), "FullDate": dates.strftime("%Y-%m-%d"),
                        "Year": dates.year, "Month": dates.month, "MonthName": dates.strftime("%b"),
                        "Quarter": "Q" + ((dates.month - 1) // 3 + 1).astype(str),
                        "DayOfWeekNum": dates.day_of_week + 1, "DayOfWeek": dates.strftime("%a")})

depts = [(1, "Engineering", "Technology", "CC-ENG"), (2, "Sales", "Commercial", "CC-SAL"),
         (3, "Marketing", "Commercial", "CC-MKT"), (4, "Finance", "Corporate", "CC-FIN"),
         (5, "Operations", "Corporate", "CC-OPS"), (6, "HR", "Corporate", "CC-HR"),
         (7, "Customer Success", "Commercial", "CC-CS"), (8, "IT", "Technology", "CC-IT")]
DimDepartment = pd.DataFrame(depts, columns=["DepartmentID", "DepartmentName", "Division", "CostCenter"])

titles = {
 "Engineering": [("Software Engineer", "G3"), ("Senior Engineer", "G4")],
 "Sales": [("Account Executive", "G2"), ("Sales Manager", "G4")],
 "Marketing": [("Marketing Specialist", "G2"), ("Marketing Manager", "G4")],
 "Finance": [("Financial Analyst", "G3"), ("Finance Manager", "G4")],
 "Operations": [("Operations Coordinator", "G1"), ("Operations Manager", "G4")],
 "HR": [("HR Specialist", "G2"), ("HR Manager", "G4")],
 "Customer Success": [("Customer Success Rep", "G2"), ("Customer Success Manager", "G3")],
 "IT": [("IT Support Analyst", "G2"), ("IT Administrator", "G3")]}
band = {"G1": (2400, 3200), "G2": (3200, 4800), "G3": (4800, 7200), "G4": (7200, 11000), "G5": (11000, 16000)}
pos, pid = [], 1
for d in DimDepartment.itertuples():
    for title, g in titles[d.DepartmentName]:
        pos.append({"PositionID": pid, "PositionTitle": title, "DepartmentID": d.DepartmentID, "Grade": g,
                    "MinSalary": band[g][0], "MaxSalary": band[g][1]})
        pid += 1
DimPosition = pd.DataFrame(pos)
pos_dept = dict(zip(DimPosition.PositionID, DimPosition.DepartmentID))
pos_band = dict(zip(DimPosition.PositionID, DimPosition.Grade))
pos_by_dept = DimPosition.groupby("DepartmentID").PositionID.apply(list).to_dict()

dept_ids = [d[0] for d in depts]
dept_w = np.array([0.18, 0.22, 0.12, 0.08, 0.14, 0.06, 0.14, 0.06])
exit_p = {1: 0.22, 2: 0.38, 3: 0.27, 4: 0.16, 5: 0.32, 6: 0.18, 7: 0.40, 8: 0.24}
reasons = ["Compensation", "Career Growth", "Management", "Work-Life Balance", "Relocation", "Performance", "Personal"]
reason_w = [0.24, 0.24, 0.16, 0.12, 0.08, 0.08, 0.08]
genders = ["Female", "Male", "Non-binary"]; gender_w = [0.47, 0.51, 0.02]
ages = ["20-29", "30-39", "40-49", "50+"]; age_w = [0.26, 0.42, 0.22, 0.10]
etypes = ["Full-time", "Part-time", "Contract"]; etype_w = [0.80, 0.08, 0.12]
cities = ["Lagos", "Abuja", "Port Harcourt", "Remote"]
year_w = [0.14, 0.18, 0.20, 0.24, 0.24]
years = [2021, 2022, 2023, 2024, 2025]
emp, exits = [], []
eid = 1
for _ in range(700):
    dept = int(rng.choice(dept_ids, p=dept_w))
    position = int(rng.choice(pos_by_dept[dept]))
    grade = pos_band[position]
    salary = int(round(rng.uniform(*band[grade]) / 50) * 50)
    year = int(rng.choice(years, p=year_w))
    day_max = 319 if year == 2025 else 364
    hire = pd.Timestamp(f"{year}-01-01") + pd.to_timedelta(int(rng.integers(0, day_max + 1)), unit="D")
    rating = int(rng.choice([1, 2, 3, 4, 5], p=[0.04, 0.08, 0.28, 0.42, 0.18]))
    exit_date, reason, reg = None, "", 0
    if rng.random() < exit_p[dept]:
        start = max(hire + pd.Timedelta(days=180), pd.Timestamp("2024-01-01"))
        end = pd.Timestamp("2025-12-20")
        if start < end:
            exit_date = start + pd.to_timedelta(int(rng.integers(0, (end - start).days + 1)), unit="D")
            reason = str(rng.choice(reasons, p=reason_w))
            reg = int((rating >= 4 and rng.random() < 0.7) or (rating < 4 and rng.random() < 0.2))
    emp.append({"EmployeeID": eid, "EmployeeCode": f"EMP{eid:04d}", "DepartmentID": dept, "PositionID": position,
                "HireDate": hire.strftime("%Y-%m-%d"), "ExitDate": exit_date.strftime("%Y-%m-%d") if exit_date is not None else "",
                "ExitReason": reason, "RegrettableFlag": reg, "Gender": str(rng.choice(genders, p=gender_w)),
                "AgeBand": str(rng.choice(ages, p=age_w)), "EmploymentType": str(rng.choice(etypes, p=etype_w)),
                "Location": str(rng.choice(cities)), "MonthlySalaryUsd": salary, "PerformanceRating": rating})
    if exit_date is not None:
        months = (exit_date.year - hire.year) * 12 + exit_date.month - hire.month
        exits.append({"ExitID": len(exits) + 1, "EmployeeID": eid, "ExitDate": exit_date.strftime("%Y-%m-%d"),
                      "DateKey": int(exit_date.strftime("%Y%m%d")), "DepartmentID": dept, "ExitReason": reason,
                      "RegrettableFlag": reg, "TenureMonths": max(1, months)})
    eid += 1
DimEmployee = pd.DataFrame(emp)
FactExit = pd.DataFrame(exits)
DimEmployee["DeptName"] = DimEmployee.DepartmentID.map(dict(zip(DimDepartment.DepartmentID, DimDepartment.DepartmentName)))

sources = ["Referral", "LinkedIn", "Job Board", "Agency", "Company Website", "Campus"]
src_w = [0.18, 0.28, 0.22, 0.10, 0.14, 0.08]
src_cost = {"Referral": 1200, "LinkedIn": 2600, "Job Board": 1800, "Agency": 5200, "Company Website": 900, "Campus": 1500}
hired_emps = DimEmployee[DimEmployee.HireDate >= "2024-01-01"]
apps, aid = [], 1
for e in hired_emps.itertuples():
    src = str(rng.choice(sources, p=src_w))
    tth = int(rng.integers(18, 71))
    applied = pd.Timestamp(e.HireDate) - pd.Timedelta(days=tth)
    apps.append({"ApplicationID": aid, "AppliedDateKey": int(applied.strftime("%Y%m%d")),
                 "AppliedDate": applied.strftime("%Y-%m-%d"), "DepartmentID": e.DepartmentID, "Source": src,
                 "StageCode": 5, "StageName": "Hired", "HiredFlag": 1, "TimeToHireDays": tth,
                 "RecruitmentCostUsd": round(src_cost[src] * rng.uniform(0.85, 1.2), 2)})
    aid += 1
remaining = 3000 - len(apps)
stage_choices = [4, 3, 2, 1]
stage_w = [0.085, 0.27, 0.35, 0.295]
stage_names = {1: "Applied", 2: "Screened", 3: "Interview", 4: "Offer", 5: "Hired"}
for _ in range(remaining):
    dept = int(rng.choice(dept_ids, p=dept_w))
    stage = int(rng.choice(stage_choices, p=stage_w))
    applied = pd.Timestamp("2024-01-01") + pd.to_timedelta(int(rng.integers(0, 690)), unit="D")
    apps.append({"ApplicationID": aid, "AppliedDateKey": int(applied.strftime("%Y%m%d")),
                 "AppliedDate": applied.strftime("%Y-%m-%d"), "DepartmentID": dept,
                 "Source": str(rng.choice(sources, p=src_w)), "StageCode": stage,
                 "StageName": stage_names[stage], "HiredFlag": 0, "TimeToHireDays": np.nan,
                 "RecruitmentCostUsd": np.nan})
    aid += 1
FactApplication = pd.DataFrame(apps)

months = pd.period_range("2024-01", "2025-12", freq="M")
factor = {1: 4.0, 2: 6.0, 3: 5.0, 4: 2.5, 5: 3.0, 6: 2.2, 7: 4.5, 8: 3.2}
att, prod, pay = [], [], []
for e in DimEmployee.itertuples():
    hire = pd.Timestamp(e.HireDate)
    exitd = pd.Timestamp(e.ExitDate) if e.ExitDate else None
    for m in months:
        ms, me = m.to_timestamp(how="start"), m.to_timestamp(how="end")
        if ms < hire.replace(day=1):
            continue
        if ms == hire.replace(day=1) and hire.day > 15:
            continue
        if exitd is not None and me >= exitd:
            continue
        wd = int(np.busday_count(ms.date(), (me + pd.Timedelta(days=1)).date()))
        absent = min(wd, int(rng.poisson(0.5)))
        leave = int(rng.integers(0, 4))
        present = max(0, wd - absent - leave)
        late = int(rng.poisson(1.0))
        att.append({"AttendanceID": len(att) + 1, "DateKey": int(ms.strftime("%Y%m%d")),
                    "MonthStart": ms.strftime("%Y-%m-%d"), "EmployeeID": e.EmployeeID, "DepartmentID": e.DepartmentID,
                    "WorkingDays": wd, "PresentDays": present, "AbsentDays": absent, "LeaveDays": leave,
                    "LateArrivals": late})
        outval = round(e.MonthlySalaryUsd * factor[e.DepartmentID] * rng.uniform(0.8, 1.2) * (present / wd), 2)
        prod.append({"ProductivityID": len(prod) + 1, "DateKey": int(ms.strftime("%Y%m%d")),
                     "MonthStart": ms.strftime("%Y-%m-%d"), "EmployeeID": e.EmployeeID, "DepartmentID": e.DepartmentID,
                     "OutputUnits": int(rng.integers(20, 180)), "OutputValueUsd": outval,
                     "BillableHours": round(present * 6.5 * rng.uniform(0.85, 1.05), 1)})
        base = e.MonthlySalaryUsd
        benefits = round(base * 0.12, 2)
        overtime = round(base * rng.uniform(0, 0.06), 2)
        train = round(rng.uniform(40, 500), 2) if rng.random() < 0.15 else 0.0
        pay.append({"PayrollID": len(pay) + 1, "DateKey": int(ms.strftime("%Y%m%d")),
                    "MonthStart": ms.strftime("%Y-%m-%d"), "EmployeeID": e.EmployeeID, "DepartmentID": e.DepartmentID,
                    "BasePayUsd": base, "BenefitsUsd": benefits, "OvertimePayUsd": overtime,
                    "TrainingCostUsd": train, "TotalCostUsd": round(base + benefits + overtime + train, 2)})
FactAttendance = pd.DataFrame(att)
FactProductivity = pd.DataFrame(prod)
FactPayroll = pd.DataFrame(pay)

for name, df in [("DimDate", DimDate), ("DimDepartment", DimDepartment), ("DimPosition", DimPosition),
                 ("DimEmployee", DimEmployee.drop(columns=["DeptName"])), ("FactApplication", FactApplication),
                 ("FactAttendance", FactAttendance), ("FactProductivity", FactProductivity),
                 ("FactPayroll", FactPayroll), ("FactExit", FactExit)]:
    df.to_csv(root / f"{name}.csv", index=False)
    print(name, len(df))
