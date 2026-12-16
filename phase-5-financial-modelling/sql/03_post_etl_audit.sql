/* =====================================================================
   03_post_etl_audit.sql
   Sixteen reconciliation and integrity checks after the ETL.
   Each block is safe to run on its own.
   ===================================================================== */
USE MeridianFinance;
GO

/* 1. Row counts */
SELECT 'Clients' AS T, COUNT(*) AS Rows FROM dbo.Clients
UNION ALL SELECT 'Contracts',     COUNT(*) FROM dbo.Contracts
UNION ALL SELECT 'Invoices',      COUNT(*) FROM dbo.Invoices
UNION ALL SELECT 'ContractCosts', COUNT(*) FROM dbo.ContractCosts
UNION ALL SELECT 'Opex',          COUNT(*) FROM dbo.Opex
UNION ALL SELECT 'BudgetRevenue', COUNT(*) FROM dbo.BudgetRevenue
UNION ALL SELECT 'Market',        COUNT(*) FROM dbo.Market
UNION ALL SELECT 'Competitors',   COUNT(*) FROM dbo.Competitors;
GO

/* 2. Duplicate business invoices remaining (expect 0) */
SELECT COUNT(*) AS DuplicateResidual
FROM (
    SELECT ContractID, InvoiceDate, Amount, Status
    FROM dbo.Invoices
    GROUP BY ContractID, InvoiceDate, Amount, Status
    HAVING COUNT(*) > 1
) d;
GO

/* 3. Negative amounts remaining (expect 0) */
SELECT COUNT(*) AS NegativeInvoices FROM dbo.Invoices WHERE Amount < 0;
GO

/* 4. Orphan invoices (expect 0) */
SELECT COUNT(*) AS OrphanInvoices
FROM dbo.Invoices i
LEFT JOIN dbo.Contracts c ON c.ContractID = i.ContractID
WHERE c.ContractID IS NULL;
GO

/* 5. Orphan costs (expect 0) */
SELECT COUNT(*) AS OrphanCosts
FROM dbo.ContractCosts k
LEFT JOIN dbo.Contracts c ON c.ContractID = k.ContractID
WHERE c.ContractID IS NULL;
GO

/* 6. Date coverage */
SELECT
    (SELECT MIN(InvoiceDate) FROM dbo.Invoices) AS FirstInvoice,
    (SELECT MAX(InvoiceDate) FROM dbo.Invoices) AS LastInvoice,
    (SELECT MIN(MonthDate)  FROM dbo.Opex)      AS FirstOpexMonth,
    (SELECT MAX(MonthDate)  FROM dbo.Opex)      AS LastOpexMonth;
GO

/* 7. Category hygiene — expect 6 clean industries */
SELECT Industry, COUNT(*) AS Clients FROM dbo.Clients GROUP BY Industry ORDER BY Clients DESC;
GO

/* 8. Zero-value contracts flagged (expect 2 invalid) */
SELECT IsValid, COUNT(*) AS Contracts, SUM(NetValue) AS NetValue
FROM dbo.Contracts GROUP BY IsValid;
GO

/* 9. Cost outliers flagged (expect 3) */
SELECT CostOutlier, COUNT(*) AS Rows, SUM(TotalDirectCost) AS TotalCost
FROM dbo.ContractCosts GROUP BY CostOutlier;
GO

/* 10. Invoice status distribution */
SELECT Status, COUNT(*) AS Invoices, SUM(Amount) AS Amount
FROM dbo.Invoices GROUP BY Status ORDER BY Amount DESC;
GO

/* 11. Revenue by year */
SELECT YEAR(InvoiceDate) AS Yr, COUNT(*) AS Invoices, SUM(Amount) AS Revenue
FROM dbo.Invoices
WHERE Amount >= 0
GROUP BY YEAR(InvoiceDate)
ORDER BY Yr;
GO

/* 12. Contract value vs invoiced value reconciliation */
SELECT
    (SELECT SUM(NetValue) FROM dbo.Contracts WHERE IsValid = 1) AS ContractNetValue,
    (SELECT SUM(Amount)   FROM dbo.Invoices WHERE Amount >= 0)  AS InvoicedValue,
    (SELECT SUM(NetValue) FROM dbo.Contracts WHERE IsValid = 1)
      - (SELECT SUM(Amount) FROM dbo.Invoices WHERE Amount >= 0) AS Variance;
GO

/* 13. Direct cost vs revenue reconciliation (full life) */
SELECT
    (SELECT SUM(Amount) FROM dbo.Invoices WHERE Amount >= 0) AS Revenue,
    (SELECT SUM(TotalDirectCost) FROM dbo.ContractCosts WHERE CostOutlier = 0) AS DirectCost,
    (SELECT SUM(Amount) FROM dbo.Invoices WHERE Amount >= 0)
      - (SELECT SUM(TotalDirectCost) FROM dbo.ContractCosts WHERE CostOutlier = 0) AS GrossProfit;
GO

/* 14. AR at 2025-12-31 */
SELECT
    COUNT(*) AS OpenInvoices,
    SUM(Amount) AS AROutstanding
FROM dbo.Invoices
WHERE InvoiceDate <= '2025-12-31'
  AND Status <> 'WrittenOff'
  AND (PaidDate IS NULL OR PaidDate > '2025-12-31');
GO

/* 15. DSO on paid invoices */
SELECT
    COUNT(*) AS PaidInvoices,
    AVG(CAST(CASE WHEN DATEDIFF(DAY, InvoiceDate, PaidDate) < 0 THEN 0
                  ELSE DATEDIFF(DAY, InvoiceDate, PaidDate) END AS decimal(10,2))) AS AvgDSO
FROM dbo.Invoices
WHERE Status = 'Paid' AND PaidDate IS NOT NULL;
GO

/* 16. Budget coverage (expect 24 months, both years) */
SELECT YEAR(MonthDate) AS Yr, COUNT(DISTINCT MonthDate) AS Months,
       SUM(BudgetRevenue) AS BudgetRevenue
FROM dbo.BudgetRevenue GROUP BY YEAR(MonthDate) ORDER BY Yr;
GO
