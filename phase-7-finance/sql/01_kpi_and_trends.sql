USE FinanceAnalytics;
GO
/* STEP 1 — Monthly revenue trend (credit sales/revenue accounts). */
SELECT d.CalendarYear, d.CalendarMonth, MIN(d.FullDate) AS MonthStart,
       CAST(SUM(j.Credit - j.Debit) AS DECIMAL(18,2)) AS Revenue
FROM dbo.FactJournalEntry j
JOIN dbo.DimDate d ON d.DateKey=j.DateKey
JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
WHERE a.AccountType='Revenue'
GROUP BY d.CalendarYear, d.CalendarMonth
ORDER BY d.CalendarYear, d.CalendarMonth;
GO
/* STEP 2 — Monthly expense trend. */
SELECT d.CalendarYear, d.CalendarMonth, MIN(d.FullDate) AS MonthStart,
       CAST(SUM(j.Debit - j.Credit) AS DECIMAL(18,2)) AS Expenses
FROM dbo.FactJournalEntry j
JOIN dbo.DimDate d ON d.DateKey=j.DateKey
JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
WHERE a.AccountType='Expense'
GROUP BY d.CalendarYear, d.CalendarMonth
ORDER BY d.CalendarYear, d.CalendarMonth;
GO
/* STEP 3 — Monthly net income proxy (Revenue - Expenses). */
WITH rev AS (
  SELECT d.CalendarYear,d.CalendarMonth, SUM(j.Credit-j.Debit) AS Revenue
  FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
  WHERE a.AccountType='Revenue' GROUP BY d.CalendarYear,d.CalendarMonth
), exp AS (
  SELECT d.CalendarYear,d.CalendarMonth, SUM(j.Debit-j.Credit) AS Expenses
  FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
  WHERE a.AccountType='Expense' GROUP BY d.CalendarYear,d.CalendarMonth
)
SELECT COALESCE(r.CalendarYear,e.CalendarYear) AS CalendarYear, COALESCE(r.CalendarMonth,e.CalendarMonth) AS CalendarMonth,
       CAST(ISNULL(r.Revenue,0) AS DECIMAL(18,2)) AS Revenue,
       CAST(ISNULL(e.Expenses,0) AS DECIMAL(18,2)) AS Expenses,
       CAST(ISNULL(r.Revenue,0)-ISNULL(e.Expenses,0) AS DECIMAL(18,2)) AS NetIncome
FROM rev r FULL OUTER JOIN exp e ON r.CalendarYear=e.CalendarYear AND r.CalendarMonth=e.CalendarMonth
ORDER BY CalendarYear, CalendarMonth;
GO
/* STEP 4 — Monthly cash movement (bank transactions). */
SELECT YEAR(TransactionDate) AS Yr, MONTH(TransactionDate) AS Mo, MIN(TransactionDate) AS MonthStart,
       CAST(SUM(CASE WHEN Amount>0 THEN Amount ELSE 0 END) AS DECIMAL(18,2)) AS CashIn,
       CAST(SUM(CASE WHEN Amount<0 THEN ABS(Amount) ELSE 0 END) AS DECIMAL(18,2)) AS CashOut,
       CAST(SUM(Amount) AS DECIMAL(18,2)) AS NetCash
FROM dbo.FactBankTransaction
GROUP BY YEAR(TransactionDate), MONTH(TransactionDate)
ORDER BY Yr, Mo;
GO
/* STEP 5 — Revenue by department. */
SELECT dep.DepartmentName,
       CAST(SUM(j.Credit-j.Debit) AS DECIMAL(18,2)) AS Revenue
FROM dbo.FactJournalEntry j
JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
JOIN dbo.DimDepartment dep ON dep.DepartmentID=j.DepartmentID
WHERE a.AccountType='Revenue'
GROUP BY dep.DepartmentName
ORDER BY Revenue DESC;
GO
/* STEP 6 — Expense by department. */
SELECT dep.DepartmentName,
       CAST(SUM(j.Debit-j.Credit) AS DECIMAL(18,2)) AS Expenses
FROM dbo.FactJournalEntry j
JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
JOIN dbo.DimDepartment dep ON dep.DepartmentID=j.DepartmentID
WHERE a.AccountType='Expense'
GROUP BY dep.DepartmentName
ORDER BY Expenses DESC;
GO
/* STEP 7 — Net income by department. */
WITH x AS (
  SELECT dep.DepartmentName,
         SUM(CASE WHEN a.AccountType='Revenue' THEN j.Credit-j.Debit ELSE 0 END) AS Revenue,
         SUM(CASE WHEN a.AccountType='Expense' THEN j.Debit-j.Credit ELSE 0 END) AS Expenses
  FROM dbo.FactJournalEntry j
  JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
  JOIN dbo.DimDepartment dep ON dep.DepartmentID=j.DepartmentID
  GROUP BY dep.DepartmentName
)
SELECT DepartmentName, CAST(Revenue AS DECIMAL(18,2)) Revenue, CAST(Expenses AS DECIMAL(18,2)) Expenses,
       CAST(Revenue-Expenses AS DECIMAL(18,2)) AS NetIncome,
       CAST(CASE WHEN Revenue=0 THEN 0 ELSE (Revenue-Expenses)/Revenue*100 END AS DECIMAL(10,2)) AS MarginPct
FROM x ORDER BY NetIncome DESC;
GO
/* STEP 8 — Revenue by account (P&L detail). */
SELECT a.AccountNumber, a.AccountName,
       CAST(SUM(j.Credit-j.Debit) AS DECIMAL(18,2)) AS Revenue
FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
WHERE a.AccountType='Revenue'
GROUP BY a.AccountNumber,a.AccountName ORDER BY Revenue DESC;
GO
/* STEP 9 — Expense by account (P&L detail). */
SELECT a.AccountNumber, a.AccountName,
       CAST(SUM(j.Debit-j.Credit) AS DECIMAL(18,2)) AS Expenses
FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
WHERE a.AccountType='Expense'
GROUP BY a.AccountNumber,a.AccountName ORDER BY Expenses DESC;
GO
/* STEP 10 — AR aging bucket summary (open customer invoices). */
SELECT CASE WHEN DATEDIFF(DAY,DueDate,GETDATE()) <= 0 THEN 'Current'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 1 AND 30 THEN '1-30'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 31 AND 60 THEN '31-60'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 61 AND 90 THEN '61-90'
            ELSE '90+' END AS AgingBucket,
       COUNT(*) AS InvoiceCount,
       CAST(SUM(InvoiceAmount-PaidAmount) AS DECIMAL(18,2)) AS Outstanding
FROM dbo.FactInvoice
WHERE InvoiceAmount-PaidAmount > 0
GROUP BY CASE WHEN DATEDIFF(DAY,DueDate,GETDATE()) <= 0 THEN 'Current'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 1 AND 30 THEN '1-30'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 31 AND 60 THEN '31-60'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 61 AND 90 THEN '61-90'
            ELSE '90+' END
ORDER BY MIN(DATEDIFF(DAY,DueDate,GETDATE()));
GO
/* STEP 11 — Top customers by outstanding AR. */
SELECT c.CustomerName, c.CustomerSegment,
       CAST(SUM(i.InvoiceAmount-i.PaidAmount) AS DECIMAL(18,2)) AS Outstanding,
       COUNT(*) AS OpenInvoices
FROM dbo.FactInvoice i JOIN dbo.DimCustomer c ON c.CustomerID=i.CustomerID
WHERE i.InvoiceAmount-i.PaidAmount > 0
GROUP BY c.CustomerName,c.CustomerSegment
ORDER BY Outstanding DESC;
GO
/* STEP 12 — AP aging bucket summary (open vendor invoices). */
SELECT CASE WHEN DATEDIFF(DAY,DueDate,GETDATE()) <= 0 THEN 'Current'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 1 AND 30 THEN '1-30'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 31 AND 60 THEN '31-60'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 61 AND 90 THEN '61-90'
            ELSE '90+' END AS AgingBucket,
       COUNT(*) AS InvoiceCount,
       CAST(SUM(InvoiceAmount-PaidAmount) AS DECIMAL(18,2)) AS Outstanding
FROM dbo.FactVendorInvoice
WHERE InvoiceAmount-PaidAmount > 0
GROUP BY CASE WHEN DATEDIFF(DAY,DueDate,GETDATE()) <= 0 THEN 'Current'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 1 AND 30 THEN '1-30'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 31 AND 60 THEN '31-60'
            WHEN DATEDIFF(DAY,DueDate,GETDATE()) BETWEEN 61 AND 90 THEN '61-90'
            ELSE '90+' END
ORDER BY MIN(DATEDIFF(DAY,DueDate,GETDATE()));
GO
/* STEP 13 — Top vendors by outstanding AP. */
SELECT v.VendorName, v.VendorCategory,
       CAST(SUM(i.InvoiceAmount-i.PaidAmount) AS DECIMAL(18,2)) AS Outstanding,
       COUNT(*) AS OpenInvoices
FROM dbo.FactVendorInvoice i JOIN dbo.DimVendor v ON v.VendorID=i.VendorID
WHERE i.InvoiceAmount-i.PaidAmount > 0
GROUP BY v.VendorName,v.VendorCategory
ORDER BY Outstanding DESC;
GO
/* STEP 14 — Customer collections rate. */
SELECT c.CustomerSegment,
       CAST(SUM(i.InvoiceAmount) AS DECIMAL(18,2)) AS Invoiced,
       CAST(SUM(i.PaidAmount) AS DECIMAL(18,2)) AS Collected,
       CAST(CASE WHEN SUM(i.InvoiceAmount)=0 THEN 0 ELSE SUM(i.PaidAmount)/SUM(i.InvoiceAmount)*100 END AS DECIMAL(10,2)) AS CollectionRatePct
FROM dbo.FactInvoice i JOIN dbo.DimCustomer c ON c.CustomerID=i.CustomerID
GROUP BY c.CustomerSegment
ORDER BY CollectionRatePct ASC;
GO
/* STEP 15 — Vendor payment rate. */
SELECT v.VendorCategory,
       CAST(SUM(i.InvoiceAmount) AS DECIMAL(18,2)) AS Invoiced,
       CAST(SUM(i.PaidAmount) AS DECIMAL(18,2)) AS Paid,
       CAST(CASE WHEN SUM(i.InvoiceAmount)=0 THEN 0 ELSE SUM(i.PaidAmount)/SUM(i.InvoiceAmount)*100 END AS DECIMAL(10,2)) AS PaymentRatePct
FROM dbo.FactVendorInvoice i JOIN dbo.DimVendor v ON v.VendorID=i.VendorID
GROUP BY v.VendorCategory
ORDER BY PaymentRatePct ASC;
GO
/* STEP 16 — Budget vs actual by account (expense accounts). */
SELECT a.AccountName,
       CAST(SUM(b.BudgetAmount) AS DECIMAL(18,2)) AS Budget,
       CAST(SUM(x.Actual) AS DECIMAL(18,2)) AS Actual,
       CAST(SUM(x.Actual)-SUM(b.BudgetAmount) AS DECIMAL(18,2)) AS Variance,
       CAST(CASE WHEN SUM(b.BudgetAmount)=0 THEN 0 ELSE (SUM(x.Actual)-SUM(b.BudgetAmount))/SUM(b.BudgetAmount)*100 END AS DECIMAL(10,2)) AS VariancePct
FROM dbo.FactBudget b
JOIN dbo.DimAccount a ON a.AccountID=b.AccountID
LEFT JOIN (
  SELECT j.AccountID, d.FullDate AS PeriodStart, j.DepartmentID, SUM(j.Debit-j.Credit) AS Actual
  FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey
  GROUP BY j.AccountID,d.FullDate,j.DepartmentID
) x ON x.AccountID=b.AccountID AND x.PeriodStart=b.PeriodStart AND x.DepartmentID=b.DepartmentID
WHERE a.AccountType='Expense'
GROUP BY a.AccountName
ORDER BY Variance DESC;
GO
/* STEP 17 — Budget vs actual by department (expense). */
SELECT dep.DepartmentName,
       CAST(SUM(b.BudgetAmount) AS DECIMAL(18,2)) AS Budget,
       CAST(SUM(x.Actual) AS DECIMAL(18,2)) AS Actual,
       CAST(SUM(x.Actual)-SUM(b.BudgetAmount) AS DECIMAL(18,2)) AS Variance
FROM dbo.FactBudget b
JOIN dbo.DimDepartment dep ON dep.DepartmentID=b.DepartmentID
JOIN dbo.DimAccount a ON a.AccountID=b.AccountID
LEFT JOIN (
  SELECT j.AccountID, d.FullDate AS PeriodStart, j.DepartmentID, SUM(j.Debit-j.Credit) AS Actual
  FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey
  GROUP BY j.AccountID,d.FullDate,j.DepartmentID
) x ON x.AccountID=b.AccountID AND x.PeriodStart=b.PeriodStart AND x.DepartmentID=b.DepartmentID
WHERE a.AccountType='Expense'
GROUP BY dep.DepartmentName
ORDER BY Variance DESC;
GO
/* STEP 18 — Monthly budget vs actual expense trend. */
SELECT b.PeriodStart,
       CAST(SUM(b.BudgetAmount) AS DECIMAL(18,2)) AS Budget,
       CAST(SUM(x.Actual) AS DECIMAL(18,2)) AS Actual
FROM dbo.FactBudget b
JOIN dbo.DimAccount a ON a.AccountID=b.AccountID
LEFT JOIN (
  SELECT j.AccountID, d.FullDate AS PeriodStart, j.DepartmentID, SUM(j.Debit-j.Credit) AS Actual
  FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey JOIN dbo.DimAccount aa ON aa.AccountID=j.AccountID
  WHERE aa.AccountType='Expense'
  GROUP BY j.AccountID,d.FullDate,j.DepartmentID
) x ON x.AccountID=b.AccountID AND x.PeriodStart=b.PeriodStart AND x.DepartmentID=b.DepartmentID
WHERE a.AccountType='Expense'
GROUP BY b.PeriodStart
ORDER BY b.PeriodStart;
GO
/* STEP 19 — Bank reconciliation status. */
SELECT CASE WHEN Reconciled=1 THEN 'Reconciled' ELSE 'Unreconciled' END AS Status,
       COUNT(*) AS TxnCount,
       CAST(SUM(CASE WHEN Amount>0 THEN Amount ELSE 0 END) AS DECIMAL(18,2)) AS Inflows,
       CAST(SUM(CASE WHEN Amount<0 THEN ABS(Amount) ELSE 0 END) AS DECIMAL(18,2)) AS Outflows,
       CAST(SUM(Amount) AS DECIMAL(18,2)) AS NetAmount
FROM dbo.FactBankTransaction
GROUP BY CASE WHEN Reconciled=1 THEN 'Reconciled' ELSE 'Unreconciled' END;
GO
/* STEP 20 — Unreconciled bank transactions (top 20). */
SELECT TOP 20 BankTransactionID, TransactionDate, TransactionType, Description, Amount, Reconciled
FROM dbo.FactBankTransaction
WHERE Reconciled=0
ORDER BY ABS(Amount) DESC;
GO
/* STEP 21 — Cash by transaction type. */
SELECT TransactionType,
       COUNT(*) AS TxnCount,
       CAST(SUM(CASE WHEN Amount>0 THEN Amount ELSE 0 END) AS DECIMAL(18,2)) AS Inflows,
       CAST(SUM(CASE WHEN Amount<0 THEN ABS(Amount) ELSE 0 END) AS DECIMAL(18,2)) AS Outflows,
       CAST(SUM(Amount) AS DECIMAL(18,2)) AS NetAmount
FROM dbo.FactBankTransaction
GROUP BY TransactionType
ORDER BY NetAmount DESC;
GO
/* STEP 22 — Monthly reconciled vs unreconciled counts. */
SELECT YEAR(TransactionDate) AS Yr, MONTH(TransactionDate) AS Mo,
       SUM(CASE WHEN Reconciled=1 THEN 1 ELSE 0 END) AS ReconciledCount,
       SUM(CASE WHEN Reconciled=0 THEN 1 ELSE 0 END) AS UnreconciledCount
FROM dbo.FactBankTransaction
GROUP BY YEAR(TransactionDate), MONTH(TransactionDate)
ORDER BY Yr, Mo;
GO
/* STEP 23 — Revenue by customer segment. */
SELECT c.CustomerSegment,
       CAST(SUM(j.Credit-j.Debit) AS DECIMAL(18,2)) AS Revenue
FROM dbo.FactJournalEntry j
JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
JOIN dbo.DimCustomer c ON c.CustomerID=j.CustomerID
WHERE a.AccountType='Revenue'
GROUP BY c.CustomerSegment
ORDER BY Revenue DESC;
GO
/* STEP 24 — Expense by vendor category. */
SELECT v.VendorCategory,
       CAST(SUM(j.Debit-j.Credit) AS DECIMAL(18,2)) AS Expenses
FROM dbo.FactJournalEntry j
JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
JOIN dbo.DimVendor v ON v.VendorID=j.VendorID
WHERE a.AccountType='Expense'
GROUP BY v.VendorCategory
ORDER BY Expenses DESC;
GO
