-- Phase 13: Agriculture & Agribusiness
-- Database: AgricultureAnalytics (synthetic/practice model)
-- Script: 02_advanced_analytics.sql
-- Steps 25-48

/* STEP 25: Highest/lowest crop price months */
SELECT TOP 10 c.CropName, p.Year, p.Month, p.PricePerTonneUsd
FROM dbo.DimCommodityPrice p JOIN dbo.DimCrop c ON c.CropID=p.CropID
ORDER BY p.PricePerTonneUsd DESC;
GO
/* STEP 26: Price volatility proxy by crop */
SELECT c.CropName, STDEV(p.PricePerTonneUsd) AS PriceStdDev, AVG(p.PricePerTonneUsd) AS AvgPrice
FROM dbo.DimCommodityPrice p JOIN dbo.DimCrop c ON c.CropID=p.CropID
GROUP BY c.CropName ORDER BY PriceStdDev DESC;
GO
/* STEP 27: Weather rainfall by region-year */
SELECT Region, YEAR(CAST(MonthStart AS date)) AS Year, SUM(RainfallMm) AS RainfallMm, AVG(AvgTempC) AS AvgTempC
FROM dbo.DimWeatherMonthly GROUP BY Region, YEAR(CAST(MonthStart AS date)) ORDER BY Region, Year;
GO
/* STEP 28: Drought flags by region-year */
SELECT Region, YEAR(CAST(MonthStart AS date)) AS Year, SUM(DroughtFlag) AS DroughtMonths
FROM dbo.DimWeatherMonthly GROUP BY Region, YEAR(CAST(MonthStart AS date)) ORDER BY DroughtMonths DESC;
GO
/* STEP 29: Yield vs rainfall proxy (region-year) */
WITH y AS (
  SELECT f.Region, p.Year, SUM(p.YieldTonnes)/NULLIF(SUM(p.AreaHa),0) AS YieldPerHa
  FROM dbo.FactProduction p JOIN dbo.DimFarm f ON f.FarmID=p.FarmID GROUP BY f.Region, p.Year
), w AS (
  SELECT Region, YEAR(CAST(MonthStart AS date)) AS Year, SUM(RainfallMm) AS RainfallMm FROM dbo.DimWeatherMonthly GROUP BY Region, YEAR(CAST(MonthStart AS date))
)
SELECT y.Region, y.Year, y.YieldPerHa, w.RainfallMm FROM y JOIN w ON w.Region=y.Region AND w.Year=y.Year ORDER BY y.Region, y.Year;
GO
/* STEP 30: Input cost share */
SELECT CostCategory, SUM(AmountUsd) AS ExpenseUsd, 100.0*SUM(AmountUsd)/SUM(SUM(AmountUsd)) OVER() AS SharePct
FROM dbo.FactExpense GROUP BY CostCategory ORDER BY SharePct DESC;
GO
/* STEP 31: Fertilizer cost trend */
SELECT Year, SUM(AmountUsd) AS FertilizerUsd FROM dbo.FactExpense WHERE CostCategory='Fertilizer' GROUP BY Year ORDER BY Year;
GO
/* STEP 32: Labor cost by region */
SELECT f.Region, SUM(e.AmountUsd) AS LaborUsd FROM dbo.FactExpense e JOIN dbo.DimFarm f ON f.FarmID=e.FarmID
WHERE e.CostCategory='Labor' GROUP BY f.Region ORDER BY LaborUsd DESC;
GO
/* STEP 33: Production efficiency (yield per expense $) */
WITH exp AS (SELECT ProductionID, SUM(AmountUsd) ExpenseUsd FROM dbo.FactExpense GROUP BY ProductionID)
SELECT c.CropName, SUM(p.YieldTonnes)/NULLIF(SUM(e.ExpenseUsd),0) AS TonnesPerUsd
FROM dbo.FactProduction p JOIN exp e ON e.ProductionID=p.ProductionID JOIN dbo.DimCrop c ON c.CropID=p.CropID
GROUP BY c.CropName ORDER BY TonnesPerUsd DESC;
GO
/* STEP 34: Loss proxy (unsold share) */
SELECT c.CropName, SUM(p.YieldTonnes)-SUM(s.QuantityTonnes) AS UnsoldTonnes,
       (SUM(p.YieldTonnes)-SUM(s.QuantityTonnes))/NULLIF(SUM(p.YieldTonnes),0)*100 AS UnsoldPct
FROM dbo.FactProduction p JOIN dbo.FactSale s ON s.ProductionID=p.ProductionID JOIN dbo.DimCrop c ON c.CropID=p.CropID
GROUP BY c.CropName ORDER BY UnsoldPct DESC;
GO
/* STEP 35: Distribution/buyer concentration */
SELECT Buyer, SUM(RevenueUsd) AS RevenueUsd, 100.0*SUM(RevenueUsd)/SUM(SUM(RevenueUsd)) OVER() AS SharePct
FROM dbo.FactSale GROUP BY Buyer ORDER BY SharePct DESC;
GO
/* STEP 36: Farm type profitability */
WITH rev AS (SELECT FarmID, SUM(RevenueUsd) RevenueUsd FROM dbo.FactSale GROUP BY FarmID),
exp AS (SELECT FarmID, SUM(AmountUsd) ExpenseUsd FROM dbo.FactExpense GROUP BY FarmID)
SELECT f.FarmType, AVG(r.RevenueUsd-e.ExpenseUsd) AS AvgGrossProfitUsd
FROM rev r JOIN exp e ON e.FarmID=r.FarmID JOIN dbo.DimFarm f ON f.FarmID=r.FarmID
GROUP BY f.FarmType ORDER BY AvgGrossProfitUsd DESC;
GO
/* STEP 37: Best crop by region (revenue) */
WITH x AS (
  SELECT f.Region, c.CropName, SUM(s.RevenueUsd) RevenueUsd,
         ROW_NUMBER() OVER(PARTITION BY f.Region ORDER BY SUM(s.RevenueUsd) DESC) rn
  FROM dbo.FactSale s JOIN dbo.DimFarm f ON f.FarmID=s.FarmID JOIN dbo.DimCrop c ON c.CropID=s.CropID
  GROUP BY f.Region, c.CropName
)
SELECT Region, CropName, RevenueUsd FROM x WHERE rn=1 ORDER BY RevenueUsd DESC;
GO
/* STEP 38: Year-over-year yield change */
WITH y AS (SELECT Year, SUM(YieldTonnes) YieldTonnes FROM dbo.FactProduction GROUP BY Year)
SELECT Year, YieldTonnes, LAG(YieldTonnes) OVER(ORDER BY Year) AS PrevYear, (YieldTonnes-LAG(YieldTonnes) OVER(ORDER BY Year))/NULLIF(LAG(YieldTonnes) OVER(ORDER BY Year),0)*100 AS YoYPct
FROM y ORDER BY Year;
GO
/* STEP 39: Year-over-year revenue change */
WITH y AS (SELECT Year, SUM(RevenueUsd) RevenueUsd FROM dbo.FactSale GROUP BY Year)
SELECT Year, RevenueUsd, LAG(RevenueUsd) OVER(ORDER BY Year) AS PrevYear, (RevenueUsd-LAG(RevenueUsd) OVER(ORDER BY Year))/NULLIF(LAG(RevenueUsd) OVER(ORDER BY Year),0)*100 AS YoYPct
FROM y ORDER BY Year;
GO
/* STEP 40: Crop price vs sold unit price (same month) */
SELECT c.CropName, AVG(s.UnitPriceUsd) AS AvgSoldPrice, AVG(p.PricePerTonneUsd) AS AvgMarketPrice
FROM dbo.FactSale s
JOIN dbo.DimCrop c ON c.CropID=s.CropID
JOIN dbo.DimCommodityPrice p ON p.CropID=s.CropID AND p.Year=s.Year AND p.Month=MONTH(CAST(s.SaleDate AS date))
GROUP BY c.CropName;
GO
/* STEP 41: Top 10 profitable production lots */
WITH exp AS (SELECT ProductionID, SUM(AmountUsd) ExpenseUsd FROM dbo.FactExpense GROUP BY ProductionID)
SELECT TOP 10 p.ProductionID, f.FarmCode, c.CropName, p.YieldTonnes, s.RevenueUsd-e.ExpenseUsd AS GrossProfitUsd
FROM dbo.FactProduction p
JOIN dbo.FactSale s ON s.ProductionID=p.ProductionID
JOIN exp e ON e.ProductionID=p.ProductionID
JOIN dbo.DimFarm f ON f.FarmID=p.FarmID JOIN dbo.DimCrop c ON c.CropID=p.CropID
ORDER BY GrossProfitUsd DESC;
GO
/* STEP 42: Worst 10 production lots */
WITH exp AS (SELECT ProductionID, SUM(AmountUsd) ExpenseUsd FROM dbo.FactExpense GROUP BY ProductionID)
SELECT TOP 10 p.ProductionID, f.FarmCode, c.CropName, p.YieldTonnes, s.RevenueUsd-e.ExpenseUsd AS GrossProfitUsd
FROM dbo.FactProduction p
JOIN dbo.FactSale s ON s.ProductionID=p.ProductionID
JOIN exp e ON e.ProductionID=p.ProductionID
JOIN dbo.DimFarm f ON f.FarmID=p.FarmID JOIN dbo.DimCrop c ON c.CropID=p.CropID
ORDER BY GrossProfitUsd ASC;
GO
/* STEP 43: Rainfall seasonality by month */
SELECT MONTH(CAST(MonthStart AS date)) AS Month, AVG(RainfallMm) AS AvgRainfallMm, AVG(AvgTempC) AS AvgTempC
FROM dbo.DimWeatherMonthly GROUP BY MONTH(CAST(MonthStart AS date)) ORDER BY Month;
GO
/* STEP 44: Expense-to-revenue ratio by year */
WITH rev AS (SELECT Year, SUM(RevenueUsd) RevenueUsd FROM dbo.FactSale GROUP BY Year),
exp AS (SELECT Year, SUM(AmountUsd) ExpenseUsd FROM dbo.FactExpense GROUP BY Year)
SELECT r.Year, e.ExpenseUsd/NULLIF(r.RevenueUsd,0)*100 AS ExpenseToRevenuePct FROM rev r JOIN exp e ON e.Year=r.Year ORDER BY r.Year;
GO
/* STEP 45: Farm size vs profit */
WITH rev AS (SELECT FarmID, SUM(RevenueUsd) RevenueUsd FROM dbo.FactSale GROUP BY FarmID),
exp AS (SELECT FarmID, SUM(AmountUsd) ExpenseUsd FROM dbo.FactExpense GROUP BY FarmID)
SELECT f.FarmCode, f.Hectares, r.RevenueUsd-e.ExpenseUsd AS GrossProfitUsd
FROM rev r JOIN exp e ON e.FarmID=r.FarmID JOIN dbo.DimFarm f ON f.FarmID=r.FarmID ORDER BY f.Hectares DESC;
GO
/* STEP 46: Data quality - null/invalid checks */
SELECT
  SUM(CASE WHEN ProductionID IS NULL THEN 1 ELSE 0 END) AS NullProductionID,
  SUM(CASE WHEN YieldTonnes < 0 OR AreaHa <= 0 THEN 1 ELSE 0 END) AS InvalidProductionValues
FROM dbo.FactProduction;
GO
/* STEP 47: Data quality - orphan keys */
SELECT
  SUM(CASE WHEN f.FarmID IS NULL THEN 1 ELSE 0 END) AS OrphanFarms,
  SUM(CASE WHEN c.CropID IS NULL THEN 1 ELSE 0 END) AS OrphanCrops
FROM dbo.FactProduction p
LEFT JOIN dbo.DimFarm f ON f.FarmID=p.FarmID
LEFT JOIN dbo.DimCrop c ON c.CropID=p.CropID;
GO
/* STEP 48: KPI control totals */
SELECT
  (SELECT SUM(YieldTonnes) FROM dbo.FactProduction) AS YieldTonnes,
  (SELECT SUM(RevenueUsd) FROM dbo.FactSale) AS RevenueUsd,
  (SELECT SUM(AmountUsd) FROM dbo.FactExpense) AS ExpenseUsd,
  (SELECT SUM(RevenueUsd) FROM dbo.FactSale) - (SELECT SUM(AmountUsd) FROM dbo.FactExpense) AS GrossProfitUsd;
GO
