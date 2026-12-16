-- Phase 13: Agriculture & Agribusiness
-- Database: AgricultureAnalytics (synthetic/practice model)
-- Script: 01_kpi_and_trends.sql
-- Steps 1-24

/* STEP 1: Annual production volume */
SELECT Year, SUM(YieldTonnes) AS YieldTonnes, SUM(AreaHa) AS AreaHa, SUM(YieldTonnes)/NULLIF(SUM(AreaHa),0) AS YieldPerHa
FROM dbo.FactProduction GROUP BY Year ORDER BY Year;
GO
/* STEP 2: Production by crop */
SELECT c.CropName, SUM(p.YieldTonnes) AS YieldTonnes, SUM(p.AreaHa) AS AreaHa
FROM dbo.FactProduction p JOIN dbo.DimCrop c ON c.CropID=p.CropID
GROUP BY c.CropName ORDER BY YieldTonnes DESC;
GO
/* STEP 3: Production by farm region */
SELECT f.Region, SUM(p.YieldTonnes) AS YieldTonnes
FROM dbo.FactProduction p JOIN dbo.DimFarm f ON f.FarmID=p.FarmID
GROUP BY f.Region ORDER BY YieldTonnes DESC;
GO
/* STEP 4: Yield per hectare by crop */
SELECT c.CropName, SUM(p.YieldTonnes)/NULLIF(SUM(p.AreaHa),0) AS YieldPerHa
FROM dbo.FactProduction p JOIN dbo.DimCrop c ON c.CropID=p.CropID
GROUP BY c.CropName ORDER BY YieldPerHa DESC;
GO
/* STEP 5: Seasonal production (Wet vs Dry) */
SELECT Year, Season, SUM(YieldTonnes) AS YieldTonnes FROM dbo.FactProduction GROUP BY Year, Season ORDER BY Year, Season;
GO
/* STEP 6: Top farms by production */
SELECT TOP 10 f.FarmCode, f.Region, SUM(p.YieldTonnes) AS YieldTonnes FROM dbo.FactProduction p JOIN dbo.DimFarm f ON f.FarmID=p.FarmID
GROUP BY f.FarmCode, f.Region ORDER BY YieldTonnes DESC;
GO
/* STEP 7: Annual revenue */
SELECT Year, SUM(RevenueUsd) AS RevenueUsd, SUM(QuantityTonnes) AS QuantityTonnes FROM dbo.FactSale GROUP BY Year ORDER BY Year;
GO
/* STEP 8: Revenue by crop */
SELECT c.CropName, SUM(s.RevenueUsd) AS RevenueUsd FROM dbo.FactSale s JOIN dbo.DimCrop c ON c.CropID=s.CropID
GROUP BY c.CropName ORDER BY RevenueUsd DESC;
GO
/* STEP 9: Revenue by region */
SELECT f.Region, SUM(s.RevenueUsd) AS RevenueUsd FROM dbo.FactSale s JOIN dbo.DimFarm f ON f.FarmID=s.FarmID
GROUP BY f.Region ORDER BY RevenueUsd DESC;
GO
/* STEP 10: Average selling price by crop */
SELECT c.CropName, AVG(s.UnitPriceUsd) AS AvgUnitPriceUsd FROM dbo.FactSale s JOIN dbo.DimCrop c ON c.CropID=s.CropID
GROUP BY c.CropName ORDER BY AvgUnitPriceUsd DESC;
GO
/* STEP 11: Buyer mix */
SELECT Buyer, SUM(RevenueUsd) AS RevenueUsd, SUM(QuantityTonnes) AS QuantityTonnes FROM dbo.FactSale GROUP BY Buyer ORDER BY RevenueUsd DESC;
GO
/* STEP 12: Monthly revenue trend */
SELECT d.Year, d.Month, d.MonthName, SUM(s.RevenueUsd) AS RevenueUsd
FROM dbo.FactSale s JOIN dbo.DimDate d ON d.DateKey=s.DateKey
GROUP BY d.Year, d.Month, d.MonthName ORDER BY d.Year, d.Month;
GO
/* STEP 13: Total farm expenditure by year */
SELECT Year, SUM(AmountUsd) AS ExpenseUsd FROM dbo.FactExpense GROUP BY Year ORDER BY Year;
GO
/* STEP 14: Expenditure by cost category */
SELECT CostCategory, SUM(AmountUsd) AS ExpenseUsd FROM dbo.FactExpense GROUP BY CostCategory ORDER BY ExpenseUsd DESC;
GO
/* STEP 15: Expenditure by crop */
SELECT c.CropName, SUM(e.AmountUsd) AS ExpenseUsd FROM dbo.FactExpense e JOIN dbo.DimCrop c ON c.CropID=e.CropID
GROUP BY c.CropName ORDER BY ExpenseUsd DESC;
GO
/* STEP 16: Expenditure by region */
SELECT f.Region, SUM(e.AmountUsd) AS ExpenseUsd FROM dbo.FactExpense e JOIN dbo.DimFarm f ON f.FarmID=e.FarmID
GROUP BY f.Region ORDER BY ExpenseUsd DESC;
GO
/* STEP 17: Gross profit by year (Revenue - Expense) */
WITH rev AS (SELECT Year, SUM(RevenueUsd) RevenueUsd FROM dbo.FactSale GROUP BY Year),
exp AS (SELECT Year, SUM(AmountUsd) ExpenseUsd FROM dbo.FactExpense GROUP BY Year)
SELECT COALESCE(r.Year,e.Year) Year, r.RevenueUsd, e.ExpenseUsd, r.RevenueUsd-e.ExpenseUsd AS GrossProfitUsd
FROM rev r FULL OUTER JOIN exp e ON e.Year=r.Year ORDER BY Year;
GO
/* STEP 18: Gross profit by crop */
WITH rev AS (SELECT CropID, SUM(RevenueUsd) RevenueUsd FROM dbo.FactSale GROUP BY CropID),
exp AS (SELECT CropID, SUM(AmountUsd) ExpenseUsd FROM dbo.FactExpense GROUP BY CropID)
SELECT c.CropName, r.RevenueUsd, e.ExpenseUsd, r.RevenueUsd-e.ExpenseUsd AS GrossProfitUsd
FROM rev r JOIN exp e ON e.CropID=r.CropID JOIN dbo.DimCrop c ON c.CropID=r.CropID ORDER BY GrossProfitUsd DESC;
GO
/* STEP 19: Gross margin % by crop */
WITH rev AS (SELECT CropID, SUM(RevenueUsd) RevenueUsd FROM dbo.FactSale GROUP BY CropID),
exp AS (SELECT CropID, SUM(AmountUsd) ExpenseUsd FROM dbo.FactExpense GROUP BY CropID)
SELECT c.CropName, (r.RevenueUsd-e.ExpenseUsd)/NULLIF(r.RevenueUsd,0)*100 AS GrossMarginPct
FROM rev r JOIN exp e ON e.CropID=r.CropID JOIN dbo.DimCrop c ON c.CropID=r.CropID ORDER BY GrossMarginPct DESC;
GO
/* STEP 20: Profit by farm */
WITH rev AS (SELECT FarmID, SUM(RevenueUsd) RevenueUsd FROM dbo.FactSale GROUP BY FarmID),
exp AS (SELECT FarmID, SUM(AmountUsd) ExpenseUsd FROM dbo.FactExpense GROUP BY FarmID)
SELECT f.FarmCode, f.Region, r.RevenueUsd-e.ExpenseUsd AS GrossProfitUsd
FROM rev r JOIN exp e ON e.FarmID=r.FarmID JOIN dbo.DimFarm f ON f.FarmID=r.FarmID ORDER BY GrossProfitUsd DESC;
GO
/* STEP 21: Cost per hectare by crop */
SELECT c.CropName, SUM(e.AmountUsd)/NULLIF(SUM(p.AreaHa),0) AS CostPerHa
FROM dbo.FactExpense e JOIN dbo.FactProduction p ON p.ProductionID=e.ProductionID JOIN dbo.DimCrop c ON c.CropID=e.CropID
GROUP BY c.CropName ORDER BY CostPerHa DESC;
GO
/* STEP 22: Revenue per hectare by crop */
SELECT c.CropName, SUM(s.RevenueUsd)/NULLIF(SUM(p.AreaHa),0) AS RevenuePerHa
FROM dbo.FactSale s JOIN dbo.FactProduction p ON p.ProductionID=s.ProductionID JOIN dbo.DimCrop c ON c.CropID=s.CropID
GROUP BY c.CropName ORDER BY RevenuePerHa DESC;
GO
/* STEP 23: Monthly commodity price trend (avg across crops) */
SELECT Year, Month, AVG(PricePerTonneUsd) AS AvgPricePerTonneUsd FROM dbo.DimCommodityPrice GROUP BY Year, Month ORDER BY Year, Month;
GO
/* STEP 24: Price trend by crop */
SELECT c.CropName, p.Year, p.Month, p.PricePerTonneUsd
FROM dbo.DimCommodityPrice p JOIN dbo.DimCrop c ON c.CropID=p.CropID ORDER BY c.CropName, p.Year, p.Month;
GO
