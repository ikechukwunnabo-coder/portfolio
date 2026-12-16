/* Phase 16 — Government & Public Sector Analytics
   Steps 01-24: budgets, revenue, expenditure, fiscal balance */

-- STEP 01 — Budget allocation by department
SELECT d.DepartmentName, SUM(b.OriginalBudgetUsd) OriginalBudgetUsd, SUM(b.RevisedBudgetUsd) RevisedBudgetUsd, SUM(b.ReleasedUsd) ReleasedUsd
FROM FactBudget b JOIN DimDepartment d ON d.DepartmentID = b.DepartmentID
GROUP BY d.DepartmentName ORDER BY ReleasedUsd DESC;

-- STEP 02 — Total budget by year
SELECT Year, SUM(OriginalBudgetUsd) OriginalBudgetUsd, SUM(RevisedBudgetUsd) RevisedBudgetUsd, SUM(ReleasedUsd) ReleasedUsd
FROM FactBudget GROUP BY Year ORDER BY Year;

-- STEP 03 — Revised versus original budget
SELECT d.DepartmentName, SUM(b.OriginalBudgetUsd) OriginalBudgetUsd, SUM(b.RevisedBudgetUsd) RevisedBudgetUsd,
       SUM(b.RevisedBudgetUsd - b.OriginalBudgetUsd) VarianceUsd,
       100.0 * SUM(b.RevisedBudgetUsd - b.OriginalBudgetUsd) / NULLIF(SUM(b.OriginalBudgetUsd),0) VariancePct
FROM FactBudget b JOIN DimDepartment d ON d.DepartmentID = b.DepartmentID
GROUP BY d.DepartmentName ORDER BY VariancePct DESC;

-- STEP 04 — Budget release rate by department
SELECT d.DepartmentName, SUM(b.RevisedBudgetUsd) RevisedBudgetUsd, SUM(b.ReleasedUsd) ReleasedUsd,
       100.0 * SUM(b.ReleasedUsd) / NULLIF(SUM(b.RevisedBudgetUsd),0) ReleaseRatePct
FROM FactBudget b JOIN DimDepartment d ON d.DepartmentID = b.DepartmentID
GROUP BY d.DepartmentName ORDER BY ReleaseRatePct DESC;

-- STEP 05 — Budget utilisation by department
WITH rel AS (
  SELECT DepartmentID, SUM(ReleasedUsd) ReleasedUsd FROM FactBudget GROUP BY DepartmentID
), ex AS (
  SELECT DepartmentID, SUM(AmountUsd) ExpenditureUsd FROM FactExpenditure GROUP BY DepartmentID
)
SELECT d.DepartmentName, rel.ReleasedUsd, ex.ExpenditureUsd,
       100.0 * ex.ExpenditureUsd / NULLIF(rel.ReleasedUsd,0) UtilisationPct
FROM rel JOIN ex ON ex.DepartmentID = rel.DepartmentID
JOIN DimDepartment d ON d.DepartmentID = rel.DepartmentID ORDER BY UtilisationPct DESC;

-- STEP 06 — Underspend versus budget release by department
WITH rel AS (SELECT DepartmentID, SUM(ReleasedUsd) ReleasedUsd FROM FactBudget GROUP BY DepartmentID),
ex AS (SELECT DepartmentID, SUM(AmountUsd) ExpenditureUsd FROM FactExpenditure GROUP BY DepartmentID)
SELECT d.DepartmentName, rel.ReleasedUsd, ex.ExpenditureUsd, rel.ReleasedUsd - ex.ExpenditureUsd UnderspendUsd
FROM rel JOIN ex ON ex.DepartmentID = rel.DepartmentID
JOIN DimDepartment d ON d.DepartmentID = rel.DepartmentID ORDER BY UnderspendUsd DESC;

-- STEP 07 — Quarterly budget release trend
SELECT Year, Quarter, SUM(ReleasedUsd) ReleasedUsd FROM FactBudget GROUP BY Year, Quarter ORDER BY Year, Quarter;

-- STEP 08 — Revenue collected by source
SELECT s.SourceName, SUM(f.AssessedUsd) AssessedUsd, SUM(f.CollectedUsd) CollectedUsd,
       100.0 * SUM(f.CollectedUsd) / (SELECT SUM(CollectedUsd) FROM FactRevenueCollection) SharePct
FROM FactRevenueCollection f JOIN DimRevenueSource s ON s.SourceID = f.SourceID
GROUP BY s.SourceName ORDER BY CollectedUsd DESC;

-- STEP 09 — Revenue collected by region
SELECT r.RegionName, SUM(f.AssessedUsd) AssessedUsd, SUM(f.CollectedUsd) CollectedUsd
FROM FactRevenueCollection f JOIN DimRegion r ON r.RegionID = f.RegionID
GROUP BY r.RegionName ORDER BY CollectedUsd DESC;

-- STEP 10 — Monthly revenue trend
SELECT MonthStart, SUM(AssessedUsd) AssessedUsd, SUM(CollectedUsd) CollectedUsd
FROM FactRevenueCollection GROUP BY MonthStart ORDER BY MonthStart;

-- STEP 11 — Collection efficiency by source
SELECT s.SourceName, SUM(f.AssessedUsd) AssessedUsd, SUM(f.CollectedUsd) CollectedUsd,
       100.0 * SUM(f.CollectedUsd) / NULLIF(SUM(f.AssessedUsd),0) CollectionEfficiencyPct
FROM FactRevenueCollection f JOIN DimRevenueSource s ON s.SourceID = f.SourceID
GROUP BY s.SourceName ORDER BY CollectionEfficiencyPct DESC;

-- STEP 12 — Revenue by source and region (top 12)
SELECT TOP 12 s.SourceName, r.RegionName, SUM(f.CollectedUsd) CollectedUsd
FROM FactRevenueCollection f JOIN DimRevenueSource s ON s.SourceID = f.SourceID
JOIN DimRegion r ON r.RegionID = f.RegionID
GROUP BY s.SourceName, r.RegionName ORDER BY CollectedUsd DESC;

-- STEP 13 — Revenue growth year over year
SELECT Year, SUM(CollectedUsd) CollectedUsd FROM (
  SELECT YEAR(MonthStart) Year, CollectedUsd FROM FactRevenueCollection
) x GROUP BY Year ORDER BY Year;

-- STEP 14 — Tax versus non-tax revenue share
SELECT s.RevenueType, SUM(f.CollectedUsd) CollectedUsd,
       100.0 * SUM(f.CollectedUsd) / (SELECT SUM(CollectedUsd) FROM FactRevenueCollection) SharePct
FROM FactRevenueCollection f JOIN DimRevenueSource s ON s.SourceID = f.SourceID
GROUP BY s.RevenueType;

-- STEP 15 — Revenue per capita by region
WITH pop AS (SELECT RegionID, SUM(Population) Population FROM DimDemographic WHERE Year = 2025 GROUP BY RegionID)
SELECT r.RegionName, pop.Population, SUM(f.CollectedUsd) CollectedUsd,
       SUM(f.CollectedUsd) / NULLIF(pop.Population,0) RevenuePerCapitaUsd
FROM FactRevenueCollection f JOIN DimRegion r ON r.RegionID = f.RegionID
JOIN pop ON pop.RegionID = f.RegionID
GROUP BY r.RegionName, pop.Population ORDER BY RevenuePerCapitaUsd DESC;

-- STEP 16 — Top revenue regions
SELECT TOP 5 r.RegionName, SUM(f.CollectedUsd) CollectedUsd
FROM FactRevenueCollection f JOIN DimRegion r ON r.RegionID = f.RegionID
GROUP BY r.RegionName ORDER BY CollectedUsd DESC;

-- STEP 17 — Public expenditure by department
SELECT d.DepartmentName, SUM(e.AmountUsd) ExpenditureUsd
FROM FactExpenditure e JOIN DimDepartment d ON d.DepartmentID = e.DepartmentID
GROUP BY d.DepartmentName ORDER BY ExpenditureUsd DESC;

-- STEP 18 — Expenditure by category
SELECT Category, SUM(AmountUsd) ExpenditureUsd,
       100.0 * SUM(AmountUsd) / (SELECT SUM(AmountUsd) FROM FactExpenditure) SharePct
FROM FactExpenditure GROUP BY Category ORDER BY ExpenditureUsd DESC;

-- STEP 19 — Expenditure by region
SELECT r.RegionName, SUM(e.AmountUsd) ExpenditureUsd
FROM FactExpenditure e JOIN DimRegion r ON r.RegionID = e.RegionID
GROUP BY r.RegionName ORDER BY ExpenditureUsd DESC;

-- STEP 20 — Monthly expenditure trend
SELECT MonthStart, SUM(AmountUsd) ExpenditureUsd FROM FactExpenditure GROUP BY MonthStart ORDER BY MonthStart;

-- STEP 21 — Expenditure versus budget variance by department
WITH rel AS (SELECT DepartmentID, SUM(ReleasedUsd) ReleasedUsd FROM FactBudget GROUP BY DepartmentID),
ex AS (SELECT DepartmentID, SUM(AmountUsd) ExpenditureUsd FROM FactExpenditure GROUP BY DepartmentID)
SELECT d.DepartmentName, rel.ReleasedUsd, ex.ExpenditureUsd, rel.ReleasedUsd - ex.ExpenditureUsd VarianceUsd,
       100.0 * ex.ExpenditureUsd / NULLIF(rel.ReleasedUsd,0) ExecutionPct
FROM rel JOIN ex ON ex.DepartmentID = rel.DepartmentID
JOIN DimDepartment d ON d.DepartmentID = rel.DepartmentID ORDER BY VarianceUsd DESC;

-- STEP 22 — Capital versus recurrent expenditure
SELECT CASE WHEN Category = 'Capital Projects' THEN 'Capital' ELSE 'Recurrent' END ExpenditureType,
       SUM(AmountUsd) ExpenditureUsd,
       100.0 * SUM(AmountUsd) / (SELECT SUM(AmountUsd) FROM FactExpenditure) SharePct
FROM FactExpenditure GROUP BY CASE WHEN Category = 'Capital Projects' THEN 'Capital' ELSE 'Recurrent' END;

-- STEP 23 — Expenditure per capita by region
WITH pop AS (SELECT RegionID, SUM(Population) Population FROM DimDemographic WHERE Year = 2025 GROUP BY RegionID)
SELECT r.RegionName, pop.Population, SUM(e.AmountUsd) ExpenditureUsd,
       SUM(e.AmountUsd) / NULLIF(pop.Population,0) ExpenditurePerCapitaUsd
FROM FactExpenditure e JOIN DimRegion r ON r.RegionID = e.RegionID
JOIN pop ON pop.RegionID = e.RegionID
GROUP BY r.RegionName, pop.Population ORDER BY ExpenditurePerCapitaUsd DESC;

-- STEP 24 — Fiscal balance by month
WITH rev AS (SELECT MonthStart, SUM(CollectedUsd) RevenueUsd FROM FactRevenueCollection GROUP BY MonthStart),
exp AS (SELECT MonthStart, SUM(AmountUsd) ExpenditureUsd FROM FactExpenditure GROUP BY MonthStart)
SELECT rev.MonthStart, rev.RevenueUsd, exp.ExpenditureUsd, rev.RevenueUsd - exp.ExpenditureUsd FiscalBalanceUsd
FROM rev JOIN exp ON exp.MonthStart = rev.MonthStart ORDER BY rev.MonthStart;
