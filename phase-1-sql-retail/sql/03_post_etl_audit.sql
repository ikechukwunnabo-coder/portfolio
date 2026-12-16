/*
=============================================================================
 RetailPro Stores Ltd. — Project 1
 03_post_etl_audit.sql
-----------------------------------------------------------------------------
 Purpose : Six-check post-ETL audit proving the clean model is trustworthy.
           Run top-to-bottom; every check should return a PASS state.
=============================================================================
*/

USE RetailProAnalytics;
GO

/* CHECK 1 — Row counts & the full staged-vs-loaded reconciliation.
   Staged records: 1,000 + 8 + 50 + 6 + 10,000 + 22,887 = 33,951 raw rows,
   minus 1 de-duplicated detail = 33,950 loaded records.                    */
SELECT 'Customers' AS TableName, COUNT(*) AS Loaded FROM dbo.Customers
UNION ALL SELECT 'Categories',   COUNT(*) FROM dbo.Categories
UNION ALL SELECT 'Products',     COUNT(*) FROM dbo.Products
UNION ALL SELECT 'Branches',     COUNT(*) FROM dbo.Branches
UNION ALL SELECT 'Orders',       COUNT(*) FROM dbo.Orders
UNION ALL SELECT 'OrderDetails', COUNT(*) FROM dbo.OrderDetails;
GO

/* CHECK 2 — Primary-key uniqueness (each returns 0). */
SELECT 'Customers' AS T, COUNT(*) - COUNT(DISTINCT CustomerID) AS DupPK FROM dbo.Customers
UNION ALL SELECT 'Orders', COUNT(*) - COUNT(DISTINCT OrderID) FROM dbo.Orders
UNION ALL SELECT 'OrderDetails', COUNT(*) - COUNT(DISTINCT OrderDetailID) FROM dbo.OrderDetails
UNION ALL SELECT 'Products', COUNT(*) - COUNT(DISTINCT ProductID) FROM dbo.Products;
GO

/* CHECK 3 — Foreign-key orphans (each returns 0). */
SELECT 'Orders→Customers' AS Relationship, COUNT(*) AS Orphans
FROM dbo.Orders o LEFT JOIN dbo.Customers c ON c.CustomerID = o.CustomerID
WHERE c.CustomerID IS NULL
UNION ALL
SELECT 'Orders→Branches', COUNT(*)
FROM dbo.Orders o LEFT JOIN dbo.Branches b ON b.BranchID = o.BranchID
WHERE b.BranchID IS NULL
UNION ALL
SELECT 'OrderDetails→Orders', COUNT(*)
FROM dbo.OrderDetails od LEFT JOIN dbo.Orders o ON o.OrderID = od.OrderID
WHERE o.OrderID IS NULL
UNION ALL
SELECT 'OrderDetails→Products', COUNT(*)
FROM dbo.OrderDetails od LEFT JOIN dbo.Products p ON p.ProductID = od.ProductID
WHERE p.ProductID IS NULL
UNION ALL
SELECT 'Products→Categories', COUNT(*)
FROM dbo.Products p LEFT JOIN dbo.Categories c ON c.CategoryID = p.CategoryID
WHERE c.CategoryID IS NULL;
GO

/* CHECK 4 — Duplicate OrderID/ProductID remaining (expect 0).
   The deliberate duplicate (IDs 126 / 999999) must be resolved to one row.  */
SELECT COUNT(*) AS RemainingDuplicates
FROM (
    SELECT OrderID, ProductID
    FROM dbo.OrderDetails
    GROUP BY OrderID, ProductID
    HAVING COUNT(*) > 1
) d;
GO

/* CHECK 5 — Value sanity: no negative quantities, prices or out-of-range
   discounts; the known NULL discount (OrderDetailID 501) is preserved.      */
SELECT
    SUM(CASE WHEN Quantity   <= 0 THEN 1 ELSE 0 END) AS BadQuantity,
    SUM(CASE WHEN UnitPrice  <= 0 THEN 1 ELSE 0 END) AS BadPrice,
    SUM(CASE WHEN DiscountPct < 0 OR DiscountPct > 100 THEN 1 ELSE 0 END) AS BadDiscount,
    SUM(CASE WHEN DiscountPct IS NULL THEN 1 ELSE 0 END) AS NullDiscounts
FROM dbo.OrderDetails;
GO

SELECT OrderDetailID, OrderID, ProductID, Quantity, UnitPrice, DiscountPct
FROM dbo.OrderDetails
WHERE OrderDetailID = 501;   -- expect DiscountPct = NULL
GO

/* CHECK 6 — Revenue tie-out (Completed basis).
   GrossRevenue and DiscountAmount here must match the Python pipeline and
   the report benchmarks (≈ ₦12.16bn gross, ≈ ₦414.26m discounts).          */
SELECT
    COUNT(DISTINCT o.OrderID)                                        AS CompletedOrders,
    COUNT(*)                                                         AS CompletedLines,
    CAST(SUM(od.Quantity * od.UnitPrice) AS DECIMAL(18,2))           AS GrossRevenue,
    CAST(SUM(od.Quantity * od.UnitPrice * COALESCE(od.DiscountPct,0)/100.0)
         AS DECIMAL(18,2))                                           AS TotalDiscounts,
    CAST(SUM(od.Quantity * od.UnitPrice * (1 - COALESCE(od.DiscountPct,0)/100.0))
         AS DECIMAL(18,2))                                           AS NetRevenue
FROM dbo.OrderDetails od
JOIN dbo.Orders o ON o.OrderID = od.OrderID
WHERE o.OrderStatus = 'Completed';
GO
