/* 
=============================================================================
 RealEstateAnalytics — Phase 6
 02_advanced_analytics.sql  (Analysis Steps 25-48)
-----------------------------------------------------------------------------
 Revenue/profit basis: closed sales unless a step states otherwise. Currency USD.
 Profit = SalePrice - TransactionCosts - AllocatedPropertyExpense.
=============================================================================
*/
USE RealEstateAnalytics;
GO

/* ======================= STEPS 25-29 : TIME / SOURCE ===================== */

/* STEP 25 — Monthly average sale price and DOM trend. */
SELECT DATEFROMPARTS(YEAR(s.CloseDate),MONTH(s.CloseDate),1) AS MonthStart,
       CONCAT(LEFT(DATENAME(MONTH,s.CloseDate),3),' ',YEAR(s.CloseDate)) AS MonthLabel,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(AVG(CAST(l.DaysOnMarket AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgDaysOnMarket,
       COUNT(*) AS Sales
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
GROUP BY DATEFROMPARTS(YEAR(s.CloseDate),MONTH(s.CloseDate),1), DATENAME(MONTH,s.CloseDate), YEAR(s.CloseDate), MONTH(s.CloseDate)
ORDER BY MonthStart;
GO

/* STEP 26 — Quarterly performance. */
SELECT CONCAT('Q',DATEPART(QUARTER,s.CloseDate),' ',YEAR(s.CloseDate)) AS QuarterLabel,
       YEAR(s.CloseDate) AS SalesYear,
       DATEPART(QUARTER,s.CloseDate) AS SalesQuarter,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
GROUP BY YEAR(s.CloseDate), DATEPART(QUARTER,s.CloseDate), CONCAT('Q',DATEPART(QUARTER,s.CloseDate),' ',YEAR(s.CloseDate))
ORDER BY SalesYear, SalesQuarter;
GO

/* STEP 27 — Weekday close pattern. */
SELECT DATENAME(WEEKDAY,s.CloseDate) AS WeekdayName,
       DATEPART(WEEKDAY,s.CloseDate) AS WeekdayNum,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice
FROM dbo.FactSale s
GROUP BY DATENAME(WEEKDAY,s.CloseDate), DATEPART(WEEKDAY,s.CloseDate)
ORDER BY WeekdayNum;
GO

/* STEP 28 — Season performance. */
SELECT d.Season,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(AVG(CAST(l.DaysOnMarket AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgDaysOnMarket
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimDate d ON d.FullDate = CAST(s.CloseDate AS date)
GROUP BY d.Season
ORDER BY Revenue DESC;
GO

/* STEP 29 — Listing source performance. */
SELECT l.ListSource,
       COUNT(*) AS Listings,
       SUM(CASE WHEN l.Status='Sold' THEN 1 ELSE 0 END) AS SoldListings,
       CAST(100.0 * SUM(CASE WHEN l.Status='Sold' THEN 1 ELSE 0 END) / NULLIF(COUNT(*),0) AS DECIMAL(10,2)) AS SoldRatePct
FROM dbo.FactListing l
GROUP BY l.ListSource
ORDER BY SoldListings DESC;
GO

/* ======================= STEPS 30-35 : PROPERTY FEATURES ================= */

/* STEP 30 — Property age band performance. */
WITH s AS (
    SELECT CASE WHEN (YEAR(s.CloseDate)-p.YearBuilt) < 10 THEN '< 10 yrs'
                WHEN (YEAR(s.CloseDate)-p.YearBuilt) < 30 THEN '10-29 yrs'
                WHEN (YEAR(s.CloseDate)-p.YearBuilt) < 50 THEN '30-49 yrs'
                ELSE '50+ yrs' END AS AgeBand,
           (YEAR(s.CloseDate)-p.YearBuilt) AS PropertyAge,
           s.SalePrice
    FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
    JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
)
SELECT AgeBand, COUNT(*) AS Sales,
       CAST(AVG(SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(SUM(SalePrice) AS DECIMAL(18,2)) AS Revenue
FROM s GROUP BY AgeBand ORDER BY MIN(PropertyAge);
GO

/* STEP 31 — Bedroom-count performance. */
SELECT p.Bedrooms, COUNT(*) AS Sales,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet,0)) AS DECIMAL(18,2)) AS AvgPricePerSqFt,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
GROUP BY p.Bedrooms ORDER BY p.Bedrooms;
GO

/* STEP 32 — Bathroom-count performance. */
SELECT CAST(p.Bathrooms AS DECIMAL(4,1)) AS Bathrooms,
       COUNT(*) AS Sales,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet,0)) AS DECIMAL(18,2)) AS AvgPricePerSqFt
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
GROUP BY p.Bathrooms ORDER BY p.Bathrooms;
GO

/* STEP 33 — Pool impact. */
SELECT CASE WHEN p.HasPool = 1 THEN 'Has pool' ELSE 'No pool' END AS PoolStatus,
       COUNT(*) AS Sales,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
GROUP BY p.HasPool ORDER BY AvgSalePrice DESC;
GO

/* STEP 34 — Garage spaces performance. */
SELECT p.GarageSpaces, COUNT(*) AS Sales,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
GROUP BY p.GarageSpaces ORDER BY p.GarageSpaces;
GO

/* STEP 35 — Property size band performance. */
WITH s AS (
    SELECT CASE WHEN p.SquareFeet < 1500 THEN '< 1,500 sqft'
                WHEN p.SquareFeet < 2500 THEN '1,500-2,499 sqft'
                WHEN p.SquareFeet < 3500 THEN '2,500-3,499 sqft'
                ELSE '3,500+ sqft' END AS SizeBand,
           p.SquareFeet, s.SalePrice
    FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
    JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
)
SELECT SizeBand, COUNT(*) AS Sales,
       CAST(AVG(SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(SUM(SalePrice) AS DECIMAL(18,2)) AS Revenue
FROM s GROUP BY SizeBand ORDER BY MIN(SquareFeet);
GO

/* ======================= STEPS 36-42 : COST & PROFIT ===================== */

/* STEP 36 — Transaction cost breakdown. */
SELECT CostCategory,
       COUNT(*) AS CostLines,
       CAST(SUM(Amount) AS DECIMAL(18,2)) AS TotalCost,
       CAST(AVG(Amount) AS DECIMAL(18,2)) AS AvgCost,
       CAST(100.0 * SUM(Amount) / NULLIF(SUM(SUM(Amount)) OVER (),0) AS DECIMAL(10,2)) AS SharePct
FROM dbo.FactTransactionCost
GROUP BY CostCategory
ORDER BY TotalCost DESC;
GO

/* STEP 37 — Profit by city. */
WITH sale_cost AS (SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID),
prop_exp AS (SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID),
sale_counts AS (SELECT l.PropertyID, COUNT(*) AS SalesForProperty FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID GROUP BY l.PropertyID)
SELECT loc.City, COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(SUM(s.SalePrice - ISNULL(sc.TransactionCosts,0) - ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0)) AS DECIMAL(18,2)) AS GrossProfit,
       CAST(100.0 * SUM(s.SalePrice - ISNULL(sc.TransactionCosts,0) - ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0)) / NULLIF(SUM(s.SalePrice),0) AS DECIMAL(10,2)) AS MarginPct
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
JOIN dbo.DimLocation loc ON loc.LocationID=p.LocationID
LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
LEFT JOIN prop_exp pe ON pe.PropertyID=p.PropertyID
LEFT JOIN sale_counts sct ON sct.PropertyID=p.PropertyID
GROUP BY loc.City ORDER BY GrossProfit DESC;
GO

/* STEP 38 — Profit by neighborhood. */
WITH sale_cost AS (SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID),
prop_exp AS (SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID),
sale_counts AS (SELECT l.PropertyID, COUNT(*) AS SalesForProperty FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID GROUP BY l.PropertyID)
SELECT loc.City, loc.Neighborhood, COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(SUM(s.SalePrice - ISNULL(sc.TransactionCosts,0) - ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0)) AS DECIMAL(18,2)) AS GrossProfit
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
JOIN dbo.DimLocation loc ON loc.LocationID=p.LocationID
LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
LEFT JOIN prop_exp pe ON pe.PropertyID=p.PropertyID
LEFT JOIN sale_counts sct ON sct.PropertyID=p.PropertyID
GROUP BY loc.City, loc.Neighborhood ORDER BY GrossProfit DESC;
GO

/* STEP 39 — Profit by agent. */
WITH sale_cost AS (SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID),
prop_exp AS (SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID),
sale_counts AS (SELECT l.PropertyID, COUNT(*) AS SalesForProperty FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID GROUP BY l.PropertyID)
SELECT a.AgentName, COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(SUM(s.SalePrice - ISNULL(sc.TransactionCosts,0) - ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0)) AS DECIMAL(18,2)) AS GrossProfit
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimAgent a ON a.AgentID=l.AgentID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
LEFT JOIN prop_exp pe ON pe.PropertyID=p.PropertyID
LEFT JOIN sale_counts sct ON sct.PropertyID=p.PropertyID
GROUP BY a.AgentName ORDER BY GrossProfit DESC;
GO

/* STEP 40 — Profit margin band distribution. */
WITH sale_cost AS (SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID),
prop_exp AS (SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID),
sale_counts AS (SELECT l.PropertyID, COUNT(*) AS SalesForProperty FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID GROUP BY l.PropertyID),
x AS (
    SELECT s.SaleID, s.SalePrice,
           (s.SalePrice - ISNULL(sc.TransactionCosts,0) - ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0)) / NULLIF(s.SalePrice,0) * 100.0 AS MarginPct
    FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
    JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
    LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
    LEFT JOIN prop_exp pe ON pe.PropertyID=p.PropertyID
    LEFT JOIN sale_counts sct ON sct.PropertyID=p.PropertyID
), b AS (
    SELECT CASE WHEN MarginPct < 85 THEN '< 85%' WHEN MarginPct < 90 THEN '85-89.99%' WHEN MarginPct < 92 THEN '90-91.99%' ELSE '92%+' END AS MarginBand, *
    FROM x
)
SELECT MarginBand, COUNT(*) AS Sales, CAST(AVG(MarginPct) AS DECIMAL(10,2)) AS AvgMarginPct, CAST(SUM(SalePrice) AS DECIMAL(18,2)) AS Revenue
FROM b GROUP BY MarginBand ORDER BY MIN(MarginPct);
GO

/* STEP 41 — High cost-rate deals (top 10). */
WITH sale_cost AS (SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID),
prop_exp AS (SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID),
sale_counts AS (SELECT l.PropertyID, COUNT(*) AS SalesForProperty FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID GROUP BY l.PropertyID)
SELECT TOP 10 s.SaleID, p.PropertyType, loc.City,
       CAST(s.SalePrice AS DECIMAL(18,2)) AS SalePrice,
       CAST(100.0 * (ISNULL(sc.TransactionCosts,0) + ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0)) / NULLIF(s.SalePrice,0) AS DECIMAL(10,2)) AS CostRatePct
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
JOIN dbo.DimLocation loc ON loc.LocationID=p.LocationID
LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
LEFT JOIN prop_exp pe ON pe.PropertyID=p.PropertyID
LEFT JOIN sale_counts sct ON sct.PropertyID=p.PropertyID
ORDER BY CostRatePct DESC;
GO

/* STEP 42 — Profit margin by property type and city. */
WITH sale_cost AS (SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID),
prop_exp AS (SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID),
sale_counts AS (SELECT l.PropertyID, COUNT(*) AS SalesForProperty FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID GROUP BY l.PropertyID)
SELECT p.PropertyType, loc.City, COUNT(*) AS Sales,
       CAST(100.0 * SUM(s.SalePrice - ISNULL(sc.TransactionCosts,0) - ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0)) / NULLIF(SUM(s.SalePrice),0) AS DECIMAL(10,2)) AS MarginPct
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
JOIN dbo.DimLocation loc ON loc.LocationID=p.LocationID
LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
LEFT JOIN prop_exp pe ON pe.PropertyID=p.PropertyID
LEFT JOIN sale_counts sct ON sct.PropertyID=p.PropertyID
GROUP BY p.PropertyType, loc.City ORDER BY p.PropertyType, MarginPct DESC;
GO

/* ======================= STEPS 43-45 : PARETO / RANKING ================== */

/* STEP 43 — Neighborhood revenue contribution (Pareto). */
WITH n AS (
    SELECT loc.City + ' / ' + loc.Neighborhood AS Neighborhood, SUM(s.SalePrice) AS Revenue
    FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
    JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
    JOIN dbo.DimLocation loc ON loc.LocationID=p.LocationID
    GROUP BY loc.City, loc.Neighborhood
), r AS (
    SELECT Neighborhood, Revenue,
           Revenue / NULLIF(SUM(Revenue) OVER (),0) * 100.0 AS SharePct,
           SUM(Revenue) OVER (ORDER BY Revenue DESC) / NULLIF(SUM(Revenue) OVER (),0) * 100.0 AS CumulativePct,
           ROW_NUMBER() OVER (ORDER BY Revenue DESC) AS RankNo
    FROM n
)
SELECT RankNo, Neighborhood, CAST(Revenue AS DECIMAL(18,2)) AS Revenue,
       CAST(SharePct AS DECIMAL(10,2)) AS SharePct,
       CAST(CumulativePct AS DECIMAL(10,2)) AS CumulativePct
FROM r ORDER BY RankNo;
GO

/* STEP 44 — Property type profit contribution (Pareto). */
WITH sale_cost AS (SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID),
prop_exp AS (SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID),
sale_counts AS (SELECT l.PropertyID, COUNT(*) AS SalesForProperty FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID GROUP BY l.PropertyID),
pnl AS (
    SELECT p.PropertyType, SUM(s.SalePrice - ISNULL(sc.TransactionCosts,0) - ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0)) AS GrossProfit
    FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
    JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
    LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
    LEFT JOIN prop_exp pe ON pe.PropertyID=p.PropertyID
    LEFT JOIN sale_counts sct ON sct.PropertyID=p.PropertyID
    GROUP BY p.PropertyType
), r AS (
    SELECT PropertyType, GrossProfit,
           GrossProfit / NULLIF(SUM(GrossProfit) OVER (),0) * 100.0 AS SharePct,
           SUM(GrossProfit) OVER (ORDER BY GrossProfit DESC) / NULLIF(SUM(GrossProfit) OVER (),0) * 100.0 AS CumulativePct
    FROM pnl
)
SELECT PropertyType, CAST(GrossProfit AS DECIMAL(18,2)) AS GrossProfit,
       CAST(SharePct AS DECIMAL(10,2)) AS SharePct,
       CAST(CumulativePct AS DECIMAL(10,2)) AS CumulativePct
FROM r ORDER BY GrossProfit DESC;
GO

/* STEP 45 — Top 10 profitable sales. */
WITH sale_cost AS (SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID),
prop_exp AS (SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID),
sale_counts AS (SELECT l.PropertyID, COUNT(*) AS SalesForProperty FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID GROUP BY l.PropertyID)
SELECT TOP 10 s.SaleID, p.PropertyType, loc.City, loc.Neighborhood,
       CAST(s.SalePrice AS DECIMAL(18,2)) AS SalePrice,
       CAST(s.SalePrice - ISNULL(sc.TransactionCosts,0) - ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0) AS DECIMAL(18,2)) AS GrossProfit
FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
JOIN dbo.DimLocation loc ON loc.LocationID=p.LocationID
LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
LEFT JOIN prop_exp pe ON pe.PropertyID=p.PropertyID
LEFT JOIN sale_counts sct ON sct.PropertyID=p.PropertyID
ORDER BY GrossProfit DESC;
GO

/* ======================= STEPS 46-48 : DQ / RECONCILIATION =============== */

/* STEP 46 — Data quality checks. */
SELECT 'Listings invalid price' AS CheckName, COUNT(*) AS IssueCount FROM dbo.FactListing WHERE ListPrice <= 0
UNION ALL SELECT 'Sales invalid price', COUNT(*) FROM dbo.FactSale WHERE SalePrice <= 0
UNION ALL SELECT 'Close before contract', COUNT(*) FROM dbo.FactSale WHERE CloseDate < ContractDate
UNION ALL SELECT 'Contract before listing', COUNT(*) FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID WHERE s.ContractDate < l.ListDate
UNION ALL SELECT 'Sold missing DOM', COUNT(*) FROM dbo.FactListing WHERE Status='Sold' AND DaysOnMarket IS NULL
UNION ALL SELECT 'Negative transaction cost', COUNT(*) FROM dbo.FactTransactionCost WHERE Amount < 0
UNION ALL SELECT 'Duplicate listing IDs', COUNT(*) - COUNT(DISTINCT ListingID) FROM dbo.FactListing
UNION ALL SELECT 'Duplicate sale IDs', COUNT(*) - COUNT(DISTINCT SaleID) FROM dbo.FactSale;
GO

/* STEP 47 — Audit / row-count reconciliation. */
SELECT 'DimDate' AS TableName, COUNT(*) AS [RowCount] FROM dbo.DimDate
UNION ALL SELECT 'DimLocation', COUNT(*) FROM dbo.DimLocation
UNION ALL SELECT 'DimAgent', COUNT(*) FROM dbo.DimAgent
UNION ALL SELECT 'DimProperty', COUNT(*) FROM dbo.DimProperty
UNION ALL SELECT 'FactListing', COUNT(*) FROM dbo.FactListing
UNION ALL SELECT 'FactSale', COUNT(*) FROM dbo.FactSale
UNION ALL SELECT 'FactExpense', COUNT(*) FROM dbo.FactExpense
UNION ALL SELECT 'FactTransactionCost', COUNT(*) FROM dbo.FactTransactionCost;
GO

/* STEP 48 — Profit ledger reconciliation. */
WITH sale_cost AS (SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID),
prop_exp AS (SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID),
sale_counts AS (SELECT l.PropertyID, COUNT(*) AS SalesForProperty FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID GROUP BY l.PropertyID),
x AS (
    SELECT s.SaleID, s.SalePrice,
           ISNULL(sc.TransactionCosts,0) AS TransactionCosts,
           ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0) AS AllocPropertyExpense
    FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
    JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
    LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
    LEFT JOIN prop_exp pe ON pe.PropertyID=p.PropertyID
    LEFT JOIN sale_counts sct ON sct.PropertyID=p.PropertyID
)
SELECT COUNT(*) AS Sales,
       CAST(SUM(SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(SUM(TransactionCosts) AS DECIMAL(18,2)) AS TransactionCosts,
       CAST(SUM(AllocPropertyExpense) AS DECIMAL(18,2)) AS AllocPropertyExpense,
       CAST(SUM(SalePrice - TransactionCosts - AllocPropertyExpense) AS DECIMAL(18,2)) AS GrossProfit,
       CAST(SUM(SalePrice) - SUM(TransactionCosts) - SUM(AllocPropertyExpense) - SUM(SalePrice - TransactionCosts - AllocPropertyExpense) AS DECIMAL(18,2)) AS Variance
FROM x;
GO
