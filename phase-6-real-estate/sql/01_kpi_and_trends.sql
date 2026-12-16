/* 
=============================================================================
 RealEstateAnalytics — Phase 6
 01_kpi_and_trends.sql  (Analysis Steps 1-24)
-----------------------------------------------------------------------------
 Revenue/profit basis: closed sales (FactSale joined to sold listings) unless a
 step explicitly studies listing status / exposure. Currency USD.
 Profit = SalePrice - TransactionCosts - AllocatedPropertyExpense.
=============================================================================
*/
USE RealEstateAnalytics;
GO

/* =========================== STEPS 1-4 : KPIs & TREND ==================== */

/* STEP 1 — Headline KPIs (closed sales). */
WITH sale_cost AS (
    SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID
), prop_exp AS (
    SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID
), sale_counts AS (
    SELECT l.PropertyID, COUNT(*) AS SalesForProperty
    FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID GROUP BY l.PropertyID
), s AS (
    SELECT s.SaleID, s.SalePrice, l.DaysOnMarket, l.ListPrice,
           ISNULL(sc.TransactionCosts,0) AS TransactionCosts,
           ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0) AS AllocPropertyExpense
    FROM dbo.FactSale s
    JOIN dbo.FactListing l ON l.ListingID=s.ListingID
    LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
    LEFT JOIN prop_exp pe ON pe.PropertyID=l.PropertyID
    LEFT JOIN sale_counts sct ON sct.PropertyID=l.PropertyID
)
SELECT COUNT(*) AS TotalSales,
       CAST(SUM(SalePrice) AS DECIMAL(18,2)) AS TotalRevenue,
       CAST(AVG(SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(SUM(SalePrice - TransactionCosts - AllocPropertyExpense) AS DECIMAL(18,2)) AS GrossProfit,
       CAST(AVG(SalePrice - TransactionCosts - AllocPropertyExpense) AS DECIMAL(18,2)) AS AvgProfitPerSale,
       CAST(100.0 * SUM(SalePrice - TransactionCosts - AllocPropertyExpense) / NULLIF(SUM(SalePrice),0) AS DECIMAL(10,2)) AS ProfitMarginPct,
       CAST(AVG(CAST(DaysOnMarket AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgDaysOnMarket,
       CAST(100.0 * AVG(SalePrice / NULLIF(ListPrice,0)) AS DECIMAL(10,2)) AS AvgSaleToListPct
FROM s;
GO

/* STEP 2 — Monthly sales trend (closed sales). */
SELECT DATEFROMPARTS(YEAR(s.CloseDate),MONTH(s.CloseDate),1) AS MonthStart,
       DATENAME(MONTH,s.CloseDate) + ' ' + CAST(YEAR(s.CloseDate) AS varchar(4)) AS MonthLabel,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS TotalRevenue,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice
FROM dbo.FactSale s
GROUP BY DATEFROMPARTS(YEAR(s.CloseDate),MONTH(s.CloseDate),1), DATENAME(MONTH,s.CloseDate), YEAR(s.CloseDate), MONTH(s.CloseDate)
ORDER BY MonthStart;
GO

/* STEP 3 — Month-over-month revenue growth. */
WITH m AS (
    SELECT DATEFROMPARTS(YEAR(CloseDate),MONTH(CloseDate),1) AS MonthStart,
           SUM(SalePrice) AS Revenue
    FROM dbo.FactSale
    GROUP BY DATEFROMPARTS(YEAR(CloseDate),MONTH(CloseDate),1)
)
SELECT MonthStart,
       CAST(Revenue AS DECIMAL(18,2)) AS Revenue,
       CAST(Revenue - LAG(Revenue) OVER (ORDER BY MonthStart) AS DECIMAL(18,2)) AS MoMChange,
       CAST(100.0 * (Revenue - LAG(Revenue) OVER (ORDER BY MonthStart)) / NULLIF(LAG(Revenue) OVER (ORDER BY MonthStart),0) AS DECIMAL(10,2)) AS MoMPct
FROM m
ORDER BY MonthStart;
GO

/* STEP 4 — Listing status mix and exposure. */
SELECT Status,
       COUNT(*) AS Listings,
       CAST(SUM(ListPrice) AS DECIMAL(18,2)) AS ListValue,
       CAST(AVG(ListPrice) AS DECIMAL(18,2)) AS AvgListPrice,
       CAST(AVG(CAST(DaysOnMarket AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgDaysOnMarket
FROM dbo.FactListing
GROUP BY Status
ORDER BY Listings DESC;
GO

/* ======================= STEPS 5-9 : LOCATION & PROPERTY ================= */

/* STEP 5 — Top neighborhoods by revenue (closed sales). */
SELECT TOP 10 loc.City, loc.Neighborhood,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
JOIN dbo.DimLocation loc ON loc.LocationID=p.LocationID
GROUP BY loc.City, loc.Neighborhood
ORDER BY Revenue DESC;
GO

/* STEP 6 — City performance. */
SELECT loc.City,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet,0)) AS DECIMAL(18,2)) AS AvgPricePerSqFt
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
JOIN dbo.DimLocation loc ON loc.LocationID=p.LocationID
GROUP BY loc.City
ORDER BY Revenue DESC;
GO

/* STEP 7 — Property type performance. */
SELECT p.PropertyType,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice,
       CAST(AVG(CAST(p.SquareFeet AS DECIMAL(18,2))) AS DECIMAL(18,2)) AS AvgSqFt,
       CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet,0)) AS DECIMAL(18,2)) AS AvgPricePerSqFt
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
GROUP BY p.PropertyType
ORDER BY Revenue DESC;
GO

/* STEP 8 — Price per square foot by property type. */
SELECT p.PropertyType,
       CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet,0)) AS DECIMAL(18,2)) AS AvgPricePerSqFt,
       CAST(MIN(s.SalePrice / NULLIF(p.SquareFeet,0)) AS DECIMAL(18,2)) AS MinPricePerSqFt,
       CAST(MAX(s.SalePrice / NULLIF(p.SquareFeet,0)) AS DECIMAL(18,2)) AS MaxPricePerSqFt
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
GROUP BY p.PropertyType
ORDER BY AvgPricePerSqFt DESC;
GO

/* STEP 9 — Sale-to-list ratio by neighborhood. */
SELECT loc.City, loc.Neighborhood,
       COUNT(*) AS Sales,
       CAST(100.0 * AVG(s.SalePrice / NULLIF(l.ListPrice,0)) AS DECIMAL(10,2)) AS AvgSaleToListPct,
       CAST(AVG(CAST(l.DaysOnMarket AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgDaysOnMarket
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
JOIN dbo.DimLocation loc ON loc.LocationID=p.LocationID
GROUP BY loc.City, loc.Neighborhood
ORDER BY AvgSaleToListPct DESC;
GO

/* ======================= STEPS 10-14 : AGENTS ============================ */

/* STEP 10 — Top agents by revenue. */
SELECT TOP 10 a.AgentName, a.AgencyName,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimAgent a ON a.AgentID=l.AgentID
GROUP BY a.AgentName, a.AgencyName
ORDER BY Revenue DESC;
GO

/* STEP 11 — Agency performance. */
SELECT a.AgencyName,
       COUNT(DISTINCT a.AgentID) AS Agents,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue,
       CAST(AVG(s.SalePrice) AS DECIMAL(18,2)) AS AvgSalePrice
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimAgent a ON a.AgentID=l.AgentID
GROUP BY a.AgencyName
ORDER BY Revenue DESC;
GO

/* STEP 12 — Agent speed and pricing quality. */
WITH base AS (
    SELECT a.AgentName,
           COUNT(*) AS Sales,
           AVG(CAST(l.DaysOnMarket AS DECIMAL(10,2))) AS AvgDOM,
           AVG(s.SalePrice / NULLIF(l.ListPrice,0) * 100.0) AS AvgSaleToListPct
    FROM dbo.FactSale s
    JOIN dbo.FactListing l ON l.ListingID=s.ListingID
    JOIN dbo.DimAgent a ON a.AgentID=l.AgentID
    GROUP BY a.AgentName
)
SELECT AgentName, Sales,
       CAST(AvgDOM AS DECIMAL(10,2)) AS AvgDaysOnMarket,
       CAST(AvgSaleToListPct AS DECIMAL(10,2)) AS AvgSaleToListPct
FROM base
WHERE Sales >= 5
ORDER BY AvgSaleToListPct DESC, AvgDaysOnMarket ASC;
GO

/* STEP 13 — Agent property-type mix. */
SELECT a.AgentName, p.PropertyType, COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS DECIMAL(18,2)) AS Revenue
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimAgent a ON a.AgentID=l.AgentID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
GROUP BY a.AgentName, p.PropertyType
ORDER BY a.AgentName, Revenue DESC;
GO

/* STEP 14 — Agent contribution share (Pareto). */
WITH a AS (
    SELECT a.AgentName, SUM(s.SalePrice) AS Revenue
    FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
    JOIN dbo.DimAgent a ON a.AgentID=l.AgentID
    GROUP BY a.AgentName
), r AS (
    SELECT AgentName, Revenue,
           Revenue / NULLIF(SUM(Revenue) OVER (),0) * 100.0 AS SharePct,
           SUM(Revenue) OVER (ORDER BY Revenue DESC) / NULLIF(SUM(Revenue) OVER (),0) * 100.0 AS CumulativePct,
           ROW_NUMBER() OVER (ORDER BY Revenue DESC) AS AgentRank
    FROM a
)
SELECT AgentRank, AgentName, CAST(Revenue AS DECIMAL(18,2)) AS Revenue,
       CAST(SharePct AS DECIMAL(10,2)) AS SharePct,
       CAST(CumulativePct AS DECIMAL(10,2)) AS CumulativePct
FROM r
ORDER BY AgentRank;
GO
