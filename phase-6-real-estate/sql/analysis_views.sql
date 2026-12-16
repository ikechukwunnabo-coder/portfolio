/* Phase 6 - RealEstateAnalytics core analysis queries (SQL Server) */
USE RealEstateAnalytics;
GO

/* Q1 Listing status */
SELECT Status, COUNT(*) AS Listings, CAST(AVG(CAST(ListPrice AS decimal(18,2))) AS decimal(18,2)) AS AvgListPrice,
       CAST(AVG(CAST(DaysOnMarket AS decimal(18,2))) AS decimal(18,2)) AS AvgDaysOnMarket
FROM dbo.FactListing
GROUP BY Status
ORDER BY Listings DESC;
GO

/* Q2 Neighborhood performance (sold) */
SELECT loc.City, loc.Neighborhood, COUNT(*) AS Sales,
       CAST(AVG(s.SalePrice) AS decimal(18,2)) AS AvgSalePrice,
       CAST(AVG(CAST(l.DaysOnMarket AS decimal(18,2))) AS decimal(18,2)) AS AvgDaysOnMarket,
       CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet,0)) AS decimal(18,2)) AS AvgPricePerSqFt,
       CAST(AVG(s.SalePrice / NULLIF(l.ListPrice,0) * 100) AS decimal(10,2)) AS AvgSaleToListPct
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID = s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID = l.PropertyID
JOIN dbo.DimLocation loc ON loc.LocationID = p.LocationID
GROUP BY loc.City, loc.Neighborhood
ORDER BY AvgSalePrice DESC;
GO

/* Q3 Monthly sales trend */
SELECT DATEFROMPARTS(YEAR(s.CloseDate),MONTH(s.CloseDate),1) AS CloseMonth,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS decimal(18,2)) AS TotalRevenue,
       CAST(AVG(s.SalePrice) AS decimal(18,2)) AS AvgSalePrice,
       CAST(AVG(CAST(l.DaysOnMarket AS decimal(18,2))) AS decimal(18,2)) AS AvgDaysOnMarket,
       CAST(AVG(s.SalePrice / NULLIF(l.ListPrice,0) * 100) AS decimal(10,2)) AS AvgSaleToListPct
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
GROUP BY DATEFROMPARTS(YEAR(s.CloseDate),MONTH(s.CloseDate),1)
ORDER BY CloseMonth;
GO

/* Q4 Agent performance */
SELECT a.AgentName, a.AgencyName, COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS decimal(18,2)) AS TotalRevenue,
       CAST(AVG(s.SalePrice) AS decimal(18,2)) AS AvgSalePrice,
       CAST(AVG(CAST(l.DaysOnMarket AS decimal(18,2))) AS decimal(18,2)) AS AvgDaysOnMarket,
       CAST(AVG(s.SalePrice / NULLIF(l.ListPrice,0) * 100) AS decimal(10,2)) AS AvgSaleToListPct
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimAgent a ON a.AgentID=l.AgentID
GROUP BY a.AgentName, a.AgencyName
ORDER BY TotalRevenue DESC;
GO

/* Q5 Property type performance */
SELECT p.PropertyType, COUNT(*) AS Sales,
       CAST(AVG(s.SalePrice) AS decimal(18,2)) AS AvgSalePrice,
       CAST(AVG(CAST(p.SquareFeet AS decimal(18,2))) AS decimal(18,2)) AS AvgSqFt,
       CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet,0)) AS decimal(18,2)) AS AvgPricePerSqFt,
       CAST(AVG(CAST(l.DaysOnMarket AS decimal(18,2))) AS decimal(18,2)) AS AvgDaysOnMarket
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
GROUP BY p.PropertyType
ORDER BY AvgSalePrice DESC;
GO

/* Q6 Profitability by property type */
WITH sale_cost AS (
  SELECT SaleID, SUM(Amount) AS TransactionCosts FROM dbo.FactTransactionCost GROUP BY SaleID
), prop_exp AS (
  SELECT PropertyID, SUM(Amount) AS PropertyExpenseTotal FROM dbo.FactExpense GROUP BY PropertyID
), sale_counts AS (
  SELECT l.PropertyID, COUNT(*) AS SalesForProperty
  FROM dbo.FactSale s JOIN dbo.FactListing l ON l.ListingID=s.ListingID
  GROUP BY l.PropertyID
)
SELECT p.PropertyType,
       COUNT(*) AS Sales,
       CAST(SUM(s.SalePrice) AS decimal(18,2)) AS Revenue,
       CAST(SUM(ISNULL(sc.TransactionCosts,0)) AS decimal(18,2)) AS TransactionCosts,
       CAST(SUM(ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0)) AS decimal(18,2)) AS AllocatedPropertyExpense,
       CAST(SUM(s.SalePrice - ISNULL(sc.TransactionCosts,0) - ISNULL(pe.PropertyExpenseTotal,0)/NULLIF(sct.SalesForProperty,0)) AS decimal(18,2)) AS GrossProfit
FROM dbo.FactSale s
JOIN dbo.FactListing l ON l.ListingID=s.ListingID
JOIN dbo.DimProperty p ON p.PropertyID=l.PropertyID
LEFT JOIN sale_cost sc ON sc.SaleID=s.SaleID
LEFT JOIN prop_exp pe ON pe.PropertyID=p.PropertyID
LEFT JOIN sale_counts sct ON sct.PropertyID=p.PropertyID
GROUP BY p.PropertyType
ORDER BY GrossProfit DESC;
GO
