/*
=============================================================================
 RetailPro Stores Ltd. — Project 1
 01_staging_setup_and_validation.sql
-----------------------------------------------------------------------------
 Purpose : Create permissive staging tables, bulk-load the raw CSVs, then run
           the data-quality profiling queries that drive the cleaning
           decisions in 02_etl.
 Method  : BULK INSERT every CSV into its stg.*_Raw table. The DataDir
           SQLCMD variable points at the folder holding the raw CSV files;
           override it from the command line when running elsewhere:

             sqlcmd -S "SERVER" -E -C -d master -i 01_staging_setup_and_validation.sql -v DataDir="C:\path\to\RetailPro_Project1_Dataset"
=============================================================================
*/
:setvar DataDir "C:\Users\SOLUTION\Desktop\OPENCODE TUTORIALS\opencodeskills\DataAnalyst_MS\RetailPro_Project1_Dataset"

USE RetailProAnalytics;
GO

DROP TABLE IF EXISTS stg.OrderDetails_Raw;
DROP TABLE IF EXISTS stg.Orders_Raw;
DROP TABLE IF EXISTS stg.Products_Raw;
DROP TABLE IF EXISTS stg.Branches_Raw;
DROP TABLE IF EXISTS stg.Categories_Raw;
DROP TABLE IF EXISTS stg.Customers_Raw;
GO

CREATE TABLE stg.Customers_Raw (
    CustomerID NVARCHAR(50), FirstName NVARCHAR(100), LastName NVARCHAR(100),
    Gender NVARCHAR(50), City NVARCHAR(100), RegistrationDate NVARCHAR(50)
);
CREATE TABLE stg.Categories_Raw (
    CategoryID NVARCHAR(50), CategoryName NVARCHAR(100)
);
CREATE TABLE stg.Products_Raw (
    ProductID NVARCHAR(50), ProductName NVARCHAR(150), CategoryID NVARCHAR(50),
    UnitPrice NVARCHAR(50), CostPrice NVARCHAR(50)
);
CREATE TABLE stg.Branches_Raw (
    BranchID NVARCHAR(50), BranchName NVARCHAR(100), City NVARCHAR(100), Region NVARCHAR(50)
);
CREATE TABLE stg.Orders_Raw (
    OrderID NVARCHAR(50), CustomerID NVARCHAR(50), BranchID NVARCHAR(50),
    OrderDate NVARCHAR(50), OrderStatus NVARCHAR(50), PaymentMethod NVARCHAR(50)
);
CREATE TABLE stg.OrderDetails_Raw (
    OrderDetailID NVARCHAR(50), OrderID NVARCHAR(50), ProductID NVARCHAR(50),
    Quantity NVARCHAR(50), UnitPrice NVARCHAR(50), DiscountPct NVARCHAR(50)
);
GO

/* --------------------------------------------------------------------------
   LOAD — bulk-load each raw CSV. The files are UTF-8 with LF line endings,
   so ROWTERMINATOR is 0x0a and the header row is skipped with FIRSTROW=2.
-------------------------------------------------------------------------- */
BULK INSERT stg.Customers_Raw FROM '$(DataDir)\Customers_Raw.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a',
      CODEPAGE = '65001', TABLOCK);

BULK INSERT stg.Categories_Raw FROM '$(DataDir)\Categories.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a',
      CODEPAGE = '65001', TABLOCK);

BULK INSERT stg.Products_Raw FROM '$(DataDir)\Products.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a',
      CODEPAGE = '65001', TABLOCK);

BULK INSERT stg.Branches_Raw FROM '$(DataDir)\Branches.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a',
      CODEPAGE = '65001', TABLOCK);

BULK INSERT stg.Orders_Raw FROM '$(DataDir)\Orders_Raw.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a',
      CODEPAGE = '65001', TABLOCK);

BULK INSERT stg.OrderDetails_Raw FROM '$(DataDir)\OrderDetails_Raw.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a',
      CODEPAGE = '65001', TABLOCK);
GO

/* --------------------------------------------------------------------------
   CHECK 1 — Row counts must match the README expectations.
-------------------------------------------------------------------------- */
SELECT 'Customers_Raw'   AS TableName, COUNT(*) AS RowsLoaded FROM stg.Customers_Raw
UNION ALL SELECT 'Categories_Raw',   COUNT(*) FROM stg.Categories_Raw
UNION ALL SELECT 'Products_Raw',     COUNT(*) FROM stg.Products_Raw
UNION ALL SELECT 'Branches_Raw',     COUNT(*) FROM stg.Branches_Raw
UNION ALL SELECT 'Orders_Raw',       COUNT(*) FROM stg.Orders_Raw
UNION ALL SELECT 'OrderDetails_Raw', COUNT(*) FROM stg.OrderDetails_Raw;
GO

/* CHECK 2 — Blank customer cities (keep the customers; relabel in reports). */
SELECT CustomerID, FirstName, LastName, City
FROM stg.Customers_Raw
WHERE NULLIF(LTRIM(RTRIM(City)), '') IS NULL;
GO

/* CHECK 3 — Gender label variants (normalise in ETL). */
SELECT Gender, COUNT(*) AS Records
FROM stg.Customers_Raw
GROUP BY Gender
ORDER BY Gender;
GO

/* CHECK 4 — Payment-method casing variants (normalise in ETL). */
SELECT PaymentMethod, COUNT(*) AS Records
FROM stg.Orders_Raw
GROUP BY PaymentMethod
ORDER BY PaymentMethod;
GO

/* CHECK 5 — Order-status distribution. */
SELECT OrderStatus, COUNT(*) AS Records
FROM stg.Orders_Raw
GROUP BY OrderStatus
ORDER BY Records DESC;
GO

/* CHECK 6 — Duplicate OrderID/ProductID combinations (de-dupe in ETL). */
SELECT OrderID, ProductID, COUNT(*) AS Occurrences,
       MIN(TRY_CONVERT(INT, OrderDetailID)) AS KeepID,
       MAX(TRY_CONVERT(INT, OrderDetailID)) AS DropID
FROM stg.OrderDetails_Raw
GROUP BY OrderID, ProductID
HAVING COUNT(*) > 1;
GO

/* CHECK 7 — Missing discount values (must stay NULL, never 0). */
SELECT OrderDetailID, OrderID, ProductID, Quantity, UnitPrice, DiscountPct
FROM stg.OrderDetails_Raw
WHERE NULLIF(LTRIM(RTRIM(DiscountPct)), '') IS NULL;
GO

/* CHECK 8 — Numeric conversion failures (should be empty). */
SELECT *
FROM stg.OrderDetails_Raw
WHERE TRY_CONVERT(INT, OrderDetailID) IS NULL
   OR TRY_CONVERT(INT, OrderID)       IS NULL
   OR TRY_CONVERT(INT, ProductID)     IS NULL
   OR TRY_CONVERT(INT, Quantity)      IS NULL
   OR TRY_CONVERT(DECIMAL(12,2), UnitPrice) IS NULL
   OR (NULLIF(LTRIM(RTRIM(DiscountPct)), '') IS NOT NULL
       AND TRY_CONVERT(DECIMAL(5,2), DiscountPct) IS NULL);
GO

/* CHECK 9 — Orphan foreign keys in staging (should be empty). */
SELECT 'Orders.CustomerID' AS CheckName, COUNT(*) AS Orphans
FROM stg.Orders_Raw o
LEFT JOIN stg.Customers_Raw c ON c.CustomerID = o.CustomerID
WHERE c.CustomerID IS NULL
UNION ALL
SELECT 'Orders.BranchID', COUNT(*)
FROM stg.Orders_Raw o
LEFT JOIN stg.Branches_Raw b ON b.BranchID = o.BranchID
WHERE b.BranchID IS NULL
UNION ALL
SELECT 'OrderDetails.OrderID', COUNT(*)
FROM stg.OrderDetails_Raw od
LEFT JOIN stg.Orders_Raw o ON o.OrderID = od.OrderID
WHERE o.OrderID IS NULL
UNION ALL
SELECT 'OrderDetails.ProductID', COUNT(*)
FROM stg.OrderDetails_Raw od
LEFT JOIN stg.Products_Raw p ON p.ProductID = od.ProductID
WHERE p.ProductID IS NULL;
GO
