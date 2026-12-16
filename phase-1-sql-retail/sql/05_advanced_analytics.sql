/*
=============================================================================
 RetailPro Stores Ltd. — Project 1
 05_advanced_analytics.sql  (Analysis Steps 23–48)
-----------------------------------------------------------------------------
 Covers AOV & discounting, profitability, time patterns, payment behaviour,
 customer lifetime value, contribution/Pareto and the final reconciliation.
 Revenue basis: Completed orders unless stated.
=============================================================================
*/

USE RetailProAnalytics;
GO

/* ===================== STEPS 23–29 : AOV & DISCOUNTING =================== */

/* STEP 23 — AOV distribution across orders. */
WITH o AS (
    SELECT OrderID, SUM(NetRevenue) AS OrderValue
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY OrderID
)
SELECT
    CASE WHEN OrderValue < 100000 THEN '< NGN100k'
         WHEN OrderValue < 250000 THEN 'NGN100k-250k'
         WHEN OrderValue < 500000 THEN 'NGN250k-500k'
         WHEN OrderValue < 1000000 THEN 'NGN500k-1m'
         ELSE 'NGN1m+' END AS AOVBand,
    COUNT(*) AS Orders,
    CAST(AVG(OrderValue) AS DECIMAL(18,2)) AS AvgOrderValue
FROM o
GROUP BY CASE WHEN OrderValue < 100000 THEN '< NGN100k'
         WHEN OrderValue < 250000 THEN 'NGN100k-250k'
         WHEN OrderValue < 500000 THEN 'NGN250k-500k'
         WHEN OrderValue < 1000000 THEN 'NGN500k-1m'
         ELSE 'NGN1m+' END
ORDER BY AvgOrderValue;
GO

/* STEP 24 — AOV by category (per line) — Completed. */
SELECT
    CategoryName,
    CAST(AVG(NetRevenue) AS DECIMAL(18,2)) AS AvgLineValue,
    CAST(AVG(CAST(Quantity AS DECIMAL(10,4))) AS DECIMAL(10,2)) AS AvgUnitsPerLine
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY CategoryName
ORDER BY AvgLineValue DESC;
GO

/* STEP 25 — Discount uptake: lines with vs without discount. */
SELECT
    CASE WHEN DiscountPct > 0 THEN 'Discounted' ELSE 'No discount' END AS DiscountGroup,
    COUNT(*)                                  AS Lines,
    CAST(AVG(NetRevenue) AS DECIMAL(18,2))    AS AvgLineValue,
    CAST(SUM(DiscountAmount) AS DECIMAL(18,2)) AS DiscountGiven
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY CASE WHEN DiscountPct > 0 THEN 'Discounted' ELSE 'No discount' END;
GO

/* STEP 26 — Discount depth bands. */
WITH bands AS (
    SELECT 1 AS BandOrder, '0%' AS DiscountBand
    UNION ALL SELECT 2, '1–5%'
    UNION ALL SELECT 3, '6–10%'
    UNION ALL SELECT 4, '11–20%'
    UNION ALL SELECT 5, '20%+'
),
agg AS (
    SELECT
        CASE WHEN DiscountPct = 0 THEN '0%'
             WHEN DiscountPct <= 5 THEN '1–5%'
             WHEN DiscountPct <= 10 THEN '6–10%'
             WHEN DiscountPct <= 20 THEN '11–20%'
             ELSE '20%+' END AS DiscountBand,
        COUNT(*)                                   AS Lines,
        CAST(SUM(DiscountAmount) AS DECIMAL(18,2)) AS DiscountGiven,
        CAST(AVG(NetRevenue) AS DECIMAL(18,2))     AS AvgLineValue
    FROM rpt.vw_SalesLines
    WHERE OrderStatus='Completed'
    GROUP BY CASE WHEN DiscountPct = 0 THEN '0%'
             WHEN DiscountPct <= 5 THEN '1–5%'
             WHEN DiscountPct <= 10 THEN '6–10%'
             WHEN DiscountPct <= 20 THEN '11–20%'
             ELSE '20%+' END
)
SELECT b.DiscountBand,
       COALESCE(a.Lines, 0) AS Lines,
       COALESCE(a.DiscountGiven, CAST(0 AS DECIMAL(18,2))) AS DiscountGiven,
       a.AvgLineValue
FROM bands b
LEFT JOIN agg a ON a.DiscountBand = b.DiscountBand
ORDER BY b.BandOrder;
GO

/* STEP 27 — Total discount burden as % of gross. */
SELECT
    CAST(SUM(GrossRevenue)   AS DECIMAL(18,2)) AS GrossRevenue,
    CAST(SUM(DiscountAmount) AS DECIMAL(18,2)) AS TotalDiscounts,
    CAST(100.0 * SUM(DiscountAmount) / NULLIF(SUM(GrossRevenue),0) AS DECIMAL(10,2)) AS DiscountRatePct
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed';
GO

/* STEP 28 — Discount concentration by product (top 10 discounts). */
SELECT TOP 10
    ProductName,
    CAST(SUM(DiscountAmount) AS DECIMAL(18,2)) AS DiscountGiven,
    SUM(Quantity)                              AS UnitsSold
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY ProductName
ORDER BY DiscountGiven DESC;
GO

/* STEP 29 — Discount vs margin by category. */
SELECT
    CategoryName,
    CAST(SUM(DiscountAmount) AS DECIMAL(18,2)) AS DiscountGiven,
    CAST(SUM(NetRevenue)     AS DECIMAL(18,2)) AS NetRevenue,
    CAST(SUM(GrossProfit)    AS DECIMAL(18,2)) AS GrossProfit,
    CAST(100.0 * SUM(GrossProfit) / NULLIF(SUM(NetRevenue),0) AS DECIMAL(10,2)) AS MarginPct
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY CategoryName
ORDER BY DiscountGiven DESC;
GO

/* ======================= STEPS 30–32 : PROFITABILITY ===================== */

/* STEP 30 — Gross profit by category. */
SELECT
    CategoryName,
    CAST(SUM(NetRevenue)  AS DECIMAL(18,2)) AS NetRevenue,
    CAST(SUM(CostOfGoods) AS DECIMAL(18,2)) AS CostOfGoods,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2)) AS GrossProfit,
    CAST(100.0 * SUM(GrossProfit) / NULLIF(SUM(NetRevenue),0) AS DECIMAL(10,2)) AS MarginPct
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY CategoryName
ORDER BY GrossProfit DESC;
GO

/* STEP 31 — Top 10 products by gross profit. */
SELECT TOP 10
    ProductName,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2)) AS GrossProfit,
    CAST(SUM(NetRevenue)  AS DECIMAL(18,2)) AS NetRevenue
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY ProductName
ORDER BY GrossProfit DESC;
GO

/* STEP 32 — Gross profit by branch. */
SELECT
    BranchName,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2)) AS GrossProfit,
    CAST(SUM(NetRevenue)  AS DECIMAL(18,2)) AS NetRevenue,
    CAST(100.0 * SUM(GrossProfit) / NULLIF(SUM(NetRevenue),0) AS DECIMAL(10,2)) AS MarginPct
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY BranchName
ORDER BY GrossProfit DESC;
GO

/* ==================== STEPS 33–35 : QUARTER & WEEKDAY ==================== */

/* STEP 33 — Quarterly revenue. */
SELECT
    DATEPART(QUARTER, OrderDate)            AS Quarter,
    CONCAT('Q', DATEPART(QUARTER, OrderDate)) AS QuarterLabel,
    COUNT(DISTINCT OrderID)                 AS Orders,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))  AS NetRevenue
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY DATEPART(QUARTER, OrderDate)
ORDER BY Quarter;
GO

/* STEP 34 — Weekday revenue pattern (Monday = 1). */
SELECT
    DATENAME(WEEKDAY, OrderDate)            AS WeekdayName,
    (DATEDIFF(DAY, '19000101', OrderDate) % 7) + 1 AS WeekdayNum,
    COUNT(DISTINCT OrderID)                 AS Orders,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))  AS NetRevenue
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY DATENAME(WEEKDAY, OrderDate), (DATEDIFF(DAY, '19000101', OrderDate) % 7) + 1
ORDER BY WeekdayNum;
GO

/* STEP 35 — Weekend vs weekday performance. */
SELECT
    CASE WHEN (DATEDIFF(DAY, '19000101', OrderDate) % 7) + 1 >= 6 THEN 'Weekend' ELSE 'Weekday' END AS DayType,
    COUNT(DISTINCT OrderID)                 AS Orders,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))  AS NetRevenue,
    CAST(AVG(NetRevenue) AS DECIMAL(18,2))  AS AvgLineValue
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY CASE WHEN (DATEDIFF(DAY, '19000101', OrderDate) % 7) + 1 >= 6 THEN 'Weekend' ELSE 'Weekday' END;
GO

/* ================== STEPS 36–39 : PAYMENT × DAY / BEHAVIOUR ============== */

/* STEP 36 — Orders by weekday × payment method. */
SELECT
    DATENAME(WEEKDAY, OrderDate) AS WeekdayName,
    SUM(CASE WHEN PaymentMethod='Bank Transfer' THEN 1 ELSE 0 END) AS [Bank Transfer],
    SUM(CASE WHEN PaymentMethod='Card'          THEN 1 ELSE 0 END) AS [Card],
    SUM(CASE WHEN PaymentMethod='Cash'          THEN 1 ELSE 0 END) AS [Cash],
    SUM(CASE WHEN PaymentMethod='Mobile Wallet' THEN 1 ELSE 0 END) AS [Mobile Wallet],
    SUM(CASE WHEN PaymentMethod='Ussd'          THEN 1 ELSE 0 END) AS [Ussd],
    COUNT(*) AS TotalLines
FROM dbo.Orders
GROUP BY DATENAME(WEEKDAY, OrderDate), (DATEDIFF(DAY, '19000101', OrderDate) % 7) + 1
ORDER BY (DATEDIFF(DAY, '19000101', MIN(OrderDate)) % 7) + 1;
GO

/* STEP 37 — Average order value by payment method. */
WITH o AS (
    SELECT OrderID, PaymentMethod, SUM(NetRevenue) AS OrderValue
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY OrderID, PaymentMethod
)
SELECT PaymentMethod,
       COUNT(*) AS Orders,
       CAST(AVG(OrderValue) AS DECIMAL(18,2)) AS AvgOrderValue
FROM o
GROUP BY PaymentMethod
ORDER BY AvgOrderValue DESC;
GO

/* STEP 38 — Payment method share of revenue. */
SELECT
    PaymentMethod,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2)) AS NetRevenue,
    CAST(100.0 * SUM(NetRevenue) / SUM(SUM(NetRevenue)) OVER () AS DECIMAL(10,2)) AS RevenueSharePct
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY PaymentMethod
ORDER BY NetRevenue DESC;
GO

/* STEP 39 — Preferred payment by branch. */
WITH b AS (
    SELECT BranchName, PaymentMethod, COUNT(DISTINCT OrderID) AS Orders,
           ROW_NUMBER() OVER (PARTITION BY BranchName ORDER BY COUNT(DISTINCT OrderID) DESC) AS rn
    FROM rpt.vw_SalesLines
    WHERE OrderStatus='Completed'
    GROUP BY BranchName, PaymentMethod
)
SELECT BranchName, PaymentMethod, Orders
FROM b WHERE rn = 1
ORDER BY BranchName;
GO

/* ================== STEPS 40–42 : FREQUENCY & CLV ======================= */

/* STEP 40 — Purchase frequency summary. */
SELECT
    COUNT(*)                              AS Customers,
    CAST(AVG(CAST(Orders AS float)) AS DECIMAL(10,2)) AS AvgOrdersPerCustomer,
    CAST(AVG(Monetary) AS DECIMAL(18,2))  AS AvgCustomerValue
FROM (
    SELECT CustomerID, COUNT(DISTINCT OrderID) AS Orders, SUM(NetRevenue) AS Monetary
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY CustomerID
) c;
GO

/* STEP 41 — Customer lifetime value (historical). */
SELECT TOP 10
    CustomerID, CustomerName,
    COUNT(DISTINCT OrderID)                 AS Orders,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))  AS LifetimeValue,
    CAST(SUM(NetRevenue) / COUNT(DISTINCT OrderID) AS DECIMAL(18,2)) AS AvgOrderValue
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed'
GROUP BY CustomerID, CustomerName
ORDER BY LifetimeValue DESC
OPTION (MAX_GRANT_PERCENT = 1);
GO

/* STEP 42 — CLV by RFM segment (reuse quintile logic). */
WITH base AS (
    SELECT CustomerID,
           DATEDIFF(DAY, MAX(OrderDate), (SELECT MAX(OrderDate) FROM rpt.vw_SalesLines WHERE OrderStatus='Completed')) AS RecencyDays,
           COUNT(DISTINCT OrderID) AS Frequency,
           SUM(NetRevenue)         AS Monetary
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY CustomerID
),
scored AS (
    SELECT *, 6 - NTILE(5) OVER (ORDER BY RecencyDays ASC, CustomerID ASC) AS R,
              NTILE(5) OVER (ORDER BY Frequency ASC, CustomerID ASC)       AS F,
              NTILE(5) OVER (ORDER BY Monetary ASC, CustomerID ASC)        AS M
    FROM base
)
SELECT
    CASE WHEN R>=4 AND F>=4 AND M>=4 THEN 'Champions'
         WHEN R>=3 AND F>=3 THEN 'Loyal'
         WHEN R>=4 AND F<=2 THEN 'New / Promising'
         WHEN R<=2 AND F>=3 THEN 'At Risk'
         WHEN R<=2 AND F<=2 THEN 'Hibernating'
         ELSE 'Needs Attention' END AS Segment,
    COUNT(*) AS Customers,
    CAST(AVG(Monetary) AS DECIMAL(18,2)) AS AvgCLV,
    CAST(SUM(Monetary) AS DECIMAL(18,2)) AS TotalValue
FROM scored
GROUP BY CASE WHEN R>=4 AND F>=4 AND M>=4 THEN 'Champions'
         WHEN R>=3 AND F>=3 THEN 'Loyal'
         WHEN R>=4 AND F<=2 THEN 'New / Promising'
         WHEN R<=2 AND F>=3 THEN 'At Risk'
         WHEN R<=2 AND F<=2 THEN 'Hibernating'
         ELSE 'Needs Attention' END
ORDER BY TotalValue DESC
OPTION (MAX_GRANT_PERCENT = 1);
GO

/* ============== STEPS 43–47 : CONTRIBUTION & PARETO (VITAL FEW) ========== */

/* STEP 43 — Branch contribution with cumulative share (Pareto). */
WITH b AS (
    SELECT BranchName, SUM(NetRevenue) AS Revenue
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY BranchName
)
SELECT BranchName,
       CAST(Revenue AS DECIMAL(18,2)) AS NetRevenue,
       100.0 * CAST(Revenue AS float) / CAST(SUM(Revenue) OVER () AS float) AS SharePct,
       100.0 * CAST(SUM(Revenue) OVER (ORDER BY Revenue DESC ROWS UNBOUNDED PRECEDING) AS float)
            / CAST(SUM(Revenue) OVER () AS float) AS CumulativePct
FROM b
ORDER BY Revenue DESC;
GO

/* STEP 44 — Product Pareto: contribution table. */
WITH p AS (
    SELECT ProductName, SUM(NetRevenue) AS Revenue
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY ProductName
),
cum AS (
    SELECT ProductName, Revenue,
           SUM(Revenue) OVER (ORDER BY Revenue DESC ROWS UNBOUNDED PRECEDING) AS RunningRev,
           SUM(Revenue) OVER () AS TotalRev,
           ROW_NUMBER() OVER (ORDER BY Revenue DESC) AS Rank
    FROM p
)
SELECT ProductName,
       CAST(Revenue AS DECIMAL(18,2)) AS NetRevenue,
       100.0 * CAST(Revenue AS float) / CAST(TotalRev AS float) AS SharePct,
       100.0 * CAST(RunningRev AS float) / CAST(TotalRev AS float) AS CumulativePct
FROM cum
ORDER BY Revenue DESC;
GO

/* STEP 44b — How many products drive 80% of revenue. */
WITH p AS (
    SELECT ProductName, SUM(NetRevenue) AS Revenue
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY ProductName
),
cum AS (
    SELECT ProductName, Revenue,
           SUM(Revenue) OVER (ORDER BY Revenue DESC ROWS UNBOUNDED PRECEDING) AS RunningRev,
           SUM(Revenue) OVER () AS TotalRev,
           ROW_NUMBER() OVER (ORDER BY Revenue DESC) AS Rank
    FROM p
)
SELECT MIN(Rank) AS ProductsFor80pct
FROM cum
WHERE RunningRev >= 0.80 * TotalRev;
GO

/* STEP 45 — Category contribution Pareto. */
WITH c AS (
    SELECT CategoryName, SUM(NetRevenue) AS Revenue
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY CategoryName
)
SELECT CategoryName,
       CAST(Revenue AS DECIMAL(18,2)) AS NetRevenue,
       100.0 * CAST(Revenue AS float) / CAST(SUM(Revenue) OVER () AS float) AS SharePct,
       100.0 * CAST(SUM(Revenue) OVER (ORDER BY Revenue DESC ROWS UNBOUNDED PRECEDING) AS float)
            / CAST(SUM(Revenue) OVER () AS float) AS CumulativePct
FROM c
ORDER BY Revenue DESC;
GO

/* STEP 46 — Customer Pareto: contribution table. */
WITH cust AS (
    SELECT CustomerID, SUM(NetRevenue) AS Revenue
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY CustomerID
),
cum AS (
    SELECT CustomerID, Revenue,
           SUM(Revenue) OVER (ORDER BY Revenue DESC ROWS UNBOUNDED PRECEDING) AS RunningRev,
           SUM(Revenue) OVER () AS TotalRev,
           ROW_NUMBER() OVER (ORDER BY Revenue DESC) AS Rank
    FROM cust
)
SELECT CustomerID,
       CAST(Revenue AS DECIMAL(18,2)) AS NetRevenue,
       100.0 * CAST(Revenue AS float) / CAST(TotalRev AS float) AS SharePct,
       100.0 * CAST(RunningRev AS float) / CAST(TotalRev AS float) AS CumulativePct
FROM cum
ORDER BY Revenue DESC;
GO

/* STEP 46b — How many customers drive 80% of revenue. */
WITH cust AS (
    SELECT CustomerID, SUM(NetRevenue) AS Revenue
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY CustomerID
),
cum AS (
    SELECT CustomerID, Revenue,
           SUM(Revenue) OVER (ORDER BY Revenue DESC ROWS UNBOUNDED PRECEDING) AS RunningRev,
           SUM(Revenue) OVER () AS TotalRev,
           ROW_NUMBER() OVER (ORDER BY Revenue DESC) AS Rank
    FROM cust
)
SELECT MIN(Rank) AS CustomersFor80pct,
       (SELECT COUNT(*) FROM cust) AS TotalCustomers
FROM cum
WHERE RunningRev >= 0.80 * TotalRev;
GO

/* STEP 47 — Top-decile customer contribution. */
WITH cust AS (
    SELECT CustomerID, SUM(NetRevenue) AS Revenue
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY CustomerID
),
r AS (SELECT *, NTILE(10) OVER (ORDER BY Revenue DESC) AS Decile FROM cust)
SELECT SUM(CASE WHEN Decile=1 THEN 1 ELSE 0 END) AS TopDecileCustomers,
       CAST(SUM(CASE WHEN Decile=1 THEN Revenue END) AS DECIMAL(18,2)) AS TopDecileRevenue,
       CAST(SUM(Revenue) AS DECIMAL(18,2)) AS TotalRevenue,
       CAST(100.0*SUM(CASE WHEN Decile=1 THEN Revenue END)/SUM(Revenue) AS DECIMAL(10,2)) AS TopDecileShare
FROM r;
GO

/* ============================ STEP 48 : RECONCILIATION =================== */

/* STEP 48 — Final ledger tie-out.
   NetRevenue must equal GrossRevenue − DiscountAmount exactly (to the kobo),
   and the completed set must reconcile to the benchmark totals.            */
SELECT
    CAST(SUM(GrossRevenue)   AS DECIMAL(18,2)) AS GrossRevenue,
    CAST(SUM(DiscountAmount) AS DECIMAL(18,2)) AS DiscountAmount,
    CAST(SUM(NetRevenue)     AS DECIMAL(18,2)) AS NetRevenue,
    CAST(SUM(GrossRevenue) - SUM(DiscountAmount) AS DECIMAL(18,2)) AS GrossMinusDiscount,
    CAST(SUM(NetRevenue) - (SUM(GrossRevenue) - SUM(DiscountAmount)) AS DECIMAL(18,2)) AS Variance,
    COUNT(DISTINCT OrderID) AS CompletedOrders,
    COUNT(*) AS CompletedLines
FROM rpt.vw_SalesLines
WHERE OrderStatus='Completed';
GO
