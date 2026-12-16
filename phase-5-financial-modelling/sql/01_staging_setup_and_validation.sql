/* =====================================================================
   01_staging_setup_and_validation.sql
   Load raw CSVs into stg.* then profile the data before any cleaning.
   Run in MeridianFinance. Expected counts are from the seeded dataset.
   ===================================================================== */
USE MeridianFinance;
GO

/* ---------------------------------------------------------------------
   1. BULK LOAD (adjust the folder path to your machine)
   --------------------------------------------------------------------- */
DECLARE @root NVARCHAR(400) = N'C:\Users\SOLUTION\Desktop\OPENCODE TUTORIALS\opencodeskills\DataAnalyst_MS\portfolio\phase-5-financial-modelling\data\';

TRUNCATE TABLE stg.Clients;
TRUNCATE TABLE stg.Contracts;
TRUNCATE TABLE stg.Invoices;
TRUNCATE TABLE stg.ContractCosts;
TRUNCATE TABLE stg.Opex;
TRUNCATE TABLE stg.BudgetRevenue;
TRUNCATE TABLE stg.Market;
TRUNCATE TABLE stg.Competitors;

BULK INSERT stg.Clients
FROM 'C:\Users\SOLUTION\Desktop\OPENCODE TUTORIALS\opencodeskills\DataAnalyst_MS\portfolio\phase-5-financial-modelling\data\Clients.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0d0a', TABLOCK);

BULK INSERT stg.Contracts
FROM 'C:\Users\SOLUTION\Desktop\OPENCODE TUTORIALS\opencodeskills\DataAnalyst_MS\portfolio\phase-5-financial-modelling\data\Contracts.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0d0a', TABLOCK);

BULK INSERT stg.Invoices
FROM 'C:\Users\SOLUTION\Desktop\OPENCODE TUTORIALS\opencodeskills\DataAnalyst_MS\portfolio\phase-5-financial-modelling\data\Invoices.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0d0a', TABLOCK);

BULK INSERT stg.ContractCosts
FROM 'C:\Users\SOLUTION\Desktop\OPENCODE TUTORIALS\opencodeskills\DataAnalyst_MS\portfolio\phase-5-financial-modelling\data\ContractCosts.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0d0a', TABLOCK);

BULK INSERT stg.Opex
FROM 'C:\Users\SOLUTION\Desktop\OPENCODE TUTORIALS\opencodeskills\DataAnalyst_MS\portfolio\phase-5-financial-modelling\data\Opex.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0d0a', TABLOCK);

BULK INSERT stg.BudgetRevenue
FROM 'C:\Users\SOLUTION\Desktop\OPENCODE TUTORIALS\opencodeskills\DataAnalyst_MS\portfolio\phase-5-financial-modelling\data\BudgetRevenue.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0d0a', TABLOCK);

BULK INSERT stg.Market
FROM 'C:\Users\SOLUTION\Desktop\OPENCODE TUTORIALS\opencodeskills\DataAnalyst_MS\portfolio\phase-5-financial-modelling\data\Market.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0d0a', TABLOCK);

BULK INSERT stg.Competitors
FROM 'C:\Users\SOLUTION\Desktop\OPENCODE TUTORIALS\opencodeskills\DataAnalyst_MS\portfolio\phase-5-financial-modelling\data\Competitors.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0d0a', TABLOCK);
GO

/* ---------------------------------------------------------------------
   2. ROW COUNTS — expect 64 / 140 / 995 / 1533 / 144 / 24 / 6 / 7
   --------------------------------------------------------------------- */
SELECT 'Clients' AS TableName, COUNT(*) AS Rows FROM stg.Clients
UNION ALL SELECT 'Contracts',       COUNT(*) FROM stg.Contracts
UNION ALL SELECT 'Invoices',        COUNT(*) FROM stg.Invoices
UNION ALL SELECT 'ContractCosts',   COUNT(*) FROM stg.ContractCosts
UNION ALL SELECT 'Opex',            COUNT(*) FROM stg.Opex
UNION ALL SELECT 'BudgetRevenue',   COUNT(*) FROM stg.BudgetRevenue
UNION ALL SELECT 'Market',          COUNT(*) FROM stg.Market
UNION ALL SELECT 'Competitors',     COUNT(*) FROM stg.Competitors;
GO

/* ---------------------------------------------------------------------
   3. KEY UNIQUENESS
   --------------------------------------------------------------------- */
SELECT 'Duplicate ClientID' AS CheckName, COUNT(*) AS Issues
FROM (SELECT ClientID FROM stg.Clients GROUP BY ClientID HAVING COUNT(*) > 1) x
UNION ALL
SELECT 'Duplicate ContractID', COUNT(*)
FROM (SELECT ContractID FROM stg.Contracts GROUP BY ContractID HAVING COUNT(*) > 1) x
UNION ALL
SELECT 'Duplicate InvoiceID', COUNT(*)
FROM (SELECT InvoiceID FROM stg.Invoices GROUP BY InvoiceID HAVING COUNT(*) > 1) x;
GO

/* Expected: 10 duplicate business invoices carry NEW InvoiceIDs, so this
   check is 0 while the next check finds them. */
SELECT COUNT(*) AS DuplicateBusinessInvoiceGroups
FROM (
    SELECT ContractID, InvoiceDate, Amount, Status
    FROM stg.Invoices
    GROUP BY ContractID, InvoiceDate, Amount, Status
    HAVING COUNT(*) > 1
) d;
GO

/* ---------------------------------------------------------------------
   4. DATE FORMATS — mixed ISO and DD/MM/YYYY
   --------------------------------------------------------------------- */
SELECT
    SUM(CASE WHEN TRY_CONVERT(date, InvoiceDate, 23) IS NOT NULL THEN 1 ELSE 0 END) AS IsoDates,
    SUM(CASE WHEN TRY_CONVERT(date, InvoiceDate, 23) IS NULL
                  AND TRY_CONVERT(date, InvoiceDate, 103) IS NOT NULL THEN 1 ELSE 0 END) AS DayFirstDates,
    SUM(CASE WHEN TRY_CONVERT(date, InvoiceDate, 23) IS NULL
                  AND TRY_CONVERT(date, InvoiceDate, 103) IS NULL THEN 1 ELSE 0 END) AS Unparseable
FROM stg.Invoices;
GO

/* ---------------------------------------------------------------------
   5. VALUE QUALITY
   --------------------------------------------------------------------- */
SELECT
    SUM(CASE WHEN TRY_CONVERT(decimal(18,2), Amount) IS NULL THEN 1 ELSE 0 END) AS NonNumericAmount,
    SUM(CASE WHEN TRY_CONVERT(decimal(18,2), Amount) < 0 THEN 1 ELSE 0 END)     AS NegativeAmount,
    SUM(CASE WHEN TRY_CONVERT(decimal(18,2), Amount) = 0 THEN 1 ELSE 0 END)     AS ZeroAmount
FROM stg.Invoices;
GO

SELECT
    SUM(CASE WHEN TRY_CONVERT(decimal(18,2), ContractValue) = 0 THEN 1 ELSE 0 END) AS ZeroValueContracts,
    SUM(CASE WHEN TRY_CONVERT(decimal(18,2), ContractValue) IS NULL THEN 1 ELSE 0 END) AS NonNumericValue
FROM stg.Contracts;
GO

/* ---------------------------------------------------------------------
   6. CATEGORY HYGIENE
   --------------------------------------------------------------------- */
SELECT Industry, COUNT(*) AS Clients
FROM stg.Clients
GROUP BY Industry
ORDER BY Clients DESC;
GO

SELECT Status, COUNT(*) AS Invoices
FROM stg.Invoices
GROUP BY Status;
GO

/* ---------------------------------------------------------------------
   7. COST OUTLIER PROFILE — compare to expected monthly cost
   --------------------------------------------------------------------- */
WITH c AS (
    SELECT ContractID,
           TRY_CONVERT(date, StartDate) AS StartDate,
           TRY_CONVERT(date, EndDate)   AS EndDate,
           TRY_CONVERT(decimal(18,2), ContractValue) AS ContractValue,
           TRY_CONVERT(decimal(6,4), DiscountPct)    AS DiscountPct
    FROM stg.Contracts
),
expected AS (
    SELECT c.ContractID,
           c.ContractValue * (1 - ISNULL(c.DiscountPct,0)) * 0.60
             / NULLIF(DATEDIFF(MONTH, c.StartDate, c.EndDate) + 1, 0) AS ExpectedMonthly
    FROM c
)
SELECT
    COUNT(*) AS CostRows,
    SUM(CASE WHEN t.TotalDirectCost > 4 * e.ExpectedMonthly THEN 1 ELSE 0 END) AS OutlierRows,
    MIN(t.TotalDirectCost) AS MinCost,
    MAX(t.TotalDirectCost) AS MaxCost
FROM stg.ContractCosts k
JOIN expected e ON e.ContractID = k.ContractID
CROSS APPLY (SELECT TRY_CONVERT(decimal(18,2), LTRIM(RTRIM(REPLACE(k.TotalDirectCost, CHAR(13), '')))) AS TotalDirectCost) t;
GO

/* ---------------------------------------------------------------------
   8. BUDGET COVERAGE
   --------------------------------------------------------------------- */
SELECT MIN(TRY_CONVERT(date, Month, 23)) AS FirstMonth,
       MAX(TRY_CONVERT(date, Month, 23)) AS LastMonth,
       COUNT(DISTINCT Month)             AS Months
FROM stg.Opex;
GO
