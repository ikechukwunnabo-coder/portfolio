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
date, region, dept, src, svc, demo = R("DimDate"), R("DimRegion"), R("DimDepartment"), R("DimRevenueSource"), R("DimService"), R("DimDemographic")
bud, rev, exp, sd = R("FactBudget"), R("FactRevenueCollection"), R("FactExpenditure"), R("FactServiceDelivery")
rname = dict(zip(region.RegionID, region.RegionName))
dname = dict(zip(dept.DepartmentID, dept.DepartmentName))
sname = dict(zip(src.SourceID, src.SourceName))
svname = dict(zip(svc.ServiceID, svc.ServiceName))
for df in (rev, exp, sd, bud):
    df["Month"] = df.MonthStart.str[:7] if "MonthStart" in df else ""
rev["Region"] = rev.RegionID.map(rname); rev["Source"] = rev.SourceID.map(sname)
exp["Dept"] = exp.DepartmentID.map(dname); exp["Region"] = exp.RegionID.map(rname)
sd["Service"] = sd.ServiceID.map(svname); sd["Region"] = sd.RegionID.map(rname)
bud["Dept"] = bud.DepartmentID.map(dname)
dept["Dept"] = dept.DepartmentName
svc["Dept"] = svc.DepartmentID.map(dname)
pop25 = demo[demo.Year == 2025].groupby("RegionID").Population.sum()
pop25n = dict(zip(pop25.index, pop25.values))
tot_pop = int(pop25.sum())
svc_dept = dict(zip(svc.ServiceID, svc.DepartmentID))

res = []
def add(step, key, title, df):
    df.to_csv(Q / f"q{step:02d}_{key}.csv", index=False)
    res.append({"step": step, "key": key, "title": title, "rows": int(len(df)), "cols": list(df.columns)})

bd = bud.groupby("Dept").agg(OriginalBudgetUsd=("OriginalBudgetUsd", "sum"), RevisedBudgetUsd=("RevisedBudgetUsd", "sum"), ReleasedUsd=("ReleasedUsd", "sum")).reset_index().round(2)
add(1, "budget_by_department", "Budget allocation by department", bd.sort_values("ReleasedUsd", ascending=False))
by = bud.groupby("Year").agg(OriginalBudgetUsd=("OriginalBudgetUsd", "sum"), RevisedBudgetUsd=("RevisedBudgetUsd", "sum"), ReleasedUsd=("ReleasedUsd", "sum")).reset_index().round(2)
add(2, "budget_by_year", "Total budget by year", by)
bv = bud.groupby("Dept").agg(OriginalBudgetUsd=("OriginalBudgetUsd", "sum"), RevisedBudgetUsd=("RevisedBudgetUsd", "sum")).reset_index()
bv["VarianceUsd"] = (bv.RevisedBudgetUsd - bv.OriginalBudgetUsd).round(2)
bv["VariancePct"] = (100 * bv.VarianceUsd / bv.OriginalBudgetUsd).round(2)
add(3, "revised_vs_original_budget", "Revised versus original budget", bv.sort_values("VariancePct", ascending=False).round(2))
rel = bud.groupby("Dept").agg(RevisedBudgetUsd=("RevisedBudgetUsd", "sum"), ReleasedUsd=("ReleasedUsd", "sum")).reset_index()
rel["ReleaseRatePct"] = (100 * rel.ReleasedUsd / rel.RevisedBudgetUsd).round(2)
add(4, "budget_release_rate", "Budget release rate by department", rel.sort_values("ReleaseRatePct", ascending=False).round(2))
exp_d = exp.groupby("Dept").AmountUsd.sum().rename("ExpenditureUsd").reset_index()
util = rel.merge(exp_d, on="Dept")
util["UtilisationPct"] = (100 * util.ExpenditureUsd / util.ReleasedUsd).round(2)
add(5, "budget_utilisation", "Budget utilisation by department", util.sort_values("UtilisationPct", ascending=False).round(2))
us = util.copy()
us["UnderspendUsd"] = (us.ReleasedUsd - us.ExpenditureUsd).round(2)
add(6, "underspend_by_department", "Underspend versus budget release by department", us[["Dept", "ReleasedUsd", "ExpenditureUsd", "UnderspendUsd"]].sort_values("UnderspendUsd", ascending=False).round(2))
qb = bud.groupby(["Year", "Quarter"]).ReleasedUsd.sum().reset_index().round(2)
add(7, "quarterly_budget_release", "Quarterly budget release trend", qb)
rs = rev.groupby("Source").agg(AssessedUsd=("AssessedUsd", "sum"), CollectedUsd=("CollectedUsd", "sum")).reset_index().round(2)
add(8, "revenue_by_source", "Revenue collected by source", rs.assign(SharePct=(100 * rs.CollectedUsd / rs.CollectedUsd.sum()).round(2)).sort_values("CollectedUsd", ascending=False))
rr = rev.groupby("Region").agg(AssessedUsd=("AssessedUsd", "sum"), CollectedUsd=("CollectedUsd", "sum")).reset_index().round(2)
add(9, "revenue_by_region", "Revenue collected by region", rr.sort_values("CollectedUsd", ascending=False))
rm = rev.groupby("Month").agg(AssessedUsd=("AssessedUsd", "sum"), CollectedUsd=("CollectedUsd", "sum")).reset_index().round(2)
add(10, "monthly_revenue_trend", "Monthly revenue trend", rm)
rs["CollectionEfficiencyPct"] = (100 * rs.CollectedUsd / rs.AssessedUsd).round(2)
add(11, "collection_efficiency_by_source", "Collection efficiency by source", rs[["Source", "AssessedUsd", "CollectedUsd", "CollectionEfficiencyPct"]].sort_values("CollectionEfficiencyPct", ascending=False))
sxr = rev.groupby(["Source", "Region"]).CollectedUsd.sum().reset_index().sort_values("CollectedUsd", ascending=False).head(12).round(2)
add(12, "revenue_by_source_and_region", "Revenue by source and region (top 12)", sxr)
ry = rev.assign(Year=rev.Month.str[:4]).groupby("Year").CollectedUsd.sum().reset_index().round(2)
ry["GrowthPct"] = (100 * ry.CollectedUsd.pct_change()).fillna(0).round(2)
add(13, "revenue_growth_yoy", "Revenue growth year over year", ry)
rt = rev.merge(src[["SourceID", "RevenueType"]], on="SourceID").groupby("RevenueType").CollectedUsd.sum().reset_index().round(2)
rt["SharePct"] = (100 * rt.CollectedUsd / rt.CollectedUsd.sum()).round(2)
add(14, "tax_vs_nontax_share", "Tax versus non-tax revenue share", rt)
pc = rev.groupby("RegionID").CollectedUsd.sum().rename("CollectedUsd").reset_index()
pc["Region"] = pc.RegionID.map(rname)
pc["Population"] = pc.RegionID.map(pop25n)
pc["RevenuePerCapitaUsd"] = (pc.CollectedUsd / pc.Population).round(2)
add(15, "revenue_per_capita", "Revenue per capita by region", pc[["Region", "Population", "CollectedUsd", "RevenuePerCapitaUsd"]].sort_values("RevenuePerCapitaUsd", ascending=False))
add(16, "top_revenue_regions", "Top revenue regions", rr.sort_values("CollectedUsd", ascending=False).head(5))
ed = exp.groupby("Dept").AmountUsd.sum().rename("ExpenditureUsd").reset_index().round(2)
add(17, "expenditure_by_department", "Public expenditure by department", ed.sort_values("ExpenditureUsd", ascending=False))
ec = exp.groupby("Category").AmountUsd.sum().rename("ExpenditureUsd").reset_index().round(2)
ec["SharePct"] = (100 * ec.ExpenditureUsd / ec.ExpenditureUsd.sum()).round(2)
add(18, "expenditure_by_category", "Expenditure by category", ec.sort_values("ExpenditureUsd", ascending=False))
er = exp.groupby("Region").AmountUsd.sum().rename("ExpenditureUsd").reset_index().round(2)
add(19, "expenditure_by_region", "Expenditure by region", er.sort_values("ExpenditureUsd", ascending=False))
em = exp.groupby("Month").AmountUsd.sum().rename("ExpenditureUsd").reset_index().round(2)
add(20, "monthly_expenditure_trend", "Monthly expenditure trend", em)
var = rel.merge(exp_d, on="Dept")
var["VarianceUsd"] = (var.ReleasedUsd - var.ExpenditureUsd).round(2)
var["ExecutionPct"] = (100 * var.ExpenditureUsd / var.ReleasedUsd).round(2)
add(21, "expenditure_vs_budget_variance", "Expenditure versus budget variance by department", var[["Dept", "ReleasedUsd", "ExpenditureUsd", "VarianceUsd", "ExecutionPct"]].sort_values("VarianceUsd", ascending=False).round(2))
cap = ec.copy()
cap["ExpenditureType"] = np.where(cap.Category == "Capital Projects", "Capital", "Recurrent")
cs = cap.groupby("ExpenditureType").ExpenditureUsd.sum().reset_index().round(2)
cs["SharePct"] = (100 * cs.ExpenditureUsd / cs.ExpenditureUsd.sum()).round(2)
add(22, "capital_vs_recurrent", "Capital versus recurrent expenditure", cs)
epc = exp.groupby("RegionID").AmountUsd.sum().rename("ExpenditureUsd").reset_index()
epc["Region"] = epc.RegionID.map(rname)
epc["Population"] = epc.RegionID.map(pop25n)
epc["ExpenditurePerCapitaUsd"] = (epc.ExpenditureUsd / epc.Population).round(2)
add(23, "expenditure_per_capita", "Expenditure per capita by region", epc[["Region", "Population", "ExpenditureUsd", "ExpenditurePerCapitaUsd"]].sort_values("ExpenditurePerCapitaUsd", ascending=False))
fb = rm.merge(em, on="Month")
fb["FiscalBalanceUsd"] = (fb.CollectedUsd - fb.ExpenditureUsd).round(2)
add(24, "fiscal_balance_monthly", "Fiscal balance by month", fb[["Month", "CollectedUsd", "ExpenditureUsd", "FiscalBalanceUsd"]])
r2 = rev.groupby("Region").CollectedUsd.sum().rename("RevenueUsd").reset_index()
e2 = exp.groupby("Region").AmountUsd.sum().rename("ExpenditureUsd").reset_index()
br = r2.merge(e2, on="Region")
br["FiscalBalanceUsd"] = (br.RevenueUsd - br.ExpenditureUsd).round(2)
add(25, "fiscal_balance_by_region", "Fiscal balance by region", br.sort_values("FiscalBalanceUsd", ascending=False).round(2))
monthly_budget = bud.OriginalBudgetUsd.sum() / 24
em["ExecutionRatePct"] = (100 * em.ExpenditureUsd / monthly_budget).round(2)
add(26, "budget_execution_rate", "Budget execution rate by month", em)
pr = pop25.rename("Population").reset_index()
pr["Region"] = pr.RegionID.map(rname)
add(27, "population_by_region", "Population by region (2025)", pr[["Region", "Population"]].sort_values("Population", ascending=False))
ab = demo[demo.Year == 2025].groupby("AgeBand").Population.sum().rename("Population").reset_index()
ab["SharePct"] = (100 * ab.Population / ab.Population.sum()).round(2)
add(28, "population_by_age_band", "Population by age band (2025)", ab)
gb = demo[demo.Year == 2025].groupby("Gender").Population.sum().rename("Population").reset_index()
gb["SharePct"] = (100 * gb.Population / gb.Population.sum()).round(2)
add(29, "population_by_gender", "Population by gender (2025)", gb)
dr = demo[demo.Year == 2025].pivot_table(index="RegionID", columns="AgeBand", values="Population", aggfunc="sum")
dr["DependencyRatioPct"] = (100 * (dr["0-14"] + dr["65+"]) / dr["15-64"]).round(2)
dr = dr[["DependencyRatioPct"]].reset_index()
dr["Region"] = dr.RegionID.map(rname)
add(30, "dependency_ratio", "Dependency ratio by region", dr[["Region", "DependencyRatioPct"]].sort_values("DependencyRatioPct", ascending=False))
pg = demo.pivot_table(index="RegionID", columns="Year", values="Population", aggfunc="sum")
pg["GrowthPct"] = (100 * (pg[2025] / pg[2024] - 1)).round(2)
pg = pg[[2024, 2025, "GrowthPct"]].reset_index().rename(columns={2024: "Population2024", 2025: "Population2025"})
pg["Region"] = pg.RegionID.map(rname)
add(31, "population_growth", "Population growth by region", pg[["Region", "Population2024", "Population2025", "GrowthPct"]].round(2))
sv_d = sd.groupby("Service").agg(Requests=("Requests", "sum"), Resolved=("Resolved", "sum"), Backlog=("Backlog", "sum"), AvgWaitDays=("AvgWaitDays", "mean"), SatisfactionScore=("SatisfactionScore", "mean")).reset_index().round(2)
add(32, "service_volume_by_service", "Service volume by service", sv_d.sort_values("Requests", ascending=False))
sv_r = sd.groupby("Region").agg(Requests=("Requests", "sum"), Resolved=("Resolved", "sum"), Backlog=("Backlog", "sum"), SatisfactionScore=("SatisfactionScore", "mean")).reset_index().round(2)
add(33, "service_volume_by_region", "Service volume by region", sv_r.sort_values("Requests", ascending=False))
bl = sd.groupby("Month").Backlog.sum().rename("Backlog").reset_index()
add(34, "backlog_trend", "Service backlog trend", bl)
wt = sd.groupby("Service").AvgWaitDays.mean().round(1).rename("AvgWaitDays").reset_index().sort_values("AvgWaitDays", ascending=False)
add(35, "average_wait_by_service", "Average wait time by service", wt)
sat = sd.groupby("Service").SatisfactionScore.mean().round(1).rename("AvgSatisfaction").reset_index().sort_values("AvgSatisfaction", ascending=False)
add(36, "satisfaction_by_service", "Satisfaction score by service", sat)
rr2 = sv_d.copy()
rr2["ResolutionRatePct"] = (100 * rr2.Resolved / rr2.Requests).round(2)
add(37, "service_resolution_rate", "Service resolution rate by service", rr2[["Service", "Requests", "Resolved", "ResolutionRatePct"]].sort_values("ResolutionRatePct", ascending=False))
cov = sd.groupby("RegionID").Resolved.sum().rename("Resolved").reset_index()
cov["Region"] = cov.RegionID.map(rname)
cov["Population"] = cov.RegionID.map(pop25n)
cov["CoveragePer1000"] = (1000 * cov.Resolved / cov.Population).round(1)
add(38, "service_coverage", "Service coverage per 1,000 residents", cov[["Region", "Resolved", "Population", "CoveragePer1000"]].sort_values("CoveragePer1000", ascending=False))
svd = svc[["ServiceID", "ServiceName", "DepartmentID"]].rename(columns={"ServiceName": "Service"}).copy()
svd = svd.merge(exp.groupby("DepartmentID").AmountUsd.sum().rename("DeptExpenditureUsd").reset_index(), on="DepartmentID")
svd = svd.merge(sd.groupby("ServiceID").Resolved.sum().rename("Resolved").reset_index(), on="ServiceID")
svd["CostPerResolvedUsd"] = (svd.DeptExpenditureUsd / svd.Resolved).round(2)
add(39, "expenditure_per_service_output", "Expenditure per service output", svd[["Service", "DeptExpenditureUsd", "Resolved", "CostPerResolvedUsd"]].sort_values("CostPerResolvedUsd", ascending=False))
fin_exp = exp[exp.DepartmentID == 10].AmountUsd.sum()
coll = rev.CollectedUsd.sum()
cc = pd.DataFrame({"FinanceDepartmentCostUsd": [round(fin_exp, 2)], "RevenueCollectedUsd": [round(coll, 2)], "CollectionCostPct": [round(100 * fin_exp / coll, 3)]})
add(40, "revenue_collection_cost", "Revenue collection cost proxy", cc)
he = exp[exp.DepartmentID.isin([1, 2])].AmountUsd.sum()
add(41, "health_education_spend_per_capita", "Health and education spend per capita", pd.DataFrame({"HealthEducationSpendUsd": [round(he, 2)], "Population": [tot_pop], "SpendPerCapitaUsd": [round(he / tot_pop, 2)]}))
sd_cap = sd.groupby("Service").Requests.sum().reset_index()
sd_cap["RequestsPer1000"] = (1000 * sd_cap.Requests / tot_pop).round(2)
add(42, "service_demand_per_capita", "Service demand per 1,000 residents", sd_cap.sort_values("RequestsPer1000", ascending=False))
bo = svd.copy()
bo["ResolvedPerMillionBudget"] = (bo.Resolved / (bo.DeptExpenditureUsd / 1e6)).round(2)
add(43, "budget_vs_service_output", "Budget versus service output", bo[["Service", "DeptExpenditureUsd", "Resolved", "ResolvedPerMillionBudget"]].sort_values("ResolvedPerMillionBudget", ascending=False))
dq1 = pd.DataFrame({"NegativeRevenue": [int(((rev.AssessedUsd < 0) | (rev.CollectedUsd < 0)).sum())],
                    "CollectedAboveAssessed": [int((rev.CollectedUsd > rev.AssessedUsd).sum())],
                    "NegativeExpenditure": [int((exp.AmountUsd < 0).sum())],
                    "ResolvedAboveRequests": [int((sd.Resolved > sd.Requests).sum())],
                    "BadSatisfaction": [int(((sd.SatisfactionScore < 0) | (sd.SatisfactionScore > 100)).sum())],
                    "NegativeBudget": [int((bud.ReleasedUsd < 0).sum())]})
add(44, "dq_null_invalid", "Data quality: null and invalid records", dq1)
dq2 = pd.DataFrame({"OrphanRevenueRegion": [int((~rev.RegionID.isin(region.RegionID)).sum())],
                    "OrphanRevenueSource": [int((~rev.SourceID.isin(src.SourceID)).sum())],
                    "OrphanExpenditureDept": [int((~exp.DepartmentID.isin(dept.DepartmentID)).sum())],
                    "OrphanExpenditureRegion": [int((~exp.RegionID.isin(region.RegionID)).sum())],
                    "OrphanServiceRegion": [int((~sd.RegionID.isin(region.RegionID)).sum())],
                    "OrphanBudgetDept": [int((~bud.DepartmentID.isin(dept.DepartmentID)).sum())]})
add(45, "dq_orphans", "Data quality: orphan foreign keys", dq2)
rec = pd.DataFrame({"OriginalBudgetUsd": [round(bud.OriginalBudgetUsd.sum(), 2)], "RevisedBudgetUsd": [round(bud.RevisedBudgetUsd.sum(), 2)],
                    "ReleasedUsd": [round(bud.ReleasedUsd.sum(), 2)], "ExpenditureUsd": [round(exp.AmountUsd.sum(), 2)],
                    "RevenueAssessedUsd": [round(rev.AssessedUsd.sum(), 2)], "RevenueCollectedUsd": [round(rev.CollectedUsd.sum(), 2)],
                    "FiscalBalanceUsd": [round(rev.CollectedUsd.sum() - exp.AmountUsd.sum(), 2)]})
add(46, "reconciliation_summary", "Revenue and expenditure reconciliation", rec)
popn = demo[demo.Year == 2025].Population.sum()
ctrl = pd.DataFrame({"Regions": [region.RegionID.nunique()], "Departments": [dept.DepartmentID.nunique()],
                     "RevenueCollectedUsd": [round(rev.CollectedUsd.sum(), 2)], "ExpenditureUsd": [round(exp.AmountUsd.sum(), 2)],
                     "BudgetReleasedUsd": [round(bud.ReleasedUsd.sum(), 2)], "ServicesResolved": [int(sd.Resolved.sum())],
                     "Population": [int(popn)], "AvgSatisfaction": [round(sd.SatisfactionScore.mean(), 1)]})
add(47, "kpi_control_totals", "KPI control totals", ctrl)
fy = bud.groupby("Year").agg(BudgetUsd=("OriginalBudgetUsd", "sum")).reset_index()
fy = fy.merge(exp.assign(Year=exp.Month.str[:4].astype(int)).groupby("Year").AmountUsd.sum().rename("ExpenditureUsd").reset_index(), on="Year")
fy = fy.merge(rev.assign(Year=rev.Month.str[:4].astype(int)).groupby("Year").CollectedUsd.sum().rename("RevenueUsd").reset_index(), on="Year")
fy["FiscalBalanceUsd"] = (fy.RevenueUsd - fy.ExpenditureUsd).round(2)
fy["PerformancePct"] = (100 * fy.RevenueUsd / fy.ExpenditureUsd).round(2)
add(48, "annual_fiscal_summary", "Annual fiscal summary", fy.round(2))

plt.rcParams.update({"figure.dpi": 140, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9})
def save(fig, name):
    fig.tight_layout(); fig.savefig(CH / name); plt.close(fig)
fig, ax = plt.subplots(figsize=(8, 3.6))
x = np.arange(len(fb)); ax.plot(x, fb.CollectedUsd / 1e6, label="Revenue ($m)", color="#0f766e")
ax.plot(x, fb.ExpenditureUsd / 1e6, label="Expenditure ($m)", color="#b45309")
ax.set_xticks(x[::3]); ax.set_xticklabels(fb.Month[::3], rotation=45, ha="right"); ax.legend(frameon=False); ax.set_title("Monthly revenue vs expenditure")
save(fig, "monthly_revenue_expenditure.png")
fig, ax = plt.subplots(figsize=(7, 3.6))
s = util.sort_values("UtilisationPct"); ax.barh(s.Dept, s.UtilisationPct, color="#0f766e"); ax.set_title("Budget utilisation by department (%)")
save(fig, "budget_utilisation_by_dept.png")
fig, ax = plt.subplots(figsize=(7, 3.6))
s = rs.sort_values("CollectedUsd"); ax.barh(s.Source, s.CollectedUsd / 1e9, color="#b45309"); ax.set_title("Revenue collected by source ($bn)")
save(fig, "revenue_by_source.png")
fig, ax = plt.subplots(figsize=(7, 3.6))
s = ec.sort_values("ExpenditureUsd"); ax.barh(s.Category, s.ExpenditureUsd / 1e9, color="#7c3aed"); ax.set_title("Expenditure by category ($bn)")
save(fig, "expenditure_by_category.png")
fig, ax = plt.subplots(figsize=(7, 3.6))
s = pr.sort_values("Population"); ax.barh(s.Region, s.Population / 1e6, color="#0f766e"); ax.set_title("Population by region (millions, 2025)")
save(fig, "population_by_region.png")
fig, ax = plt.subplots(figsize=(7, 3.6))
s = sv_d.sort_values("Requests"); ax.barh(s.Service, s.Requests / 1000, color="#b45309"); ax.set_title("Service requests by service (thousands)")
save(fig, "service_volume.png")

summary = {
    "total_budget_usd": round(float(bud.OriginalBudgetUsd.sum()), 2), "revenue_usd": round(float(rev.CollectedUsd.sum()), 2),
    "expenditure_usd": round(float(exp.AmountUsd.sum()), 2),
    "fiscal_balance_usd": round(float(rev.CollectedUsd.sum() - exp.AmountUsd.sum()), 2),
    "budget_utilisation_pct": round(100 * float(exp.AmountUsd.sum() / bud.ReleasedUsd.sum()), 2),
    "collection_efficiency_pct": round(100 * float(rev.CollectedUsd.sum() / rev.AssessedUsd.sum()), 2),
    "population": int(popn), "revenue_per_capita_usd": round(float(rev.CollectedUsd.sum() / popn), 2),
    "services_resolved": int(sd.Resolved.sum()), "avg_satisfaction": round(float(sd.SatisfactionScore.mean()), 1),
    "departments": int(dept.DepartmentID.nunique()), "regions": int(region.RegionID.nunique()),
    "dq_issues": int(dq1.values.sum() + dq2.values.sum()),
}
meta = {"phase": 16, "title": "Government & Public Sector Analytics", "steps": len(res), "results": res, "summary": summary}
(OUT / "summary.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print("results", len(res))
print(json.dumps(summary, indent=1))
