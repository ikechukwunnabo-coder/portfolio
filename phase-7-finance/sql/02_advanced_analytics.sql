USE FinanceAnalytics;
GO
/* STEP 25 — Quarterly revenue/expense/net income. */
WITH rev AS (
 SELECT DATEPART(QUARTER,d.FullDate) Qtr, YEAR(d.FullDate) Yr, SUM(j.Credit-j.Debit) Revenue
 FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
 WHERE a.AccountType='Revenue' GROUP BY DATEPART(QUARTER,d.FullDate), YEAR(d.FullDate)
), exp AS (
 SELECT DATEPART(QUARTER,d.FullDate) Qtr, YEAR(d.FullDate) Yr, SUM(j.Debit-j.Credit) Expenses
 FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
 WHERE a.AccountType='Expense' GROUP BY DATEPART(QUARTER,d.FullDate), YEAR(d.FullDate)
)
SELECT COALESCE(r.Yr,e.Yr) AS Yr, COALESCE(r.Qtr,e.Qtr) AS Qtr,
       CAST(ISNULL(r.Revenue,0) AS DECIMAL(18,2)) Revenue,
       CAST(ISNULL(e.Expenses,0) AS DECIMAL(18,2)) Expenses,
       CAST(ISNULL(r.Revenue,0)-ISNULL(e.Expenses,0) AS DECIMAL(18,2)) NetIncome
FROM rev r FULL OUTER JOIN exp e ON r.Yr=e.Yr AND r.Qtr=e.Qtr
ORDER BY Yr,Qtr;
GO
/* STEP 26 — Running cash balance from bank transactions. */
SELECT TransactionDate, BankTransactionID, Amount,
       CAST(SUM(Amount) OVER (ORDER BY TransactionDate, BankTransactionID ROWS UNBOUNDED PRECEDING) AS DECIMAL(18,2)) AS RunningBalance
FROM dbo.FactBankTransaction
ORDER BY TransactionDate, BankTransactionID;
GO
/* STEP 27 — Month-end cash balance. */
WITH x AS (
 SELECT TransactionDate, BankTransactionID, Amount,
        SUM(Amount) OVER (ORDER BY TransactionDate, BankTransactionID ROWS UNBOUNDED PRECEDING) AS RunningBalance,
        ROW_NUMBER() OVER (PARTITION BY YEAR(TransactionDate),MONTH(TransactionDate) ORDER BY TransactionDate DESC, BankTransactionID DESC) rn
 FROM dbo.FactBankTransaction
)
SELECT YEAR(TransactionDate) Yr, MONTH(TransactionDate) Mo, CAST(RunningBalance AS DECIMAL(18,2)) AS MonthEndBalance
FROM x WHERE rn=1 ORDER BY Yr,Mo;
GO
/* STEP 28 — Top expense months. */
SELECT TOP 10 d.CalendarYear, d.CalendarMonth,
       CAST(SUM(j.Debit-j.Credit) AS DECIMAL(18,2)) AS Expenses
FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
WHERE a.AccountType='Expense'
GROUP BY d.CalendarYear,d.CalendarMonth
ORDER BY Expenses DESC;
GO
/* STEP 29 — Top revenue customers. */
SELECT TOP 10 c.CustomerName,
       CAST(SUM(j.Credit-j.Debit) AS DECIMAL(18,2)) AS Revenue
FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID JOIN dbo.DimCustomer c ON c.CustomerID=j.CustomerID
WHERE a.AccountType='Revenue'
GROUP BY c.CustomerName ORDER BY Revenue DESC;
GO
/* STEP 30 — Top expense vendors. */
SELECT TOP 10 v.VendorName,
       CAST(SUM(j.Debit-j.Credit) AS DECIMAL(18,2)) AS Expenses
FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID JOIN dbo.DimVendor v ON v.VendorID=j.VendorID
WHERE a.AccountType='Expense'
GROUP BY v.VendorName ORDER BY Expenses DESC;
GO
/* STEP 31 — AR days past due distribution. */
SELECT CASE WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) <=0 THEN 'Current'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 1 AND 30 THEN '1-30'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 31 AND 60 THEN '31-60'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 61 AND 90 THEN '61-90'
            ELSE '90+' END AS Bucket,
       COUNT(*) Invoices,
       CAST(SUM(InvoiceAmount-PaidAmount) AS DECIMAL(18,2)) Outstanding
FROM dbo.FactInvoice WHERE InvoiceAmount-PaidAmount>0
GROUP BY CASE WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) <=0 THEN 'Current'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 1 AND 30 THEN '1-30'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 31 AND 60 THEN '31-60'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 61 AND 90 THEN '61-90'
            ELSE '90+' END;
GO
/* STEP 32 — AP days past due distribution. */
SELECT CASE WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) <=0 THEN 'Current'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 1 AND 30 THEN '1-30'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 31 AND 60 THEN '31-60'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 61 AND 90 THEN '61-90'
            ELSE '90+' END AS Bucket,
       COUNT(*) Invoices,
       CAST(SUM(InvoiceAmount-PaidAmount) AS DECIMAL(18,2)) Outstanding
FROM dbo.FactVendorInvoice WHERE InvoiceAmount-PaidAmount>0
GROUP BY CASE WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) <=0 THEN 'Current'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 1 AND 30 THEN '1-30'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 31 AND 60 THEN '31-60'
            WHEN DATEDIFF(DAY,DueDate,CAST(GETDATE() AS date)) BETWEEN 61 AND 90 THEN '61-90'
            ELSE '90+' END;
GO
/* STEP 33 — Invoice status mix (AR). */
SELECT Status, COUNT(*) InvoiceCount, CAST(SUM(InvoiceAmount) AS DECIMAL(18,2)) Amount
FROM dbo.FactInvoice GROUP BY Status ORDER BY Amount DESC;
GO
/* STEP 34 — Vendor invoice status mix (AP). */
SELECT Status, COUNT(*) InvoiceCount, CAST(SUM(InvoiceAmount) AS DECIMAL(18,2)) Amount
FROM dbo.FactVendorInvoice GROUP BY Status ORDER BY Amount DESC;
GO
/* STEP 35 — Payment method mix (customer). */
SELECT PaymentMethod, COUNT(*) Payments, CAST(SUM(Amount) AS DECIMAL(18,2)) Amount
FROM dbo.FactPayment GROUP BY PaymentMethod ORDER BY Amount DESC;
GO
/* STEP 36 — Payment method mix (vendor). */
SELECT PaymentMethod, COUNT(*) Payments, CAST(SUM(Amount) AS DECIMAL(18,2)) Amount
FROM dbo.FactVendorPayment GROUP BY PaymentMethod ORDER BY Amount DESC;
GO
/* STEP 37 — Expense ratio by department (expense/revenue). */
WITH rev AS (
 SELECT j.DepartmentID, SUM(j.Credit-j.Debit) Revenue FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID WHERE a.AccountType='Revenue' GROUP BY j.DepartmentID
), exp AS (
 SELECT j.DepartmentID, SUM(j.Debit-j.Credit) Expenses FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID WHERE a.AccountType='Expense' GROUP BY j.DepartmentID
)
SELECT d.DepartmentName, CAST(ISNULL(r.Revenue,0) AS DECIMAL(18,2)) Revenue, CAST(ISNULL(e.Expenses,0) AS DECIMAL(18,2)) Expenses,
       CAST(CASE WHEN ISNULL(r.Revenue,0)=0 THEN 0 ELSE ISNULL(e.Expenses,0)/r.Revenue*100 END AS DECIMAL(10,2)) AS ExpenseRatioPct
FROM dbo.DimDepartment d
LEFT JOIN rev r ON r.DepartmentID=d.DepartmentID
LEFT JOIN exp e ON e.DepartmentID=d.DepartmentID
ORDER BY ExpenseRatioPct DESC;
GO
/* STEP 38 — Monthly operating margin %. */
WITH rev AS (
 SELECT d.CalendarYear,d.CalendarMonth, SUM(j.Credit-j.Debit) Revenue
 FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
 WHERE a.AccountType='Revenue' GROUP BY d.CalendarYear,d.CalendarMonth
), exp AS (
 SELECT d.CalendarYear,d.CalendarMonth, SUM(j.Debit-j.Credit) Expenses
 FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
 WHERE a.AccountType='Expense' GROUP BY d.CalendarYear,d.CalendarMonth
)
SELECT COALESCE(r.CalendarYear,e.CalendarYear) Yr, COALESCE(r.CalendarMonth,e.CalendarMonth) Mo,
       CAST(ISNULL(r.Revenue,0) AS DECIMAL(18,2)) Revenue,
       CAST(ISNULL(r.Revenue,0)-ISNULL(e.Expenses,0) AS DECIMAL(18,2)) NetIncome,
       CAST(CASE WHEN ISNULL(r.Revenue,0)=0 THEN 0 ELSE (ISNULL(r.Revenue,0)-ISNULL(e.Expenses,0))/r.Revenue*100 END AS DECIMAL(10,2)) AS MarginPct
FROM rev r FULL OUTER JOIN exp e ON r.CalendarYear=e.CalendarYear AND r.CalendarMonth=e.CalendarMonth
ORDER BY Yr,Mo;
GO
/* STEP 39 — Budget variance hotspots (top 15 over budget). */
WITH actual AS (
 SELECT j.AccountID,j.DepartmentID,d.FullDate PeriodStart, SUM(j.Debit-j.Credit) Actual
 FROM dbo.FactJournalEntry j JOIN dbo.DimDate d ON d.DateKey=j.DateKey JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
 WHERE a.AccountType='Expense' GROUP BY j.AccountID,j.DepartmentID,d.FullDate
)
SELECT TOP 15 a.AccountName, dep.DepartmentName, b.PeriodStart,
       CAST(b.BudgetAmount AS DECIMAL(18,2)) Budget,
       CAST(ISNULL(x.Actual,0) AS DECIMAL(18,2)) Actual,
       CAST(ISNULL(x.Actual,0)-b.BudgetAmount AS DECIMAL(18,2)) OverBudget
FROM dbo.FactBudget b
JOIN dbo.DimAccount a ON a.AccountID=b.AccountID
JOIN dbo.DimDepartment dep ON dep.DepartmentID=b.DepartmentID
LEFT JOIN actual x ON x.AccountID=b.AccountID AND x.DepartmentID=b.DepartmentID AND x.PeriodStart=b.PeriodStart
WHERE a.AccountType='Expense'
ORDER BY OverBudget DESC;
GO
/* STEP 40 — Customer concentration (revenue share). */
WITH r AS (
 SELECT c.CustomerName, SUM(j.Credit-j.Debit) Revenue
 FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID JOIN dbo.DimCustomer c ON c.CustomerID=j.CustomerID
 WHERE a.AccountType='Revenue' GROUP BY c.CustomerName
), t AS (SELECT SUM(Revenue) TotalRev FROM r)
SELECT TOP 10 r.CustomerName, CAST(r.Revenue AS DECIMAL(18,2)) Revenue,
       CAST(r.Revenue/t.TotalRev*100 AS DECIMAL(10,2)) AS SharePct
FROM r CROSS JOIN t ORDER BY r.Revenue DESC;
GO
/* STEP 41 — Vendor concentration (expense share). */
WITH r AS (
 SELECT v.VendorName, SUM(j.Debit-j.Credit) Expenses
 FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID JOIN dbo.DimVendor v ON v.VendorID=j.VendorID
 WHERE a.AccountType='Expense' GROUP BY v.VendorName
), t AS (SELECT SUM(Expenses) TotalExp FROM r)
SELECT TOP 10 r.VendorName, CAST(r.Expenses AS DECIMAL(18,2)) Expenses,
       CAST(r.Expenses/t.TotalExp*100 AS DECIMAL(10,2)) AS SharePct
FROM r CROSS JOIN t ORDER BY r.Expenses DESC;
GO
/* STEP 42 — Unreconciled amount by month. */
SELECT YEAR(TransactionDate) Yr, MONTH(TransactionDate) Mo,
       CAST(SUM(CASE WHEN Reconciled=0 THEN Amount ELSE 0 END) AS DECIMAL(18,2)) AS UnreconciledNet,
       SUM(CASE WHEN Reconciled=0 THEN 1 ELSE 0 END) AS UnreconciledCount
FROM dbo.FactBankTransaction
GROUP BY YEAR(TransactionDate), MONTH(TransactionDate)
ORDER BY Yr,Mo;
GO
/* STEP 43 — P&L summary (all-time). */
SELECT
 CAST(SUM(CASE WHEN a.AccountType='Revenue' THEN j.Credit-j.Debit ELSE 0 END) AS DECIMAL(18,2)) AS Revenue,
 CAST(SUM(CASE WHEN a.AccountType='Expense' THEN j.Debit-j.Credit ELSE 0 END) AS DECIMAL(18,2)) AS Expenses,
 CAST(SUM(CASE WHEN a.AccountType='Revenue' THEN j.Credit-j.Debit ELSE 0 END)
    - SUM(CASE WHEN a.AccountType='Expense' THEN j.Debit-j.Credit ELSE 0 END) AS DECIMAL(18,2)) AS NetIncome
FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID;
GO
/* STEP 44 — Balance by account type (debit-credit net). */
SELECT a.AccountType,
       CAST(SUM(j.Debit) AS DECIMAL(18,2)) AS Debits,
       CAST(SUM(j.Credit) AS DECIMAL(18,2)) AS Credits,
       CAST(SUM(j.Debit-j.Credit) AS DECIMAL(18,2)) AS NetDebit
FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
GROUP BY a.AccountType ORDER BY a.AccountType;
GO
/* STEP 45 — Data quality: orphan journal account IDs. */
SELECT COUNT(*) AS OrphanJournalAccountRows
FROM dbo.FactJournalEntry j LEFT JOIN dbo.DimAccount a ON a.AccountID=j.AccountID
WHERE a.AccountID IS NULL;
GO
/* STEP 46 — Data quality: negative/invalid amounts. */
SELECT
 (SELECT COUNT(*) FROM dbo.FactInvoice WHERE InvoiceAmount < 0 OR PaidAmount < 0) AS BadARInvoices,
 (SELECT COUNT(*) FROM dbo.FactVendorInvoice WHERE InvoiceAmount < 0 OR PaidAmount < 0) AS BadAPInvoices,
 (SELECT COUNT(*) FROM dbo.FactPayment WHERE Amount < 0) AS BadPayments,
 (SELECT COUNT(*) FROM dbo.FactVendorPayment WHERE Amount < 0) AS BadVendorPayments;
GO
/* STEP 47 — Reconciliation: AR subledger vs GL AR account. */
SELECT
 (SELECT CAST(SUM(InvoiceAmount-PaidAmount) AS DECIMAL(18,2)) FROM dbo.FactInvoice) AS AR_Subledger_Outstanding,
 (SELECT CAST(SUM(j.Debit-j.Credit) AS DECIMAL(18,2)) FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID WHERE a.AccountName='Accounts Receivable') AS AR_GL_Balance;
GO
/* STEP 48 — Reconciliation: AP subledger vs GL AP account. */
SELECT
 (SELECT CAST(SUM(InvoiceAmount-PaidAmount) AS DECIMAL(18,2)) FROM dbo.FactVendorInvoice) AS AP_Subledger_Outstanding,
 (SELECT CAST(SUM(j.Credit-j.Debit) AS DECIMAL(18,2)) FROM dbo.FactJournalEntry j JOIN dbo.DimAccount a ON a.AccountID=j.AccountID WHERE a.AccountName='Accounts Payable') AS AP_GL_Balance;
GO
