/*
=============================================================================
 RetailPro Stores Ltd. — Project 1
 02_etl_clean_and_load.sql
-----------------------------------------------------------------------------
 Purpose : Transform staging data into the clean dbo.* model.
 Decisions (locked):
   • Gender   F / female → Female ; M / male → Male ; else Unknown
   • Payment  TRIM + title-case normalisation (bank transfer → Bank Transfer)
   • City     blank retained as NULL (never dropped)
   • Duplicate OrderID/ProductID → keep the lowest OrderDetailID (126), drop 999999
   • Discount missing → NULL (never 0)
 Load parents before children to satisfy FKs.
=============================================================================
*/

USE RetailProAnalytics;
GO

BEGIN TRY
    BEGIN TRANSACTION;

    /* ---- Dimensions ------------------------------------------------------ */
    INSERT INTO dbo.Categories (CategoryID, CategoryName)
    SELECT TRY_CONVERT(INT, CategoryID), LTRIM(RTRIM(CategoryName))
    FROM stg.Categories_Raw
    WHERE TRY_CONVERT(INT, CategoryID) IS NOT NULL;

    INSERT INTO dbo.Branches (BranchID, BranchName, City, Region)
    SELECT TRY_CONVERT(INT, BranchID), LTRIM(RTRIM(BranchName)),
           NULLIF(LTRIM(RTRIM(City)), ''), NULLIF(LTRIM(RTRIM(Region)), '')
    FROM stg.Branches_Raw
    WHERE TRY_CONVERT(INT, BranchID) IS NOT NULL;

    INSERT INTO dbo.Customers (CustomerID, FirstName, LastName, Gender, City, RegistrationDate)
    SELECT
        TRY_CONVERT(INT, CustomerID),
        LTRIM(RTRIM(FirstName)),
        LTRIM(RTRIM(LastName)),
        CASE
            WHEN UPPER(LTRIM(RTRIM(Gender))) IN ('F','FEMALE') THEN 'Female'
            WHEN UPPER(LTRIM(RTRIM(Gender))) IN ('M','MALE')   THEN 'Male'
            ELSE 'Unknown'
        END,
        NULLIF(LTRIM(RTRIM(City)), ''),
        TRY_CONVERT(DATE, RegistrationDate)
    FROM stg.Customers_Raw
    WHERE TRY_CONVERT(INT, CustomerID) IS NOT NULL;

    INSERT INTO dbo.Products (ProductID, ProductName, CategoryID, UnitPrice, CostPrice)
    SELECT TRY_CONVERT(INT, ProductID), LTRIM(RTRIM(ProductName)),
           TRY_CONVERT(INT, CategoryID),
           TRY_CONVERT(DECIMAL(12,2), UnitPrice),
           TRY_CONVERT(DECIMAL(12,2), CostPrice)
    FROM stg.Products_Raw
    WHERE TRY_CONVERT(INT, ProductID) IS NOT NULL;

    /* ---- Orders ---------------------------------------------------------- */
    INSERT INTO dbo.Orders (OrderID, CustomerID, BranchID, OrderDate, OrderStatus, PaymentMethod)
    SELECT
        TRY_CONVERT(INT, OrderID),
        TRY_CONVERT(INT, CustomerID),
        TRY_CONVERT(INT, BranchID),
        TRY_CONVERT(DATE, OrderDate),
        LTRIM(RTRIM(OrderStatus)),
        CASE
            WHEN LOWER(LTRIM(RTRIM(PaymentMethod))) = 'bank transfer' THEN 'Bank Transfer'
            WHEN LOWER(LTRIM(RTRIM(PaymentMethod))) = 'cash'          THEN 'Cash'
            WHEN LOWER(LTRIM(RTRIM(PaymentMethod))) = 'card'          THEN 'Card'
            WHEN LOWER(LTRIM(RTRIM(PaymentMethod))) = 'mobile money'  THEN 'Mobile Money'
            WHEN LOWER(LTRIM(RTRIM(PaymentMethod))) = 'mobile wallet' THEN 'Mobile Wallet'
            WHEN LOWER(LTRIM(RTRIM(PaymentMethod))) = 'ussd'          THEN 'Ussd'
            WHEN LOWER(LTRIM(RTRIM(PaymentMethod))) = 'transfer'      THEN 'Transfer'
            ELSE NULLIF(LTRIM(RTRIM(PaymentMethod)), '')
        END
    FROM stg.Orders_Raw
    WHERE TRY_CONVERT(INT, OrderID) IS NOT NULL;

    /* ---- Order details (de-duplicate, preserve NULL discount) ------------ */
    ;WITH ranked AS (
        SELECT
            TRY_CONVERT(INT, OrderDetailID) AS OrderDetailID,
            TRY_CONVERT(INT, OrderID)       AS OrderID,
            TRY_CONVERT(INT, ProductID)     AS ProductID,
            TRY_CONVERT(INT, Quantity)      AS Quantity,
            TRY_CONVERT(DECIMAL(12,2), UnitPrice) AS UnitPrice,
            TRY_CONVERT(DECIMAL(5,2), NULLIF(LTRIM(RTRIM(DiscountPct)), '')) AS DiscountPct,
            ROW_NUMBER() OVER (
                PARTITION BY TRY_CONVERT(INT, OrderID), TRY_CONVERT(INT, ProductID)
                ORDER BY TRY_CONVERT(INT, OrderDetailID) ASC
            ) AS rn
        FROM stg.OrderDetails_Raw
        WHERE TRY_CONVERT(INT, OrderDetailID) IS NOT NULL
    )
    INSERT INTO dbo.OrderDetails (OrderDetailID, OrderID, ProductID, Quantity, UnitPrice, DiscountPct)
    SELECT OrderDetailID, OrderID, ProductID, Quantity, UnitPrice, DiscountPct
    FROM ranked
    WHERE rn = 1;

    COMMIT TRANSACTION;
    PRINT 'ETL committed.';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
GO

/* Row counts after load (expect 22,886 in OrderDetails). */
SELECT 'Customers'    AS TableName, COUNT(*) AS RowsLoaded FROM dbo.Customers
UNION ALL SELECT 'Categories',   COUNT(*) FROM dbo.Categories
UNION ALL SELECT 'Products',     COUNT(*) FROM dbo.Products
UNION ALL SELECT 'Branches',     COUNT(*) FROM dbo.Branches
UNION ALL SELECT 'Orders',       COUNT(*) FROM dbo.Orders
UNION ALL SELECT 'OrderDetails', COUNT(*) FROM dbo.OrderDetails;
GO
