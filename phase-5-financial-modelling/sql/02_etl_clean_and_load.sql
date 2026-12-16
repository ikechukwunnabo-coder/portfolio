/* =====================================================================
   02_etl_clean_and_load.sql
   Clean the staging data with explicit, documented rules and load the
   typed model. Every rule mirrors phase-5/analysis/finance_pipeline.py.
   ===================================================================== */
USE MeridianFinance;
GO
SET NOCOUNT ON;

BEGIN TRANSACTION;

/* FK-safe clear */
DELETE FROM dbo.ContractCosts;
DELETE FROM dbo.Invoices;
DELETE FROM dbo.Contracts;
DELETE FROM dbo.Clients;
DELETE FROM dbo.Opex;
DELETE FROM dbo.BudgetRevenue;
DELETE FROM dbo.Market;
DELETE FROM dbo.Competitors;

/* ---------------------------------------------------------------------
   1. CLIENTS — normalise industry labels, cast types
   --------------------------------------------------------------------- */
INSERT dbo.Clients (ClientID, ClientName, Industry, Segment, Region,
                    AcquisitionYear, CreditTermsDays, AccountManager)
SELECT
    LTRIM(RTRIM(ClientID)),
    LTRIM(RTRIM(ClientName)),
    CASE
        WHEN UPPER(Industry) LIKE '%FINANCIAL%' THEN 'Financial Services'
        WHEN UPPER(Industry) LIKE '%ENERGY%'    THEN 'Energy'
        WHEN UPPER(Industry) LIKE '%HEALTH%'    THEN 'Healthcare'
        WHEN UPPER(Industry) LIKE '%RETAIL%'    THEN 'Retail'
        WHEN UPPER(Industry) LIKE '%TECH%'      THEN 'Technology'
        WHEN UPPER(Industry) LIKE '%PUBLIC%'    THEN 'Public Sector'
        ELSE LTRIM(RTRIM(Industry))
    END,
    LTRIM(RTRIM(Segment)),
    LTRIM(RTRIM(Region)),
    TRY_CONVERT(int, AcquisitionYear),
    TRY_CONVERT(int, CreditTermsDays),
    LTRIM(RTRIM(AccountManager))
FROM stg.Clients
WHERE NULLIF(LTRIM(RTRIM(ClientID)), '') IS NOT NULL;

/* ---------------------------------------------------------------------
   2. CONTRACTS — parse dates, compute net value & duration, keep zero-value
      contracts but mark them invalid for profitability
   --------------------------------------------------------------------- */
INSERT dbo.Contracts (ContractID, ClientID, ServiceLine, BillingModel,
                      StartDate, EndDate, ContractValue, DiscountPct, NetValue,
                      DurationMonths, Status, DeliveryLead, ClientSatisfaction, IsValid)
SELECT
    LTRIM(RTRIM(ContractID)),
    LTRIM(RTRIM(ClientID)),
    LTRIM(RTRIM(ServiceLine)),
    LTRIM(RTRIM(BillingModel)),
    s.StartDate,
    s.EndDate,
    ISNULL(s.ContractValue, 0),
    ISNULL(s.DiscountPct, 0),
    CAST(ISNULL(s.ContractValue,0) * (1 - ISNULL(s.DiscountPct,0)) AS decimal(18,2)),
    CASE WHEN DATEDIFF(MONTH, s.StartDate, s.EndDate) + 1 < 1 THEN 1
         ELSE DATEDIFF(MONTH, s.StartDate, s.EndDate) + 1 END,
    LTRIM(RTRIM(Status)),
    LTRIM(RTRIM(DeliveryLead)),
    TRY_CONVERT(decimal(3,1), ClientSatisfaction),
    CASE WHEN ISNULL(s.ContractValue,0) > 0 THEN 1 ELSE 0 END
FROM stg.Contracts
CROSS APPLY (
    SELECT
        dbo.fn_ParseDayFirstMixed(StartDate) AS StartDate,
        dbo.fn_ParseDayFirstMixed(EndDate)   AS EndDate,
        TRY_CONVERT(decimal(18,2), ContractValue) AS ContractValue,
        TRY_CONVERT(decimal(6,4), DiscountPct)    AS DiscountPct
) s
WHERE s.StartDate IS NOT NULL
  AND s.EndDate IS NOT NULL;

/* ---------------------------------------------------------------------
   3. INVOICES — parse mixed dates, remove negative/credit-note errors,
      de-duplicate on (ContractID, InvoiceDate, Amount, Status)
   --------------------------------------------------------------------- */
WITH parsed AS (
    SELECT
        LTRIM(RTRIM(InvoiceID))  AS InvoiceID,
        LTRIM(RTRIM(ContractID)) AS ContractID,
        LTRIM(RTRIM(ClientID))   AS ClientID,
        dbo.fn_ParseDayFirstMixed(InvoiceDate) AS InvoiceDate,
        TRY_CONVERT(decimal(18,2), Amount)     AS Amount,
        LTRIM(RTRIM(Status))                   AS Status,
        dbo.fn_ParseDayFirstMixed(PaidDate)    AS PaidDate,
        TRY_CONVERT(int, PaymentTermsDays)            AS PaymentTermsDays
    FROM stg.Invoices
),
dedup AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY ContractID, InvoiceDate, Amount, Status
                              ORDER BY InvoiceID) AS rn
    FROM parsed
)
INSERT dbo.Invoices (InvoiceID, ContractID, ClientID, InvoiceDate, Amount, Status, PaidDate, PaymentTermsDays)
SELECT InvoiceID, ContractID, ClientID, InvoiceDate, Amount, Status, PaidDate, PaymentTermsDays
FROM dedup
WHERE rn = 1
  AND Amount >= 0
  AND InvoiceDate IS NOT NULL
  AND ContractID IN (SELECT ContractID FROM dbo.Contracts)
  AND ClientID   IN (SELECT ClientID   FROM dbo.Clients);

/* ---------------------------------------------------------------------
   4. CONTRACT COSTS — parse month, flag statistical outliers
      Rule: TotalDirectCost > 4 × (NetValue × 0.60 ÷ DurationMonths)
   --------------------------------------------------------------------- */
WITH parsed AS (
    SELECT
        LTRIM(RTRIM(ContractID)) AS ContractID,
        TRY_CONVERT(date, LTRIM(RTRIM(Month)) + '-01', 23) AS MonthDate,
        ISNULL(TRY_CONVERT(decimal(18,2), LTRIM(RTRIM(REPLACE(DirectLabor, CHAR(13), '')))), 0)     AS DirectLabor,
        ISNULL(TRY_CONVERT(decimal(18,2), LTRIM(RTRIM(REPLACE(Subcontractor, CHAR(13), '')))), 0)   AS Subcontractor,
        ISNULL(TRY_CONVERT(decimal(18,2), LTRIM(RTRIM(REPLACE(Expenses, CHAR(13), '')))), 0)        AS Expenses,
        ISNULL(TRY_CONVERT(decimal(18,2), LTRIM(RTRIM(REPLACE(TotalDirectCost, CHAR(13), '')))), 0) AS TotalDirectCost
    FROM stg.ContractCosts
)
INSERT dbo.ContractCosts (ContractID, MonthDate, DirectLabor, Subcontractor,
                          Expenses, TotalDirectCost, CostOutlier)
SELECT
    p.ContractID, p.MonthDate, p.DirectLabor, p.Subcontractor, p.Expenses, p.TotalDirectCost,
    CASE WHEN p.TotalDirectCost > 4 * (c.NetValue * 0.60 / NULLIF(c.DurationMonths,0))
         THEN 1 ELSE 0 END
FROM parsed p
JOIN dbo.Contracts c ON c.ContractID = p.ContractID
WHERE p.MonthDate IS NOT NULL;

/* ---------------------------------------------------------------------
   5. OPEX
   --------------------------------------------------------------------- */
INSERT dbo.Opex (MonthDate, Category, Actual, Budget)
SELECT
    TRY_CONVERT(date, LTRIM(RTRIM(Month)) + '-01', 23),
    LTRIM(RTRIM(Category)),
    TRY_CONVERT(decimal(18,2), Actual),
    TRY_CONVERT(decimal(18,2), Budget)
FROM stg.Opex
WHERE TRY_CONVERT(date, LTRIM(RTRIM(Month)) + '-01', 23) IS NOT NULL;

/* ---------------------------------------------------------------------
   6. BUDGET REVENUE
   --------------------------------------------------------------------- */
INSERT dbo.BudgetRevenue (MonthDate, BudgetRevenue)
SELECT
    TRY_CONVERT(date, LTRIM(RTRIM(Month)) + '-01', 23),
    TRY_CONVERT(decimal(18,2), BudgetRevenue)
FROM stg.BudgetRevenue
WHERE TRY_CONVERT(date, LTRIM(RTRIM(Month)) + '-01', 23) IS NOT NULL;

/* ---------------------------------------------------------------------
   7. MARKET — load TAM & growth, then recompute our 2025 revenue/share
   --------------------------------------------------------------------- */
INSERT dbo.Market (ServiceLine, MarketSize2025, GrowthPct, OurRevenue2025, SharePct)
SELECT
    LTRIM(RTRIM(ServiceLine)),
    TRY_CONVERT(decimal(18,2), MarketSize2025),
    TRY_CONVERT(decimal(6,4), GrowthPct),
    0, 0
FROM stg.Market;

WITH our AS (
    SELECT c.ServiceLine, SUM(i.Amount) AS Revenue2025
    FROM dbo.Invoices i
    JOIN dbo.Contracts c ON c.ContractID = i.ContractID
    WHERE YEAR(i.InvoiceDate) = 2025 AND i.Amount >= 0
    GROUP BY c.ServiceLine
)
UPDATE m
SET m.OurRevenue2025 = ISNULL(o.Revenue2025, 0),
    m.SharePct = ISNULL(o.Revenue2025, 0) / m.MarketSize2025 * 100
FROM dbo.Market m
LEFT JOIN our o ON o.ServiceLine = m.ServiceLine;

/* ---------------------------------------------------------------------
   8. COMPETITORS
   --------------------------------------------------------------------- */
INSERT dbo.Competitors (Competitor, MarketSharePct, PricingIndex, Positioning, Strength, Weakness)
SELECT
    LTRIM(RTRIM(Competitor)),
    TRY_CONVERT(decimal(6,2), MarketSharePct),
    TRY_CONVERT(decimal(6,2), PricingIndex),
    LTRIM(RTRIM(Positioning)),
    LTRIM(RTRIM(Strength)),
    LTRIM(RTRIM(Weakness))
FROM stg.Competitors;

COMMIT TRANSACTION;
GO

/* Quick post-load counts */
SELECT 'Clients' AS T, COUNT(*) AS Rows FROM dbo.Clients
UNION ALL SELECT 'Contracts',     COUNT(*) FROM dbo.Contracts
UNION ALL SELECT 'Invoices',      COUNT(*) FROM dbo.Invoices
UNION ALL SELECT 'ContractCosts', COUNT(*) FROM dbo.ContractCosts
UNION ALL SELECT 'Opex',          COUNT(*) FROM dbo.Opex;
GO
