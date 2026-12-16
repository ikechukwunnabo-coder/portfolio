/* Phase 16 — Government & Public Sector Analytics
   Steps 25-48: regional balance, demography, services, controls */

-- STEP 25 — Fiscal balance by region
WITH rev AS (SELECT RegionID, SUM(CollectedUsd) RevenueUsd FROM FactRevenueCollection GROUP BY RegionID),
exp AS (SELECT RegionID, SUM(AmountUsd) ExpenditureUsd FROM FactExpenditure GROUP BY RegionID)
SELECT r.RegionName, rev.RevenueUsd, exp.ExpenditureUsd, rev.RevenueUsd - exp.ExpenditureUsd FiscalBalanceUsd
FROM rev JOIN exp ON exp.RegionID = rev.RegionID
JOIN DimRegion r ON r.RegionID = rev.RegionID ORDER BY FiscalBalanceUsd DESC;

-- STEP 26 — Budget execution rate by month
SELECT e.MonthStart, SUM(e.AmountUsd) ExpenditureUsd,
       100.0 * SUM(e.AmountUsd) / (SELECT SUM(OriginalBudgetUsd) / 24.0 FROM FactBudget) ExecutionRatePct
FROM FactExpenditure e GROUP BY e.MonthStart ORDER BY e.MonthStart;

-- STEP 27 — Population by region (2025)
SELECT r.RegionName, SUM(d.Population) Population
FROM DimDemographic d JOIN DimRegion r ON r.RegionID = d.RegionID
WHERE d.Year = 2025 GROUP BY r.RegionName ORDER BY Population DESC;

-- STEP 28 — Population by age band (2025)
SELECT AgeBand, SUM(Population) Population, 100.0 * SUM(Population) / (SELECT SUM(Population) FROM DimDemographic WHERE Year = 2025) SharePct
FROM DimDemographic WHERE Year = 2025 GROUP BY AgeBand ORDER BY AgeBand;

-- STEP 29 — Population by gender (2025)
SELECT Gender, SUM(Population) Population, 100.0 * SUM(Population) / (SELECT SUM(Population) FROM DimDemographic WHERE Year = 2025) SharePct
FROM DimDemographic WHERE Year = 2025 GROUP BY Gender;

-- STEP 30 — Dependency ratio by region
SELECT r.RegionName,
       100.0 * (SUM(CASE WHEN AgeBand IN ('0-14','65+') THEN Population ELSE 0 END) /
                NULLIF(SUM(CASE WHEN AgeBand = '15-64' THEN Population ELSE 0 END), 0)) DependencyRatioPct
FROM DimDemographic d JOIN DimRegion r ON r.RegionID = d.RegionID
WHERE d.Year = 2025 GROUP BY r.RegionName ORDER BY DependencyRatioPct DESC;

-- STEP 31 — Population growth by region
WITH p AS (SELECT RegionID, SUM(CASE WHEN Year = 2024 THEN Population END) P2024,
                  SUM(CASE WHEN Year = 2025 THEN Population END) P2025
           FROM DimDemographic GROUP BY RegionID)
SELECT r.RegionName, p.P2024 Population2024, p.P2025 Population2025,
       100.0 * (p.P2025 - p.P2024) / NULLIF(p.P2024,0) GrowthPct
FROM p JOIN DimRegion r ON r.RegionID = p.RegionID ORDER BY GrowthPct DESC;

-- STEP 32 — Service volume by service
SELECT s.ServiceName, SUM(f.Requests) Requests, SUM(f.Resolved) Resolved, SUM(f.Backlog) Backlog,
       AVG(1.0 * f.AvgWaitDays) AvgWaitDays, AVG(f.SatisfactionScore) SatisfactionScore
FROM FactServiceDelivery f JOIN DimService s ON s.ServiceID = f.ServiceID
GROUP BY s.ServiceName ORDER BY Requests DESC;

-- STEP 33 — Service volume by region
SELECT r.RegionName, SUM(f.Requests) Requests, SUM(f.Resolved) Resolved, SUM(f.Backlog) Backlog,
       AVG(f.SatisfactionScore) SatisfactionScore
FROM FactServiceDelivery f JOIN DimRegion r ON r.RegionID = f.RegionID
GROUP BY r.RegionName ORDER BY Requests DESC;

-- STEP 34 — Service backlog trend
SELECT MonthStart, SUM(Backlog) Backlog FROM FactServiceDelivery GROUP BY MonthStart ORDER BY MonthStart;

-- STEP 35 — Average wait time by service
SELECT s.ServiceName, AVG(1.0 * f.AvgWaitDays) AvgWaitDays
FROM FactServiceDelivery f JOIN DimService s ON s.ServiceID = f.ServiceID
GROUP BY s.ServiceName ORDER BY AvgWaitDays DESC;

-- STEP 36 — Satisfaction score by service
SELECT s.ServiceName, AVG(f.SatisfactionScore) AvgSatisfaction
FROM FactServiceDelivery f JOIN DimService s ON s.ServiceID = f.ServiceID
GROUP BY s.ServiceName ORDER BY AvgSatisfaction DESC;

-- STEP 37 — Service resolution rate by service
SELECT s.ServiceName, SUM(f.Requests) Requests, SUM(f.Resolved) Resolved,
       100.0 * SUM(f.Resolved) / NULLIF(SUM(f.Requests),0) ResolutionRatePct
FROM FactServiceDelivery f JOIN DimService s ON s.ServiceID = f.ServiceID
GROUP BY s.ServiceName ORDER BY ResolutionRatePct DESC;

-- STEP 38 — Service coverage per 1,000 residents
WITH pop AS (SELECT RegionID, SUM(Population) Population FROM DimDemographic WHERE Year = 2025 GROUP BY RegionID)
SELECT r.RegionName, SUM(f.Resolved) Resolved, pop.Population,
       1000.0 * SUM(f.Resolved) / NULLIF(pop.Population,0) CoveragePer1000
FROM FactServiceDelivery f JOIN DimRegion r ON r.RegionID = f.RegionID
JOIN pop ON pop.RegionID = f.RegionID
GROUP BY r.RegionName, pop.Population ORDER BY CoveragePer1000 DESC;

-- STEP 39 — Expenditure per service output
WITH ex AS (SELECT DepartmentID, SUM(AmountUsd) DeptExpenditureUsd FROM FactExpenditure GROUP BY DepartmentID),
rs AS (SELECT ServiceID, SUM(Resolved) Resolved FROM FactServiceDelivery GROUP BY ServiceID)
SELECT s.ServiceName, ex.DeptExpenditureUsd, rs.Resolved,
       ex.DeptExpenditureUsd / NULLIF(rs.Resolved,0) CostPerResolvedUsd
FROM DimService s JOIN ex ON ex.DepartmentID = s.DepartmentID
JOIN rs ON rs.ServiceID = s.ServiceID ORDER BY CostPerResolvedUsd DESC;

-- STEP 40 — Revenue collection cost proxy
SELECT (SELECT SUM(AmountUsd) FROM FactExpenditure WHERE DepartmentID = 10) FinanceDepartmentCostUsd,
       (SELECT SUM(CollectedUsd) FROM FactRevenueCollection) RevenueCollectedUsd,
       100.0 * (SELECT SUM(AmountUsd) FROM FactExpenditure WHERE DepartmentID = 10) /
       NULLIF((SELECT SUM(CollectedUsd) FROM FactRevenueCollection),0) CollectionCostPct;

-- STEP 41 — Health and education spend per capita
SELECT SUM(CASE WHEN DepartmentID IN (1,2) THEN AmountUsd ELSE 0 END) HealthEducationSpendUsd,
       (SELECT SUM(Population) FROM DimDemographic WHERE Year = 2025) Population,
       SUM(CASE WHEN DepartmentID IN (1,2) THEN AmountUsd ELSE 0 END) /
       NULLIF((SELECT SUM(Population) FROM DimDemographic WHERE Year = 2025),0) SpendPerCapitaUsd
FROM FactExpenditure;

-- STEP 42 — Service demand per 1,000 residents
SELECT s.ServiceName, SUM(f.Requests) Requests,
       1000.0 * SUM(f.Requests) / (SELECT SUM(Population) FROM DimDemographic WHERE Year = 2025) RequestsPer1000
FROM FactServiceDelivery f JOIN DimService s ON s.ServiceID = f.ServiceID
GROUP BY s.ServiceName ORDER BY RequestsPer1000 DESC;

-- STEP 43 — Budget versus service output
WITH ex AS (SELECT DepartmentID, SUM(AmountUsd) DeptExpenditureUsd FROM FactExpenditure GROUP BY DepartmentID),
rs AS (SELECT ServiceID, SUM(Resolved) Resolved FROM FactServiceDelivery GROUP BY ServiceID)
SELECT s.ServiceName, ex.DeptExpenditureUsd, rs.Resolved,
       rs.Resolved / NULLIF(ex.DeptExpenditureUsd / 1000000.0,0) ResolvedPerMillionBudget
FROM DimService s JOIN ex ON ex.DepartmentID = s.DepartmentID
JOIN rs ON rs.ServiceID = s.ServiceID ORDER BY ResolvedPerMillionBudget DESC;

-- STEP 44 — Data quality: null and invalid records
SELECT
  (SELECT COUNT(*) FROM FactRevenueCollection WHERE AssessedUsd < 0 OR CollectedUsd < 0) NegativeRevenue,
  (SELECT COUNT(*) FROM FactRevenueCollection WHERE CollectedUsd > AssessedUsd) CollectedAboveAssessed,
  (SELECT COUNT(*) FROM FactExpenditure WHERE AmountUsd < 0) NegativeExpenditure,
  (SELECT COUNT(*) FROM FactServiceDelivery WHERE Resolved > Requests) ResolvedAboveRequests,
  (SELECT COUNT(*) FROM FactServiceDelivery WHERE SatisfactionScore < 0 OR SatisfactionScore > 100) BadSatisfaction,
  (SELECT COUNT(*) FROM FactBudget WHERE ReleasedUsd < 0) NegativeBudget;

-- STEP 45 — Data quality: orphan foreign keys
SELECT
  (SELECT COUNT(*) FROM FactRevenueCollection f LEFT JOIN DimRegion r ON r.RegionID = f.RegionID WHERE r.RegionID IS NULL) OrphanRevenueRegion,
  (SELECT COUNT(*) FROM FactRevenueCollection f LEFT JOIN DimRevenueSource s ON s.SourceID = f.SourceID WHERE s.SourceID IS NULL) OrphanRevenueSource,
  (SELECT COUNT(*) FROM FactExpenditure e LEFT JOIN DimDepartment d ON d.DepartmentID = e.DepartmentID WHERE d.DepartmentID IS NULL) OrphanExpenditureDept,
  (SELECT COUNT(*) FROM FactExpenditure e LEFT JOIN DimRegion r ON r.RegionID = e.RegionID WHERE r.RegionID IS NULL) OrphanExpenditureRegion,
  (SELECT COUNT(*) FROM FactServiceDelivery f LEFT JOIN DimRegion r ON r.RegionID = f.RegionID WHERE r.RegionID IS NULL) OrphanServiceRegion,
  (SELECT COUNT(*) FROM FactBudget b LEFT JOIN DimDepartment d ON d.DepartmentID = b.DepartmentID WHERE d.DepartmentID IS NULL) OrphanBudgetDept;

-- STEP 46 — Revenue and expenditure reconciliation
SELECT (SELECT SUM(OriginalBudgetUsd) FROM FactBudget) OriginalBudgetUsd,
       (SELECT SUM(RevisedBudgetUsd) FROM FactBudget) RevisedBudgetUsd,
       (SELECT SUM(ReleasedUsd) FROM FactBudget) ReleasedUsd,
       (SELECT SUM(AmountUsd) FROM FactExpenditure) ExpenditureUsd,
       (SELECT SUM(AssessedUsd) FROM FactRevenueCollection) RevenueAssessedUsd,
       (SELECT SUM(CollectedUsd) FROM FactRevenueCollection) RevenueCollectedUsd,
       (SELECT SUM(CollectedUsd) FROM FactRevenueCollection) -
       (SELECT SUM(AmountUsd) FROM FactExpenditure) FiscalBalanceUsd;

-- STEP 47 — KPI control totals
SELECT (SELECT COUNT(*) FROM DimRegion) Regions, (SELECT COUNT(*) FROM DimDepartment) Departments,
       (SELECT SUM(CollectedUsd) FROM FactRevenueCollection) RevenueCollectedUsd,
       (SELECT SUM(AmountUsd) FROM FactExpenditure) ExpenditureUsd,
       (SELECT SUM(ReleasedUsd) FROM FactBudget) BudgetReleasedUsd,
       (SELECT SUM(Resolved) FROM FactServiceDelivery) ServicesResolved,
       (SELECT SUM(Population) FROM DimDemographic WHERE Year = 2025) Population,
       (SELECT AVG(SatisfactionScore) FROM FactServiceDelivery) AvgSatisfaction;

-- STEP 48 — Annual fiscal summary
WITH b AS (SELECT Year, SUM(OriginalBudgetUsd) BudgetUsd FROM FactBudget GROUP BY Year),
e AS (SELECT YEAR(MonthStart) Year, SUM(AmountUsd) ExpenditureUsd FROM FactExpenditure GROUP BY YEAR(MonthStart)),
r AS (SELECT YEAR(MonthStart) Year, SUM(CollectedUsd) RevenueUsd FROM FactRevenueCollection GROUP BY YEAR(MonthStart))
SELECT b.Year, b.BudgetUsd, e.ExpenditureUsd, r.RevenueUsd,
       r.RevenueUsd - e.ExpenditureUsd FiscalBalanceUsd,
       100.0 * r.RevenueUsd / NULLIF(e.ExpenditureUsd,0) PerformancePct
FROM b JOIN e ON e.Year = b.Year JOIN r ON r.Year = b.Year ORDER BY b.Year;
