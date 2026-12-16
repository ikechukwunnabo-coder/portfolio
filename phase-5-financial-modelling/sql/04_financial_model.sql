/* =====================================================================
   04_financial_model.sql
   The financial model: revenue, margins, cash flow, contract and client
   profitability, budget variance and a KPI scorecard. Steps 1-20.
   ===================================================================== */
USE MeridianFinance;
GO

/* =====================================================================
   STEP 1 — Monthly billings and collections
   ===================================================================== */
SELECT
    DATEFROMPARTS(YEAR(InvoiceDate), MONTH(InvoiceDate), 1) AS MonthDate,
    SUM(Amount)                                             AS Billings,
    SUM(CASE WHEN Status = 'WrittenOff' THEN Amount ELSE 0 END) AS BadDebt
FROM dbo.Invoices
WHERE Amount >= 0
GROUP BY DATEFROMPARTS(YEAR(InvoiceDate), MONTH(InvoiceDate), 1)
ORDER BY MonthDate;
GO

/* =====================================================================
   STEP 2 — Monthly P&L (from view)
   ===================================================================== */
SELECT MonthDate, Revenue, DirectCost, GrossProfit, OpEx, BadDebt, EBITDA,
       CAST(GrossMargin AS decimal(6,4))  AS GrossMargin,
       CAST(EBITDAMargin AS decimal(6,4)) AS EBITDAMargin
FROM rpt.vw_MonthlyPnL
ORDER BY MonthDate;
GO

/* =====================================================================
   STEP 3 — Margin trend with month-on-month revenue growth
   ===================================================================== */
WITH x AS (
    SELECT MonthDate, Revenue, GrossProfit, EBITDA, GrossMargin, EBITDAMargin,
           LAG(Revenue) OVER (ORDER BY MonthDate) AS PriorRevenue
    FROM rpt.vw_MonthlyPnL
)
SELECT MonthDate, Revenue,
       CAST(Revenue / NULLIF(PriorRevenue,0) - 1 AS decimal(6,4)) AS RevenueMoM,
       CAST(GrossMargin AS decimal(6,4))  AS GrossMargin,
       CAST(EBITDAMargin AS decimal(6,4)) AS EBITDAMargin
FROM x
ORDER BY MonthDate;
GO

/* =====================================================================
   STEP 4 — Trailing twelve-month KPI snapshot
   ===================================================================== */
WITH ttm AS (
    SELECT * FROM rpt.vw_MonthlyPnL
    WHERE MonthDate > '2024-12-31' AND MonthDate <= '2025-12-31'
)
SELECT
    SUM(Revenue)      AS RevenueTTM,
    SUM(DirectCost)   AS DirectCostTTM,
    SUM(GrossProfit)  AS GrossProfitTTM,
    SUM(OpEx)         AS OpExTTM,
    SUM(BadDebt)      AS BadDebtTTM,
    SUM(EBITDA)       AS EBITDATTM,
    CAST(SUM(GrossProfit) / NULLIF(SUM(Revenue),0) AS decimal(6,4)) AS GrossMarginTTM,
    CAST(SUM(EBITDA)      / NULLIF(SUM(Revenue),0) AS decimal(6,4)) AS EBITDAMarginTTM
FROM ttm;
GO

/* =====================================================================
   STEP 5 — Cash flow and cash balance
   ===================================================================== */
SELECT MonthDate, Collections, DirectCostPaid, OpExPaid, NetCashFlow, CashBalance
FROM rpt.vw_CashFlow
ORDER BY MonthDate;
GO

/* =====================================================================
   STEP 6 — Days sales outstanding (DSO)
   ===================================================================== */
SELECT
    COUNT(*) AS PaidInvoices,
    CAST(AVG(CAST(CASE WHEN DATEDIFF(DAY, InvoiceDate, PaidDate) < 0 THEN 0
                       ELSE DATEDIFF(DAY, InvoiceDate, PaidDate) END AS decimal(10,2))) AS decimal(10,2)) AS DSO
FROM dbo.Invoices
WHERE Status = 'Paid' AND PaidDate IS NOT NULL;
GO

/* =====================================================================
   STEP 7 — AR aging at 2025-12-31
   ===================================================================== */
;WITH open_inv AS (
    SELECT Amount,
           DATEDIFF(DAY, DATEADD(DAY, PaymentTermsDays, InvoiceDate), '2025-12-31') AS OverdueDays
    FROM dbo.Invoices
    WHERE InvoiceDate <= '2025-12-31'
      AND Status <> 'WrittenOff'
      AND (PaidDate IS NULL OR PaidDate > '2025-12-31')
)
SELECT
    CASE WHEN OverdueDays <= 0 THEN 'Current'
         WHEN OverdueDays <= 30 THEN '1-30'
         WHEN OverdueDays <= 60 THEN '31-60'
         WHEN OverdueDays <= 90 THEN '61-90'
         ELSE '90+' END AS Bucket,
    COUNT(*)    AS Invoices,
    SUM(Amount) AS Amount
FROM open_inv
GROUP BY CASE WHEN OverdueDays <= 0 THEN 'Current'
              WHEN OverdueDays <= 30 THEN '1-30'
              WHEN OverdueDays <= 60 THEN '31-60'
              WHEN OverdueDays <= 90 THEN '61-90'
              ELSE '90+' END
ORDER BY MIN(OverdueDays);
GO

/* =====================================================================
   STEP 7b — Receivables days (AR / TTM revenue × 365)
   ===================================================================== */
SELECT
    CAST((SELECT SUM(Amount) FROM dbo.Invoices
          WHERE InvoiceDate <= '2025-12-31'
            AND Status <> 'WrittenOff'
            AND (PaidDate IS NULL OR PaidDate > '2025-12-31')) AS float)
    / (CAST((SELECT SUM(Revenue) FROM rpt.vw_MonthlyPnL
             WHERE MonthDate >= '2025-01-01' AND MonthDate <= '2025-12-31') AS float) / 365.0) AS ARDays;
GO

/* =====================================================================
   STEP 8 — Contract profitability, ranked by gross profit
   ===================================================================== */
SELECT TOP (25) ProfitRank, ContractID, ClientName, ServiceLine, Segment, Region,
       Revenue, DirectCost, GrossProfit, CAST(Margin AS decimal(6,4)) AS Margin,
       CAST(ContractROI AS decimal(6,2)) AS ContractROI
FROM rpt.vw_ContractPnL
ORDER BY ProfitRank;
GO

/* =====================================================================
   STEP 9 — Bottom of the contract book (loss-makers and thin margins)
   ===================================================================== */
SELECT TOP (25) ContractID, ClientName, ServiceLine, BillingModel, Status,
       Revenue, DirectCost, GrossProfit, CAST(Margin AS decimal(6,4)) AS Margin
FROM rpt.vw_ContractPnL
WHERE Revenue > 0
ORDER BY GrossProfit ASC;
GO

/* =====================================================================
   STEP 10 — Low-margin contract summary (< 15%)
   ===================================================================== */
SELECT
    COUNT(*)                                              AS LowMarginContracts,
    SUM(Revenue)                                          AS Revenue,
    SUM(GrossProfit)                                      AS GrossProfit,
    CAST(AVG(Margin) AS decimal(6,4))                     AS AvgMargin,
    SUM(CASE WHEN GrossProfit < 0 THEN 1 ELSE 0 END)      AS LossMakingContracts
FROM rpt.vw_ContractPnL
WHERE Margin < 0.15;
GO

/* =====================================================================
   STEP 10b — Overall average contract margin (all contracts with revenue)
   ===================================================================== */
SELECT
    COUNT(*) AS ContractsWithRevenue,
    AVG(CAST(Revenue - DirectCost AS float) / NULLIF(Revenue, 0)) AS AvgContractMargin
FROM rpt.vw_ContractPnL
WHERE Revenue > 0;
GO

/* =====================================================================
   STEP 11 — Client profitability
   ===================================================================== */
SELECT TOP (25) RevenueRank, ClientID, ClientName, Segment, Region, Contracts,
       Revenue, GrossProfit, CAST(Margin AS decimal(6,4)) AS Margin,
       AROutstanding
FROM rpt.vw_ClientPnL
ORDER BY RevenueRank;
GO

/* =====================================================================
   STEP 12 — Client concentration / Pareto
   ===================================================================== */
SELECT
    (SELECT COUNT(*) FROM rpt.vw_ClientPnL) AS Clients,
    (SELECT MIN(RevenueRank) FROM rpt.vw_ClientPnL WHERE CumulativeShare >= 0.80) AS ClientsTo80Pct,
    CAST((SELECT SUM(Revenue) FROM rpt.vw_ClientPnL
          WHERE RevenueRank <= CEILING(0.2 * (SELECT COUNT(*) FROM rpt.vw_ClientPnL))) AS float)
    / CAST((SELECT SUM(Revenue) FROM rpt.vw_ClientPnL) AS float) AS Top20PctRevenueShare;
GO

/* =====================================================================
   STEP 13 — Service-line profitability
   ===================================================================== */
SELECT ServiceLine, COUNT(*) AS Contracts, SUM(Revenue) AS Revenue,
       SUM(GrossProfit) AS GrossProfit,
       CAST(SUM(GrossProfit) / NULLIF(SUM(Revenue),0) AS decimal(6,4)) AS Margin
FROM rpt.vw_ContractPnL
GROUP BY ServiceLine
ORDER BY Revenue DESC;
GO

/* =====================================================================
   STEP 14 — Segment profitability
   ===================================================================== */
SELECT Segment, COUNT(*) AS Contracts, SUM(Revenue) AS Revenue,
       SUM(GrossProfit) AS GrossProfit,
       CAST(SUM(GrossProfit) / NULLIF(SUM(Revenue),0) AS decimal(6,4)) AS Margin
FROM rpt.vw_ContractPnL
GROUP BY Segment
ORDER BY Revenue DESC;
GO

/* =====================================================================
   STEP 15 — Region profitability
   ===================================================================== */
SELECT Region, COUNT(*) AS Contracts, SUM(Revenue) AS Revenue,
       SUM(GrossProfit) AS GrossProfit,
       CAST(SUM(GrossProfit) / NULLIF(SUM(Revenue),0) AS decimal(6,4)) AS Margin
FROM rpt.vw_ContractPnL
GROUP BY Region
ORDER BY Revenue DESC;
GO

/* =====================================================================
   STEP 16 — Revenue vs budget, with variance
   ===================================================================== */
SELECT MonthDate, ActualRevenue, BudgetRevenue, RevenueVariance,
       CAST(RevenueVariancePct AS decimal(6,4)) AS RevenueVariancePct
FROM rpt.vw_BudgetVariance
ORDER BY MonthDate;
GO

/* =====================================================================
   STEP 17 — OPEX variance by category (positive = overspend)
   ===================================================================== */
SELECT Category,
       SUM(Actual) AS Actual,
       SUM(Budget) AS Budget,
       SUM(Actual) - SUM(Budget) AS Variance,
       CAST((SUM(Actual) - SUM(Budget)) / NULLIF(SUM(Budget),0) AS decimal(6,4)) AS VariancePct,
       CASE WHEN SUM(Actual) <= SUM(Budget) THEN 'Favourable' ELSE 'Unfavourable' END AS Status
FROM dbo.Opex
GROUP BY Category
ORDER BY Variance DESC;
GO

/* =====================================================================
   STEP 18 — Annual summary: 2024 vs 2025
   ===================================================================== */
SELECT
    SUM(CASE WHEN YEAR(MonthDate) = 2024 THEN Revenue      ELSE 0 END) AS Revenue2024,
    SUM(CASE WHEN YEAR(MonthDate) = 2025 THEN Revenue      ELSE 0 END) AS Revenue2025,
    SUM(CASE WHEN YEAR(MonthDate) = 2024 THEN GrossProfit  ELSE 0 END) AS GrossProfit2024,
    SUM(CASE WHEN YEAR(MonthDate) = 2025 THEN GrossProfit  ELSE 0 END) AS GrossProfit2025,
    SUM(CASE WHEN YEAR(MonthDate) = 2024 THEN EBITDA       ELSE 0 END) AS EBITDA2024,
    SUM(CASE WHEN YEAR(MonthDate) = 2025 THEN EBITDA       ELSE 0 END) AS EBITDA2025
FROM rpt.vw_MonthlyPnL;
GO

/* =====================================================================
   STEP 19 — EBITDA bridge components (TTM)
   ===================================================================== */
SELECT
    SUM(Revenue)     AS Revenue,
    -SUM(DirectCost) AS DirectCost,
    SUM(GrossProfit) AS GrossProfit,
    -SUM(OpEx)       AS OpEx,
    -SUM(BadDebt)    AS BadDebt,
    SUM(EBITDA)      AS EBITDA
FROM rpt.vw_MonthlyPnL
WHERE MonthDate > '2024-12-31';
GO

/* =====================================================================
   STEP 20 — Executive KPI scorecard
   ===================================================================== */
SELECT 'Revenue (2025)'            AS KPI, CAST(SUM(CASE WHEN YEAR(MonthDate)=2025 THEN Revenue ELSE 0 END) AS decimal(18,2)) AS Value FROM rpt.vw_MonthlyPnL
UNION ALL
SELECT 'Gross margin (2025)',       CAST(SUM(CASE WHEN YEAR(MonthDate)=2025 THEN GrossProfit ELSE 0 END)
                                        / NULLIF(SUM(CASE WHEN YEAR(MonthDate)=2025 THEN Revenue ELSE 0 END),0) AS decimal(6,4)) FROM rpt.vw_MonthlyPnL
UNION ALL
SELECT 'EBITDA (2025)',             CAST(SUM(CASE WHEN YEAR(MonthDate)=2025 THEN EBITDA ELSE 0 END) AS decimal(18,2)) FROM rpt.vw_MonthlyPnL
UNION ALL
SELECT 'DSO (days)',                CAST(AVG(CAST(CASE WHEN DATEDIFF(DAY, InvoiceDate, PaidDate) < 0 THEN 0
                                         ELSE DATEDIFF(DAY, InvoiceDate, PaidDate) END AS decimal(10,2))) AS decimal(10,2))
                                    FROM dbo.Invoices WHERE Status='Paid' AND PaidDate IS NOT NULL
UNION ALL
SELECT 'AR at 2025-12-31',          CAST(SUM(Amount) AS decimal(18,2))
                                    FROM dbo.Invoices
                                    WHERE InvoiceDate <= '2025-12-31' AND Status <> 'WrittenOff'
                                      AND (PaidDate IS NULL OR PaidDate > '2025-12-31')
UNION ALL
SELECT 'Low-margin contracts (<15%)', CAST(COUNT(*) AS decimal(18,2)) FROM rpt.vw_ContractPnL WHERE Margin < 0.15
UNION ALL
SELECT 'Clients representing 80% revenue', CAST(MIN(RevenueRank) AS decimal(18,2)) FROM rpt.vw_ClientPnL WHERE CumulativeShare >= 0.80;
GO
