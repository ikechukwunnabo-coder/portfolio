from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1] / "data"
root.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(1604)
dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")
DimDate = pd.DataFrame({"DateKey": dates.strftime("%Y%m%d").astype(int), "FullDate": dates.strftime("%Y-%m-%d"),
                        "Year": dates.year, "Month": dates.month, "MonthName": dates.strftime("%b"),
                        "Quarter": "Q" + ((dates.month - 1) // 3 + 1).astype(str),
                        "DayOfWeekNum": dates.day_of_week + 1, "DayOfWeek": dates.strftime("%a")})

regions = [(1, "Lagos", "South-West", 15_400_000), (2, "Abuja FCT", "North-Central", 3_600_000),
           (3, "Kano", "North-West", 13_100_000), (4, "Rivers", "South-South", 5_100_000),
           (5, "Oyo", "South-West", 8_200_000), (6, "Enugu", "South-East", 4_100_000),
           (7, "Kaduna", "North-West", 9_000_000), (8, "Delta", "South-South", 5_600_000)]
DimRegion = pd.DataFrame(regions, columns=["RegionID", "RegionName", "Zone", "BasePopulation"])

depts = [(1, "Health", "Social", 900), (2, "Education", "Social", 1100), (3, "Infrastructure", "Economic", 800),
         (4, "Security & Defence", "Administration", 700), (5, "Agriculture", "Economic", 400),
         (6, "Transport", "Economic", 450), (7, "Water Resources", "Economic", 300),
         (8, "Environment", "Social", 200), (9, "Trade & Industry", "Economic", 250),
         (10, "Finance & Planning", "Administration", 180)]
DimDepartment = pd.DataFrame(depts, columns=["DepartmentID", "DepartmentName", "Sector", "AnnualBudgetUsdM"])

srcs = [(1, "PAYE Tax", "Tax"), (2, "VAT", "Tax"), (3, "Corporate Tax", "Tax"),
        (4, "Import Duties", "Tax"), (5, "Licences & Permits", "Non-tax"), (6, "Fees & Charges", "Non-tax")]
DimRevenueSource = pd.DataFrame(srcs, columns=["SourceID", "SourceName", "RevenueType"])
rev_base = {1: 120, 2: 140, 3: 90, 4: 65, 5: 25, 6: 20}

services = [(1, "Primary Healthcare", 1), (2, "Public Schools", 2), (3, "Road Maintenance", 3),
            (4, "Water Supply", 7), (5, "Waste Management", 8), (6, "Public Transport", 6),
            (7, "Business Licensing", 9), (8, "Social Grants", 10)]
DimService = pd.DataFrame(services, columns=["ServiceID", "ServiceName", "DepartmentID"])

demo = []
for r in DimRegion.itertuples():
    for yr, g in [(2024, 1.0), (2025, 1.025)]:
        pop = int(r.BasePopulation * g)
        for band, share in [("0-14", 0.28), ("15-64", 0.65), ("65+", 0.07)]:
            for gen, gs in [("Female", 0.502), ("Male", 0.498)]:
                demo.append({"RegionID": r.RegionID, "Year": yr, "AgeBand": band, "Gender": gen,
                             "Population": int(pop * share * gs)})
DimDemographic = pd.DataFrame(demo)
pop_of = DimDemographic[DimDemographic.Year == 2025].groupby("RegionID").Population.sum().to_dict()

months = pd.period_range("2024-01", "2025-12", freq="M")
budget = []
for d in DimDepartment.itertuples():
    for yr in (2024, 2025):
        growth = 1.08 if yr == 2025 else 1.0
        annual = d.AnnualBudgetUsdM * 1_000_000 * growth
        for q in range(1, 5):
            orig = annual / 4
            rev = orig * rng.uniform(0.92, 1.08)
            released = rev * rng.uniform(0.85, 0.99)
            budget.append({"BudgetID": len(budget) + 1, "DepartmentID": d.DepartmentID, "Year": yr,
                           "Quarter": q, "OriginalBudgetUsd": round(orig, 2), "RevisedBudgetUsd": round(rev, 2),
                           "ReleasedUsd": round(released, 2)})
FactBudget = pd.DataFrame(budget)

rev = []
region_share = {r.RegionID: pop_of[r.RegionID] / sum(pop_of.values()) for r in DimRegion.itertuples()}
region_w = np.array([region_share[i] for i in range(1, 9)])
for m in months:
    seasonal = 1 + 0.15 * np.sin((m.month - 1) / 12 * 2 * np.pi)
    for s in DimRevenueSource.itertuples():
        for r in DimRegion.itertuples():
            assessed = rev_base[s.SourceID] * 1_000_000 * seasonal * region_share[r.RegionID] * rng.uniform(0.85, 1.15)
            rate = rng.uniform(0.72, 0.95) if s.RevenueType == "Tax" else rng.uniform(0.65, 0.90)
            rev.append({"RevenueID": len(rev) + 1, "DateKey": int(m.strftime("%Y%m01")),
                        "MonthStart": m.to_timestamp().strftime("%Y-%m-%d"), "RegionID": r.RegionID,
                        "SourceID": s.SourceID, "AssessedUsd": round(assessed, 2),
                        "CollectedUsd": round(assessed * rate, 2)})
FactRevenueCollection = pd.DataFrame(rev)

cats = ["Personnel", "Goods & Services", "Capital Projects", "Transfers", "Debt Service"]
cat_w = [0.34, 0.22, 0.30, 0.09, 0.05]
exp = []
for d in DimDepartment.itertuples():
    for yr in (2024, 2025):
        rows = FactBudget[(FactBudget.DepartmentID == d.DepartmentID) & (FactBudget.Year == yr)]
        target = rows.ReleasedUsd.sum() * rng.uniform(0.90, 1.02)
        raw = []
        for m in months:
            if m.year != yr:
                continue
            for r in DimRegion.itertuples():
                for c, w in zip(cats, cat_w):
                    raw.append([m, r.RegionID, c, w * region_share[r.RegionID] * rng.uniform(0.7, 1.3)])
        tot = sum(x[3] for x in raw)
        for m, rid, c, v in raw:
            exp.append({"ExpenditureID": len(exp) + 1, "DateKey": int(m.strftime("%Y%m01")),
                        "MonthStart": m.to_timestamp().strftime("%Y-%m-%d"), "DepartmentID": d.DepartmentID,
                        "RegionID": rid, "Category": c, "AmountUsd": round(target * v / tot, 2)})
FactExpenditure = pd.DataFrame(exp)

svc = []
svc_wait = {1: 9, 2: 6, 3: 18, 4: 12, 5: 7, 6: 11, 7: 4, 8: 8}
svc_rate = {1: 0.9, 2: 0.8, 3: 0.6, 4: 0.7, 5: 0.75, 6: 0.65, 7: 0.85, 8: 0.7}
for s in DimService.itertuples():
    for m in months:
        for r in DimRegion.itertuples():
            base = 4000 * svc_rate[s.ServiceID]
            req = int(base * pop_of[r.RegionID] / 8_000_000 * rng.uniform(0.75, 1.25) / 12 * 12)
            resolved = int(req * rng.uniform(0.84, 0.97))
            backlog = int(req * rng.uniform(0.08, 0.20))
            svc.append({"ServiceDeliveryID": len(svc) + 1, "DateKey": int(m.strftime("%Y%m01")),
                        "MonthStart": m.to_timestamp().strftime("%Y-%m-%d"), "ServiceID": s.ServiceID,
                        "RegionID": r.RegionID, "Requests": req, "Resolved": resolved, "Backlog": backlog,
                        "AvgWaitDays": round(svc_wait[s.ServiceID] * rng.uniform(0.8, 1.35), 1),
                        "SatisfactionScore": round(rng.uniform(65, 92), 1)})
FactServiceDelivery = pd.DataFrame(svc)

for name, df in [("DimDate", DimDate), ("DimRegion", DimRegion), ("DimDepartment", DimDepartment),
                 ("DimRevenueSource", DimRevenueSource), ("DimService", DimService),
                 ("DimDemographic", DimDemographic), ("FactBudget", FactBudget),
                 ("FactRevenueCollection", FactRevenueCollection), ("FactExpenditure", FactExpenditure),
                 ("FactServiceDelivery", FactServiceDelivery)]:
    df.to_csv(root / f"{name}.csv", index=False)
    print(name, len(df))
