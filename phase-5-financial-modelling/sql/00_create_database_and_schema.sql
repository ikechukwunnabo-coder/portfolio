/* =====================================================================
   PHASE 5 — MERIDIAN ADVISORY PARTNERS
   00_create_database_and_schema.sql
   SQL-first FP&A model: database, schemas, staging tables, typed model,
   and reporting views. Portable T-SQL (SQL Server 2019+).
   ===================================================================== */

IF DB_ID('MeridianFinance') IS NULL
    CREATE DATABASE MeridianFinance;
GO
USE MeridianFinance;
GO

IF SCHEMA_ID('stg') IS NULL EXEC('CREATE SCHEMA stg');
IF SCHEMA_ID('dbo') IS NULL EXEC('CREATE SCHEMA dbo');
IF SCHEMA_ID('rpt') IS NULL EXEC('CREATE SCHEMA rpt');
GO

/* ---------------------------------------------------------------------
   Date parser — mirrors pandas to_datetime(format='mixed', dayfirst=True)
   so SQL parity matches the Python pipeline on ambiguous ISO strings.
   For 'YYYY-MM-DD' where month and day are both <= 12, dayfirst treats
   the middle token as the day (i.e. swaps month and day).
   --------------------------------------------------------------------- */
CREATE OR ALTER FUNCTION dbo.fn_ParseDayFirstMixed (@s nvarchar(64))
RETURNS date
AS
BEGIN
    DECLARE @t nvarchar(64) = LTRIM(RTRIM(@s));
    IF @t IS NULL OR @t = '' RETURN NULL;

    IF @t LIKE '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
    BEGIN
        DECLARE @y int = TRY_CONVERT(int, SUBSTRING(@t, 1, 4));
        DECLARE @m int = TRY_CONVERT(int, SUBSTRING(@t, 6, 2));
        DECLARE @d int = TRY_CONVERT(int, SUBSTRING(@t, 9, 2));
        DECLARE @normal  date = TRY_CONVERT(date, CONCAT(@y, '-', RIGHT('0' + CAST(@m AS varchar(2)), 2), '-', RIGHT('0' + CAST(@d AS varchar(2)), 2)), 23);
        DECLARE @swapped date = TRY_CONVERT(date, CONCAT(@y, '-', RIGHT('0' + CAST(@d AS varchar(2)), 2), '-', RIGHT('0' + CAST(@m AS varchar(2)), 2)), 23);
        IF @m <= 12 AND @d <= 12 RETURN @swapped;
        IF @m <= 12 RETURN @normal;
        RETURN @swapped;
    END

    RETURN COALESCE(TRY_CONVERT(date, @t, 103),
                    TRY_CONVERT(date, @t, 101),
                    TRY_CONVERT(date, @t, 23),
                    TRY_CONVERT(date, @t));
END;
GO

/* ---------------------------------------------------------------------
   1. STAGING — raw text columns, exactly as loaded from CSV
   --------------------------------------------------------------------- */
DROP TABLE IF EXISTS stg.Competitors;
DROP TABLE IF EXISTS stg.Market;
DROP TABLE IF EXISTS stg.BudgetRevenue;
DROP TABLE IF EXISTS stg.Opex;
DROP TABLE IF EXISTS stg.ContractCosts;
DROP TABLE IF EXISTS stg.Invoices;
DROP TABLE IF EXISTS stg.Contracts;
DROP TABLE IF EXISTS stg.Clients;
GO

CREATE TABLE stg.Clients (
    ClientID          NVARCHAR(20),
    ClientName        NVARCHAR(120),
    Industry          NVARCHAR(60),
    Segment           NVARCHAR(30),
    Region            NVARCHAR(40),
    AcquisitionYear   NVARCHAR(10),
    CreditTermsDays   NVARCHAR(10),
    AccountManager    NVARCHAR(60)
);

CREATE TABLE stg.Contracts (
    ContractID         NVARCHAR(20),
    ClientID           NVARCHAR(20),
    ServiceLine        NVARCHAR(60),
    BillingModel       NVARCHAR(40),
    StartDate          NVARCHAR(20),
    EndDate            NVARCHAR(20),
    ContractValue      NVARCHAR(30),
    DiscountPct        NVARCHAR(20),
    Status             NVARCHAR(30),
    DeliveryLead       NVARCHAR(60),
    ClientSatisfaction NVARCHAR(20)
);

CREATE TABLE stg.Invoices (
    InvoiceID         NVARCHAR(20),
    ContractID        NVARCHAR(20),
    ClientID          NVARCHAR(20),
    InvoiceDate       NVARCHAR(30),
    Amount            NVARCHAR(30),
    Status            NVARCHAR(30),
    PaidDate          NVARCHAR(30),
    PaymentTermsDays  NVARCHAR(10)
);

CREATE TABLE stg.ContractCosts (
    ContractID       NVARCHAR(20),
    Month            NVARCHAR(20),
    DirectLabor      NVARCHAR(30),
    Subcontractor    NVARCHAR(30),
    Expenses         NVARCHAR(30),
    TotalDirectCost  NVARCHAR(30)
);

CREATE TABLE stg.Opex (
    Month     NVARCHAR(20),
    Category  NVARCHAR(60),
    Actual    NVARCHAR(30),
    Budget    NVARCHAR(30)
);

CREATE TABLE stg.BudgetRevenue (
    Month          NVARCHAR(20),
    BudgetRevenue  NVARCHAR(30)
);

CREATE TABLE stg.Market (
    ServiceLine     NVARCHAR(60),
    MarketSize2025  NVARCHAR(30),
    GrowthPct       NVARCHAR(20),
    OurRevenue2025  NVARCHAR(30),
    SharePct        NVARCHAR(20)
);

CREATE TABLE stg.Competitors (
    Competitor      NVARCHAR(80),
    MarketSharePct  NVARCHAR(20),
    PricingIndex    NVARCHAR(20),
    Positioning     NVARCHAR(80),
    Strength        NVARCHAR(120),
    Weakness        NVARCHAR(120)
);
GO

/* ---------------------------------------------------------------------
   2. TYPED MODEL
   --------------------------------------------------------------------- */
DROP TABLE IF EXISTS dbo.Competitors;
DROP TABLE IF EXISTS dbo.Market;
DROP TABLE IF EXISTS dbo.BudgetRevenue;
DROP TABLE IF EXISTS dbo.Opex;
DROP TABLE IF EXISTS dbo.ContractCosts;
DROP TABLE IF EXISTS dbo.Invoices;
DROP TABLE IF EXISTS dbo.Contracts;
DROP TABLE IF EXISTS dbo.Clients;
GO

CREATE TABLE dbo.Clients (
    ClientID         CHAR(4)       NOT NULL PRIMARY KEY,
    ClientName       NVARCHAR(120) NOT NULL,
    Industry         NVARCHAR(60)  NOT NULL,
    Segment          NVARCHAR(30)  NOT NULL,
    Region           NVARCHAR(40)  NOT NULL,
    AcquisitionYear  INT           NULL,
    CreditTermsDays  INT           NOT NULL,
    AccountManager   NVARCHAR(60)  NULL
);

CREATE TABLE dbo.Contracts (
    ContractID         CHAR(5)        NOT NULL PRIMARY KEY,
    ClientID           CHAR(4)        NOT NULL REFERENCES dbo.Clients(ClientID),
    ServiceLine        NVARCHAR(60)   NOT NULL,
    BillingModel       NVARCHAR(40)   NOT NULL,
    StartDate          DATE           NOT NULL,
    EndDate            DATE           NOT NULL,
    ContractValue      DECIMAL(18,2)  NOT NULL,
    DiscountPct        DECIMAL(6,4)   NOT NULL,
    NetValue           DECIMAL(18,2)  NOT NULL,
    DurationMonths     INT            NOT NULL,
    Status             NVARCHAR(30)   NOT NULL,
    DeliveryLead       NVARCHAR(60)   NULL,
    ClientSatisfaction DECIMAL(3,1)   NULL,
    IsValid            BIT            NOT NULL DEFAULT (1)
);

CREATE TABLE dbo.Invoices (
    InvoiceID         CHAR(6)        NOT NULL PRIMARY KEY,
    ContractID        CHAR(5)        NOT NULL REFERENCES dbo.Contracts(ContractID),
    ClientID          CHAR(4)        NOT NULL REFERENCES dbo.Clients(ClientID),
    InvoiceDate       DATE           NOT NULL,
    Amount            DECIMAL(18,2)  NOT NULL,
    Status            NVARCHAR(20)   NOT NULL,
    PaidDate          DATE           NULL,
    PaymentTermsDays  INT            NOT NULL
);

CREATE TABLE dbo.ContractCosts (
    CostID           INT IDENTITY(1,1) PRIMARY KEY,
    ContractID       CHAR(5)        NOT NULL REFERENCES dbo.Contracts(ContractID),
    MonthDate        DATE           NOT NULL,
    DirectLabor      DECIMAL(18,2)  NOT NULL,
    Subcontractor    DECIMAL(18,2)  NOT NULL,
    Expenses         DECIMAL(18,2)  NOT NULL,
    TotalDirectCost  DECIMAL(18,2)  NOT NULL,
    CostOutlier      BIT            NOT NULL DEFAULT (0)
);

CREATE TABLE dbo.Opex (
    OpexID    INT IDENTITY(1,1) PRIMARY KEY,
    MonthDate DATE          NOT NULL,
    Category  NVARCHAR(60)  NOT NULL,
    Actual    DECIMAL(18,2) NOT NULL,
    Budget    DECIMAL(18,2) NOT NULL
);

CREATE TABLE dbo.BudgetRevenue (
    MonthDate      DATE          NOT NULL PRIMARY KEY,
    BudgetRevenue  DECIMAL(18,2) NOT NULL
);

CREATE TABLE dbo.Market (
    ServiceLine     NVARCHAR(60)   NOT NULL PRIMARY KEY,
    MarketSize2025  DECIMAL(18,2)  NOT NULL,
    GrowthPct       DECIMAL(6,4)   NOT NULL,
    OurRevenue2025  DECIMAL(18,2)  NOT NULL,
    SharePct        DECIMAL(6,2)   NOT NULL
);

CREATE TABLE dbo.Competitors (
    Competitor      NVARCHAR(80)   NOT NULL PRIMARY KEY,
    MarketSharePct  DECIMAL(6,2)   NOT NULL,
    PricingIndex    DECIMAL(6,2)   NOT NULL,
    Positioning     NVARCHAR(80)   NULL,
    Strength        NVARCHAR(120)  NULL,
    Weakness        NVARCHAR(120)  NULL
);

CREATE INDEX IX_Invoices_Contract ON dbo.Invoices(ContractID);
CREATE INDEX IX_Invoices_Dates    ON dbo.Invoices(InvoiceDate, PaidDate);
CREATE INDEX IX_Costs_Contract    ON dbo.ContractCosts(ContractID);
CREATE INDEX IX_Costs_Month       ON dbo.ContractCosts(MonthDate);
GO

/* ---------------------------------------------------------------------
   3. REPORTING VIEWS
   --------------------------------------------------------------------- */

-- Invoice facts with payment behaviour
CREATE OR ALTER VIEW rpt.vw_InvoiceFacts AS
SELECT
    i.InvoiceID, i.ContractID, i.ClientID, i.InvoiceDate, i.Amount, i.Status,
    i.PaidDate, i.PaymentTermsDays,
    CAST(CASE WHEN i.Status = 'Paid' AND i.PaidDate IS NOT NULL THEN 1 ELSE 0 END AS BIT) AS IsPaid,
    DATEDIFF(DAY, i.InvoiceDate, i.PaidDate)                          AS DaysToPay,
    DATEADD(DAY, i.PaymentTermsDays, i.InvoiceDate)                   AS DueDate,
    CASE WHEN i.Status <> 'Paid'
         THEN DATEDIFF(DAY, DATEADD(DAY, i.PaymentTermsDays, i.InvoiceDate), '2025-12-31')
         ELSE 0 END                                                   AS OverdueDays
FROM dbo.Invoices i;
GO

-- Contract profitability (revenue vs direct cost, full contract life)
CREATE OR ALTER VIEW rpt.vw_ContractPnL AS
WITH rev AS (
    SELECT ContractID, SUM(Amount) AS Revenue
    FROM dbo.Invoices
    WHERE Amount >= 0
    GROUP BY ContractID
),
cost AS (
    SELECT ContractID, SUM(TotalDirectCost) AS DirectCost
    FROM dbo.ContractCosts
    WHERE CostOutlier = 0
    GROUP BY ContractID
)
SELECT
    c.ContractID, c.ClientID, cl.ClientName, c.ServiceLine, cl.Segment, cl.Region, cl.Industry,
    c.BillingModel, c.Status, c.StartDate, c.EndDate, c.NetValue,
    ISNULL(r.Revenue, 0)                                              AS Revenue,
    ISNULL(k.DirectCost, 0)                                           AS DirectCost,
    ISNULL(r.Revenue, 0) - ISNULL(k.DirectCost, 0)                    AS GrossProfit,
    CASE WHEN ISNULL(r.Revenue,0) > 0
         THEN (ISNULL(r.Revenue,0) - ISNULL(k.DirectCost,0)) / r.Revenue END AS Margin,
    CASE WHEN ISNULL(k.DirectCost,0) > 0
         THEN (ISNULL(r.Revenue,0) - ISNULL(k.DirectCost,0)) / k.DirectCost END AS ContractROI,
    RANK() OVER (ORDER BY ISNULL(r.Revenue,0) - ISNULL(k.DirectCost,0) DESC) AS ProfitRank
FROM dbo.Contracts c
JOIN dbo.Clients cl ON cl.ClientID = c.ClientID
LEFT JOIN rev  r ON r.ContractID = c.ContractID
LEFT JOIN cost k ON k.ContractID = c.ContractID
WHERE c.IsValid = 1;
GO

-- Client profitability
CREATE OR ALTER VIEW rpt.vw_ClientPnL AS
WITH base AS (
    SELECT ClientID, COUNT(*) AS Contracts, SUM(Revenue) AS Revenue,
           SUM(DirectCost) AS DirectCost, SUM(GrossProfit) AS GrossProfit
    FROM rpt.vw_ContractPnL
    GROUP BY ClientID
),
ar AS (
    SELECT ClientID, SUM(Amount) AS AROutstanding
    FROM rpt.vw_InvoiceFacts
    WHERE InvoiceDate <= '2025-12-31'
      AND Status <> 'WrittenOff'
      AND (PaidDate IS NULL OR PaidDate > '2025-12-31')
    GROUP BY ClientID
)
SELECT
    b.ClientID, cl.ClientName, cl.Industry, cl.Segment, cl.Region,
    b.Contracts, b.Revenue, b.DirectCost, b.GrossProfit,
    CASE WHEN b.Revenue > 0 THEN b.GrossProfit / b.Revenue END      AS Margin,
    ISNULL(a.AROutstanding, 0)                                      AS AROutstanding,
    b.Revenue / SUM(b.Revenue) OVER ()                              AS RevenueShare,
    SUM(b.Revenue) OVER (ORDER BY b.Revenue DESC
                         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
        / SUM(b.Revenue) OVER ()                                    AS CumulativeShare,
    RANK() OVER (ORDER BY b.Revenue DESC)                           AS RevenueRank
FROM base b
JOIN dbo.Clients cl ON cl.ClientID = b.ClientID
LEFT JOIN ar a ON a.ClientID = b.ClientID;
GO

-- Monthly P&L
CREATE OR ALTER VIEW rpt.vw_MonthlyPnL AS
WITH months AS (
    SELECT MonthDate FROM dbo.Opex
    UNION SELECT MonthDate FROM dbo.BudgetRevenue
),
rev AS (
    SELECT DATEFROMPARTS(YEAR(InvoiceDate), MONTH(InvoiceDate), 1) AS MonthDate,
           SUM(Amount) AS Revenue,
           SUM(CASE WHEN Status = 'WrittenOff' THEN Amount ELSE 0 END) AS BadDebt
    FROM dbo.Invoices WHERE Amount >= 0
    GROUP BY DATEFROMPARTS(YEAR(InvoiceDate), MONTH(InvoiceDate), 1)
),
dc AS (
    SELECT MonthDate, SUM(TotalDirectCost) AS DirectCost
    FROM dbo.ContractCosts WHERE CostOutlier = 0
    GROUP BY MonthDate
),
op AS (
    SELECT MonthDate, SUM(Actual) AS OpEx
    FROM dbo.Opex GROUP BY MonthDate
)
SELECT
    m.MonthDate,
    ISNULL(r.Revenue,0)                                             AS Revenue,
    ISNULL(d.DirectCost,0)                                          AS DirectCost,
    ISNULL(r.Revenue,0) - ISNULL(d.DirectCost,0)                     AS GrossProfit,
    ISNULL(o.OpEx,0)                                                AS OpEx,
    ISNULL(r.BadDebt,0)                                             AS BadDebt,
    ISNULL(r.Revenue,0) - ISNULL(d.DirectCost,0)
        - ISNULL(o.OpEx,0) - ISNULL(r.BadDebt,0)                    AS EBITDA,
    CASE WHEN ISNULL(r.Revenue,0) > 0
         THEN (ISNULL(r.Revenue,0) - ISNULL(d.DirectCost,0)) / r.Revenue END AS GrossMargin,
    CASE WHEN ISNULL(r.Revenue,0) > 0
         THEN (ISNULL(r.Revenue,0) - ISNULL(d.DirectCost,0)
               - ISNULL(o.OpEx,0) - ISNULL(r.BadDebt,0)) / r.Revenue END AS EBITDAMargin
FROM months m
LEFT JOIN rev r ON r.MonthDate = m.MonthDate
LEFT JOIN dc  d ON d.MonthDate = m.MonthDate
LEFT JOIN op  o ON o.MonthDate = m.MonthDate;
GO

-- Cash flow
CREATE OR ALTER VIEW rpt.vw_CashFlow AS
WITH months AS (SELECT DISTINCT MonthDate FROM dbo.Opex),
coll AS (
    SELECT DATEFROMPARTS(YEAR(PaidDate), MONTH(PaidDate), 1) AS MonthDate, SUM(Amount) AS Collections
    FROM dbo.Invoices
    WHERE Status = 'Paid' AND PaidDate IS NOT NULL AND Amount >= 0
    GROUP BY DATEFROMPARTS(YEAR(PaidDate), MONTH(PaidDate), 1)
),
base AS (
    SELECT m.MonthDate,
           ISNULL(c.Collections,0)                                  AS Collections,
           ISNULL(p.DirectCost,0)                                   AS DirectCostPaid,
           ISNULL(p.OpEx,0)                                         AS OpExPaid,
           ISNULL(c.Collections,0) - ISNULL(p.DirectCost,0)
               - ISNULL(p.OpEx,0)                                   AS NetCashFlow
    FROM months m
    LEFT JOIN coll c ON c.MonthDate = m.MonthDate
    LEFT JOIN rpt.vw_MonthlyPnL p ON p.MonthDate = m.MonthDate
)
SELECT
    MonthDate, Collections, DirectCostPaid, OpExPaid, NetCashFlow,
    650000000
      + SUM(NetCashFlow) OVER (ORDER BY MonthDate
                               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS CashBalance
FROM base;
GO

-- Budget vs actual (revenue + opex)
CREATE OR ALTER VIEW rpt.vw_BudgetVariance AS
SELECT
    p.MonthDate,
    p.Revenue                                                       AS ActualRevenue,
    ISNULL(b.BudgetRevenue,0)                                       AS BudgetRevenue,
    p.Revenue - ISNULL(b.BudgetRevenue,0)                           AS RevenueVariance,
    CASE WHEN ISNULL(b.BudgetRevenue,0) > 0
         THEN (p.Revenue - b.BudgetRevenue) / b.BudgetRevenue END    AS RevenueVariancePct,
    p.OpEx                                                          AS ActualOpEx,
    (SELECT SUM(Budget) FROM dbo.Opex o WHERE o.MonthDate = p.MonthDate) AS BudgetOpEx
FROM rpt.vw_MonthlyPnL p
LEFT JOIN dbo.BudgetRevenue b ON b.MonthDate = p.MonthDate;
GO
