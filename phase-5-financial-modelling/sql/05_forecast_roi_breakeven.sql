/* =====================================================================
   05_forecast_roi_breakeven.sql
   Driver-based 2026 forecast (base / best / worst), break-even, investment
   ROI/NPV/IRR, market share, competitor benchmark and recommendation flags.
   Steps 21-34.
   ===================================================================== */
USE MeridianFinance;
GO

/* =====================================================================
   STEP 21 — Forecast drivers from the trailing periods
   ===================================================================== */
SELECT
    (SELECT AVG(Revenue) FROM (SELECT TOP (3) Revenue FROM rpt.vw_MonthlyPnL ORDER BY MonthDate DESC) x) AS Last3Revenue,
    (SELECT SUM(DirectCost) / NULLIF(SUM(Revenue),0) FROM rpt.vw_MonthlyPnL WHERE MonthDate > '2025-06-30') AS DirectCostRatio,
    (SELECT SUM(BadDebt) / NULLIF(SUM(Revenue),0) FROM rpt.vw_MonthlyPnL WHERE MonthDate > '2025-06-30') AS BadDebtRate,
    (SELECT OpEx FROM rpt.vw_MonthlyPnL WHERE MonthDate = '2025-12-01') AS LastOpEx,
    (SELECT TOP (1) CashBalance FROM rpt.vw_CashFlow WHERE MonthDate = '2025-12-01' ORDER BY MonthDate DESC) AS StartCash;
GO

/* =====================================================================
   STEP 22 — 2025 seasonality index (month revenue / annual average)
   ===================================================================== */
WITH y AS (
    SELECT MonthDate, Revenue,
           AVG(Revenue) OVER () AS AvgRevenue,
           MONTH(MonthDate) AS MonthNum
    FROM rpt.vw_MonthlyPnL
    WHERE YEAR(MonthDate) = 2025
)
SELECT MonthNum, Revenue, CAST(Revenue / NULLIF(AvgRevenue,0) AS decimal(6,4)) AS SeasonIndex
FROM y
ORDER BY MonthNum;
GO

/* =====================================================================
   STEP 23-25 — 2026 forecast for Base / Best / Worst scenarios
   ===================================================================== */
WITH drivers AS (
    SELECT
        (SELECT AVG(CAST(Revenue AS float)) FROM (SELECT TOP (3) Revenue FROM rpt.vw_MonthlyPnL ORDER BY MonthDate DESC) x) AS BaseRevenue,
        (SELECT SUM(CAST(DirectCost AS float)) / NULLIF(SUM(CAST(Revenue AS float)),0)
         FROM rpt.vw_MonthlyPnL WHERE MonthDate > '2025-06-30') AS DCRatio,
        (SELECT SUM(CAST(BadDebt AS float)) / NULLIF(SUM(CAST(Revenue AS float)),0)
         FROM rpt.vw_MonthlyPnL WHERE MonthDate > '2025-06-30') AS BadRate,
        (SELECT OpEx FROM rpt.vw_MonthlyPnL WHERE MonthDate = '2025-12-01') AS LastOpEx,
        (SELECT TOP (1) CashBalance FROM rpt.vw_CashFlow WHERE MonthDate = '2025-12-01' ORDER BY MonthDate DESC) AS StartCash
),
season AS (
    SELECT MONTH(MonthDate) AS MonthNum,
           CAST(Revenue AS float) / NULLIF(AVG(CAST(Revenue AS float)) OVER (),0) AS SeasonIndex
    FROM rpt.vw_MonthlyPnL
    WHERE YEAR(MonthDate) = 2025
),
scenarios AS (
    SELECT 'Base'  AS Scenario, CAST(0.007 AS float) AS Growth, CAST(0.92 AS float) AS CollectionRate
    UNION ALL SELECT 'Best',  0.013, 0.95
    UNION ALL SELECT 'Worst', -0.004, 0.85
),
months AS (
    SELECT v FROM (VALUES (1),(2),(3),(4),(5),(6),(7),(8),(9),(10),(11),(12)) n(v)
),
f AS (
    SELECT
        sc.Scenario, m.v AS MonthNum,
        d.BaseRevenue * POWER(1 + sc.Growth, m.v) * s.SeasonIndex            AS Revenue,
        d.DCRatio, d.BadRate, d.LastOpEx, d.StartCash, sc.CollectionRate
    FROM scenarios sc
    CROSS JOIN months m
    CROSS JOIN drivers d
    LEFT JOIN season s ON s.MonthNum = m.v
)
SELECT
    Scenario,
    DATEFROMPARTS(2026, MonthNum, 1)                                        AS MonthDate,
    CAST(Revenue AS decimal(18,2))                                          AS Revenue,
    CAST(Revenue * DCRatio AS decimal(18,2))                                AS DirectCost,
    CAST(Revenue * (1 - DCRatio) AS decimal(18,2))                          AS GrossProfit,
    CAST(LastOpEx * POWER(CAST(1.004 AS float), MonthNum) AS decimal(18,2))                AS OpEx,
    CAST(Revenue * BadRate AS decimal(18,2))                                AS BadDebt,
    CAST(Revenue * (1 - DCRatio) - LastOpEx * POWER(CAST(1.004 AS float), MonthNum)
         - Revenue * BadRate AS decimal(18,2))                              AS EBITDA,
    CAST(Revenue * CollectionRate AS decimal(18,2))                         AS Collections,
    CAST(Revenue * CollectionRate - Revenue * DCRatio
         - LastOpEx * POWER(CAST(1.004 AS float), MonthNum) AS decimal(18,2))              AS NetCashFlow,
    CAST(StartCash + SUM(Revenue * CollectionRate - Revenue * DCRatio
         - LastOpEx * POWER(CAST(1.004 AS float), MonthNum))
         OVER (PARTITION BY Scenario ORDER BY MonthNum
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS decimal(18,2)) AS CashBalance
FROM f
ORDER BY Scenario, MonthNum;
GO

/* =====================================================================
   STEP 26 — Scenario summary
   ===================================================================== */
WITH drivers AS (
    SELECT
        (SELECT AVG(CAST(Revenue AS float)) FROM (SELECT TOP (3) Revenue FROM rpt.vw_MonthlyPnL ORDER BY MonthDate DESC) x) AS BaseRevenue,
        (SELECT SUM(CAST(DirectCost AS float)) / NULLIF(SUM(CAST(Revenue AS float)),0) FROM rpt.vw_MonthlyPnL WHERE MonthDate > '2025-06-30') AS DCRatio,
        (SELECT SUM(CAST(BadDebt AS float)) / NULLIF(SUM(CAST(Revenue AS float)),0) FROM rpt.vw_MonthlyPnL WHERE MonthDate > '2025-06-30') AS BadRate,
        (SELECT OpEx FROM rpt.vw_MonthlyPnL WHERE MonthDate = '2025-12-01') AS LastOpEx
),
season AS (
    SELECT MONTH(MonthDate) AS MonthNum, CAST(Revenue AS float) / NULLIF(AVG(CAST(Revenue AS float)) OVER (),0) AS SeasonIndex
    FROM rpt.vw_MonthlyPnL WHERE YEAR(MonthDate) = 2025
),
scenarios AS (
    SELECT 'Base' AS Scenario, CAST(0.007 AS float) AS Growth, CAST(0.92 AS float) AS CollectionRate
    UNION ALL SELECT 'Best',  0.013, 0.95
    UNION ALL SELECT 'Worst', -0.004, 0.85
),
months AS (SELECT v FROM (VALUES (1),(2),(3),(4),(5),(6),(7),(8),(9),(10),(11),(12)) n(v)),
f AS (
    SELECT sc.Scenario,
           d.BaseRevenue * POWER(1 + sc.Growth, m.v) * s.SeasonIndex AS Revenue,
           d.DCRatio, d.BadRate, d.LastOpEx, sc.CollectionRate, m.v
    FROM scenarios sc CROSS JOIN months m CROSS JOIN drivers d
    LEFT JOIN season s ON s.MonthNum = m.v
)
SELECT
    Scenario,
    CAST(SUM(Revenue) AS decimal(18,2))                                   AS Revenue2026,
    CAST(SUM(Revenue * (1 - DCRatio)) AS decimal(18,2))                   AS GrossProfit2026,
    CAST(SUM(Revenue * (1 - DCRatio) - LastOpEx * POWER(CAST(1.004 AS float), v)
             - Revenue * BadRate) AS decimal(18,2))                       AS EBITDA2026,
    CAST(SUM(Revenue * CollectionRate - Revenue * DCRatio
             - LastOpEx * POWER(CAST(1.004 AS float), v)) AS decimal(18,2))              AS NetCashFlow2026
FROM f
GROUP BY Scenario
ORDER BY Scenario DESC;
GO

/* =====================================================================
   STEP 27 — Break-even analysis
   ===================================================================== */
WITH ttm AS (
    SELECT SUM(CAST(Revenue AS float)) AS Revenue, SUM(CAST(GrossProfit AS float)) AS GrossProfit,
           SUM(CAST(OpEx AS float)) AS OpEx, SUM(CAST(BadDebt AS float)) AS BadDebt
    FROM rpt.vw_MonthlyPnL WHERE MonthDate > '2024-12-31'
)
SELECT
    OpEx + BadDebt                                              AS AnnualFixedCosts,
    CAST(GrossProfit / NULLIF(Revenue,0) AS decimal(6,4))       AS GrossMargin,
    CAST((OpEx + BadDebt) / NULLIF(GrossProfit / NULLIF(Revenue,0),0) AS decimal(18,2)) AS BreakEvenRevenueAnnual,
    CAST((OpEx + BadDebt) / NULLIF(GrossProfit / NULLIF(Revenue,0),0) / 12 AS decimal(18,2)) AS BreakEvenRevenueMonthly,
    Revenue                                                     AS ActualRevenueTTM,
    CAST((Revenue - (OpEx + BadDebt) / NULLIF(GrossProfit / NULLIF(Revenue,0),0))
         / NULLIF(Revenue,0) AS decimal(6,4))                   AS MarginOfSafety
FROM ttm;
GO

/* =====================================================================
   STEP 28 — Investment ROI and payback
   ===================================================================== */
WITH p AS (
    SELECT CAST(120000000 AS decimal(18,2)) AS Investment,
           CAST(180000000 AS decimal(18,2)) AS IncrementalRevenue,
           CAST(0.42 AS decimal(6,4))       AS IncrementalGM
)
SELECT
    Investment,
    IncrementalRevenue,
    CAST(IncrementalRevenue * IncrementalGM AS decimal(18,2))                     AS AnnualIncrementalGP,
    CAST(Investment / (IncrementalRevenue * IncrementalGM) * 12 AS decimal(6,2))  AS PaybackMonths,
    CAST((3 * IncrementalRevenue * IncrementalGM - Investment) / Investment AS decimal(6,4)) AS ROI3Year
FROM p;
GO

/* =====================================================================
   STEP 29 — NPV at 18% over three years
   ===================================================================== */
WITH p AS (
    SELECT CAST(120000000 AS decimal(18,2)) AS Investment,
           CAST(180000000 AS decimal(18,2)) * 0.42 AS AnnualGP
)
SELECT
    Investment, AnnualGP,
    CAST(-1 * Investment
         + AnnualGP / POWER(CAST(1.18 AS float), 1)
         + AnnualGP / POWER(CAST(1.18 AS float), 2)
         + AnnualGP / POWER(CAST(1.18 AS float), 3) AS decimal(18,2)) AS NPV18,
    CAST(-1 * Investment
         + AnnualGP / POWER(CAST(1.10 AS float), 1)
         + AnnualGP / POWER(CAST(1.10 AS float), 2)
         + AnnualGP / POWER(CAST(1.10 AS float), 3) AS decimal(18,2)) AS NPV10
FROM p;
GO

/* =====================================================================
   STEP 30 — IRR via bisection on the three-year cash-flow stream
   (mirrors the Python pipeline's 0-200% bisection to convergence)
   ===================================================================== */
WITH p AS (
    SELECT CAST(120000000 AS decimal(18,2)) AS Investment,
           CAST(180000000 AS decimal(18,2)) * 0.42 AS AnnualGP
),
iter AS (
    SELECT CAST(0.0 AS float) AS Lo, CAST(2.0 AS float) AS Hi, 1 AS Itr,
           p.Investment, p.AnnualGP
    FROM p
    UNION ALL
    SELECT
        CASE WHEN -Investment
                  + AnnualGP / POWER(1 + (Lo + Hi) / 2, 1)
                  + AnnualGP / POWER(1 + (Lo + Hi) / 2, 2)
                  + AnnualGP / POWER(1 + (Lo + Hi) / 2, 3) > 0
             THEN (Lo + Hi) / 2 ELSE Lo END,
        CASE WHEN -Investment
                  + AnnualGP / POWER(1 + (Lo + Hi) / 2, 1)
                  + AnnualGP / POWER(1 + (Lo + Hi) / 2, 2)
                  + AnnualGP / POWER(1 + (Lo + Hi) / 2, 3) > 0
             THEN Hi ELSE (Lo + Hi) / 2 END,
        Itr + 1, Investment, AnnualGP
    FROM iter
    WHERE Itr < 60
)
SELECT CAST((Lo + Hi) / 2 AS decimal(10,10)) AS IRR
FROM iter
WHERE Itr = 60
OPTION (MAXRECURSION 0);
GO

/* =====================================================================
   STEP 31 — Market share by service line
   ===================================================================== */
SELECT ServiceLine, MarketSize2025, GrowthPct, OurRevenue2025, SharePct
FROM dbo.Market
ORDER BY OurRevenue2025 DESC;
GO

/* =====================================================================
   STEP 32 — Overall market share and concentration (HHI)
   ===================================================================== */
WITH ours AS (
    SELECT SUM(OurRevenue2025) AS OurRevenue, SUM(MarketSize2025) AS TAM
    FROM dbo.Market
),
comp AS (
    SELECT Competitor, CAST(MarketSharePct AS float) AS MarketSharePct FROM dbo.Competitors
    UNION ALL
    SELECT 'Meridian Advisory Partners', CAST(OurRevenue AS float) / CAST(TAM AS float) * 100 FROM ours
)
SELECT
    (SELECT TAM FROM ours)                                      AS TAM,
    (SELECT OurRevenue FROM ours)                               AS OurRevenue2025,
    CAST((SELECT CAST(OurRevenue AS float) / CAST(TAM AS float) * 100 FROM ours) AS decimal(18,10)) AS OverallSharePct,
    CAST(SUM(POWER(MarketSharePct, 2)) AS decimal(18,10))        AS HHI,
    CAST(AVG(MarketSharePct) AS decimal(18,10))                  AS AvgSharePct,
    CAST((SELECT SUM(CAST(MarketSize2025 AS float) * CAST(GrowthPct AS float))
                 / NULLIF(SUM(CAST(MarketSize2025 AS float)), 0)
          FROM dbo.Market) AS decimal(18,10))                    AS WeightedMarketGrowth
FROM comp;
GO

/* =====================================================================
   STEP 33 — Competitor benchmark with our position
   ===================================================================== */
WITH ours AS (
    SELECT CAST(SUM(OurRevenue2025) AS float) / CAST(SUM(MarketSize2025) AS float) * 100 AS Share FROM dbo.Market
),
all_players AS (
    SELECT Competitor, CAST(MarketSharePct AS float) AS MarketSharePct, PricingIndex, Positioning, Strength, Weakness
    FROM dbo.Competitors
    UNION ALL
    SELECT 'Meridian Advisory Partners', Share, 100, 'Boutique advisory',
           'Data & analytics, sector depth', 'Scale' FROM ours
)
SELECT RANK() OVER (ORDER BY MarketSharePct DESC) AS Rank,
       Competitor, MarketSharePct, PricingIndex, Positioning, Strength, Weakness
FROM all_players
ORDER BY MarketSharePct DESC;
GO

/* =====================================================================
   STEP 34 — Recommendation flags for the executive memo
   ===================================================================== */
SELECT 'Low-margin contracts' AS Flag, COUNT(*) AS Items,
       'Reprice or exit contracts below 15% margin' AS Action
FROM rpt.vw_ContractPnL WHERE Margin < 0.15
UNION ALL
SELECT 'Loss-making contracts', COUNT(*), 'Escalate to delivery leads for recovery plan'
FROM rpt.vw_ContractPnL WHERE GrossProfit < 0
UNION ALL
SELECT 'Overdue AR > 90 days', COUNT(*), 'Collections sprint and credit-terms review'
FROM dbo.Invoices
WHERE InvoiceDate <= '2025-12-31' AND Status <> 'WrittenOff'
  AND (PaidDate IS NULL OR PaidDate > '2025-12-31')
  AND DATEDIFF(DAY, DATEADD(DAY, PaymentTermsDays, InvoiceDate), '2025-12-31') > 90
UNION ALL
SELECT 'Clients representing 80% of revenue', MIN(RevenueRank), 'Account-plan for key clients; reduce concentration'
FROM rpt.vw_ClientPnL WHERE CumulativeShare >= 0.80;
GO
