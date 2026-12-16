/*
=============================================================================
 RetailPro Stores Ltd. — Project 1
 04_kpi_and_trends.sql  (Analysis Steps 1–22)
-----------------------------------------------------------------------------
 Revenue basis: Completed orders only, unless a step explicitly studies
 order status / returns. All monetary values in NGN.
=============================================================================
*/

USE RetailProAnalytics;
GO

/* =========================== STEPS 1–4 : KPIs & TREND ==================== */

/* STEP 1 — Headline KPIs (Completed). */
SELECT
    COUNT(DISTINCT OrderID)                                          AS TotalOrders,
    COUNT(*)                                                         AS LineItems,
    COUNT(DISTINCT CustomerID)                                       AS ActiveCustomers,
    CAST(SUM(NetRevenue)   AS DECIMAL(18,2))                         AS NetRevenue,
    CAST(SUM(GrossRevenue) AS DECIMAL(18,2))                         AS GrossRevenue,
    CAST(SUM(GrossProfit)  AS DECIMAL(18,2))                         AS GrossProfit,
    CAST(SUM(NetRevenue) / COUNT(DISTINCT OrderID) AS DECIMAL(18,2)) AS AverageOrderValue
FROM rpt.vw_SalesLines
WHERE OrderStatus = 'Completed';
GO

/* STEP 2 — Monthly revenue trend (Completed). */
WITH m AS (
    SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS MonthStart,
           OrderID, NetRevenue
    FROM rpt.vw_SalesLines
    WHERE OrderStatus = 'Completed'
)
SELECT
    MonthStart,
    CONCAT(LEFT(DATENAME(MONTH, MonthStart), 3), ' ', YEAR(MonthStart)) AS MonthLabel,
    COUNT(DISTINCT OrderID)                              AS Orders,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))               AS NetRevenue
FROM m
GROUP BY MonthStart
ORDER BY MonthStart;
GO

/* STEP 3 — Month-over-month growth. */
WITH monthly AS (
    SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS MonthStart,
           SUM(NetRevenue) AS Revenue
    FROM rpt.vw_SalesLines
    WHERE OrderStatus = 'Completed'
    GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
)
SELECT MonthStart,
       CONCAT(LEFT(DATENAME(MONTH, MonthStart), 3), ' ', YEAR(MonthStart)) AS MonthLabel,
       CAST(Revenue AS DECIMAL(18,2)) AS NetRevenue,
       CAST(Revenue - LAG(Revenue) OVER (ORDER BY MonthStart) AS DECIMAL(18,2)) AS MoMChange,
       CAST(100.0 * (Revenue - LAG(Revenue) OVER (ORDER BY MonthStart))
            / NULLIF(LAG(Revenue) OVER (ORDER BY MonthStart),0) AS DECIMAL(10,2)) AS MoMPct
FROM monthly
ORDER BY MonthStart;
GO

/* STEP 4 — Order-status mix and value at risk (all statuses). */
SELECT
    OrderStatus,
    COUNT(DISTINCT OrderID)               AS Orders,
    COUNT(*)                              AS Lines,
    CAST(SUM(GrossRevenue) AS DECIMAL(18,2)) AS GrossRevenue,
    CAST(SUM(NetRevenue)   AS DECIMAL(18,2)) AS NetRevenue
FROM rpt.vw_SalesLines
GROUP BY OrderStatus
ORDER BY Orders DESC;
GO

/* ======================= STEPS 5–7 : PRODUCT & CATEGORY ================== */

/* STEP 5 — Top 10 products by net revenue (Completed). */
SELECT TOP 10
    ProductName,
    SUM(Quantity)                          AS UnitsSold,
    CAST(SUM(NetRevenue)  AS DECIMAL(18,2)) AS NetRevenue,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2)) AS GrossProfit
FROM rpt.vw_SalesLines
WHERE OrderStatus = 'Completed'
GROUP BY ProductName
ORDER BY NetRevenue DESC;
GO

/* STEP 6 — Category performance and share of revenue. */
SELECT
    CategoryName,
    SUM(Quantity)                             AS UnitsSold,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))    AS NetRevenue,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2))   AS GrossProfit,
    CAST(100.0 * SUM(NetRevenue) / SUM(SUM(NetRevenue)) OVER () AS DECIMAL(10,2)) AS RevenueSharePct
FROM rpt.vw_SalesLines
WHERE OrderStatus = 'Completed'
GROUP BY CategoryName
ORDER BY NetRevenue DESC;
GO

/* STEP 7 — Product profitability (margin %), min 20 units sold. */
SELECT
    ProductName,
    SUM(Quantity)                           AS UnitsSold,
    CAST(SUM(NetRevenue)  AS DECIMAL(18,2)) AS NetRevenue,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2)) AS GrossProfit,
    CAST(100.0 * SUM(GrossProfit) / NULLIF(SUM(NetRevenue),0) AS DECIMAL(10,2)) AS MarginPct
FROM rpt.vw_SalesLines
WHERE OrderStatus = 'Completed'
GROUP BY ProductName
HAVING SUM(Quantity) >= 20
ORDER BY MarginPct DESC;
GO

/* ========================= STEPS 8–9 : BRANCH & REGION =================== */

/* STEP 8 — Branch leaderboard. */
SELECT
    BranchName,
    COUNT(DISTINCT OrderID)                 AS Orders,
    CAST(SUM(NetRevenue)  AS DECIMAL(18,2)) AS NetRevenue,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2)) AS GrossProfit,
    CAST(SUM(NetRevenue) / COUNT(DISTINCT OrderID) AS DECIMAL(18,2)) AS AvgOrderValue
FROM rpt.vw_SalesLines
WHERE OrderStatus = 'Completed'
GROUP BY BranchName
ORDER BY NetRevenue DESC;
GO

/* STEP 9 — Regional contribution. */
SELECT
    Region,
    COUNT(DISTINCT BranchName)              AS Branches,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))  AS NetRevenue,
    CAST(100.0 * SUM(NetRevenue) / SUM(SUM(NetRevenue)) OVER () AS DECIMAL(10,2)) AS RegionSharePct
FROM rpt.vw_SalesLines
WHERE OrderStatus = 'Completed'
GROUP BY Region
ORDER BY NetRevenue DESC;
GO

/* ======================= STEPS 10–14 : CUSTOMERS & RFM =================== */

/* STEP 10 — Top 10 customers by net revenue. */
SELECT TOP 10
    CustomerID, CustomerName,
    COUNT(DISTINCT OrderID)                 AS Orders,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))  AS NetRevenue
FROM rpt.vw_SalesLines
WHERE OrderStatus = 'Completed'
GROUP BY CustomerID, CustomerName
ORDER BY NetRevenue DESC
OPTION (MAX_GRANT_PERCENT = 1);
GO

/* STEP 11 — Customer order-frequency distribution. */
SELECT
    CASE WHEN Orders = 1 THEN '1 order'
         WHEN Orders BETWEEN 2 AND 3 THEN '2–3 orders'
         WHEN Orders BETWEEN 4 AND 6 THEN '4–6 orders'
         WHEN Orders BETWEEN 7 AND 10 THEN '7–10 orders'
         ELSE '11+ orders' END AS FrequencyBand,
    COUNT(*) AS Customers
FROM (
    SELECT CustomerID, COUNT(DISTINCT OrderID) AS Orders
    FROM rpt.vw_SalesLines
    WHERE OrderStatus = 'Completed'
    GROUP BY CustomerID
) f
GROUP BY CASE WHEN Orders = 1 THEN '1 order'
         WHEN Orders BETWEEN 2 AND 3 THEN '2–3 orders'
         WHEN Orders BETWEEN 4 AND 6 THEN '4–6 orders'
         WHEN Orders BETWEEN 7 AND 10 THEN '7–10 orders'
         ELSE '11+ orders' END
ORDER BY Customers DESC;
GO

/* STEP 12 — RFM segmentation (NTILE quintiles, 5 = best). */
WITH base AS (
    SELECT CustomerID, CustomerName,
           DATEDIFF(DAY, MAX(OrderDate), (SELECT MAX(OrderDate) FROM rpt.vw_SalesLines WHERE OrderStatus = 'Completed')) AS RecencyDays,
           COUNT(DISTINCT OrderID) AS Frequency,
           SUM(NetRevenue)         AS Monetary
    FROM rpt.vw_SalesLines
    WHERE OrderStatus = 'Completed'
    GROUP BY CustomerID, CustomerName
),
scored AS (
    SELECT *,
           6 - NTILE(5) OVER (ORDER BY RecencyDays ASC, CustomerID ASC) AS R_Score,
           NTILE(5) OVER (ORDER BY Frequency ASC, CustomerID ASC)       AS F_Score,
           NTILE(5) OVER (ORDER BY Monetary ASC, CustomerID ASC)        AS M_Score
    FROM base
)
SELECT
    CASE WHEN R_Score >= 4 AND F_Score >= 4 AND M_Score >= 4 THEN 'Champions'
         WHEN R_Score >= 3 AND F_Score >= 3 THEN 'Loyal'
         WHEN R_Score >= 4 AND F_Score <= 2 THEN 'New / Promising'
         WHEN R_Score <= 2 AND F_Score >= 3 THEN 'At Risk'
         WHEN R_Score <= 2 AND F_Score <= 2 THEN 'Hibernating'
         ELSE 'Needs Attention' END AS Segment,
    COUNT(*) AS Customers,
    CAST(AVG(Monetary) AS DECIMAL(18,2)) AS AvgMonetary,
    CAST(SUM(Monetary) AS DECIMAL(18,2)) AS TotalRevenue
FROM scored
GROUP BY CASE WHEN R_Score >= 4 AND F_Score >= 4 AND M_Score >= 4 THEN 'Champions'
         WHEN R_Score >= 3 AND F_Score >= 3 THEN 'Loyal'
         WHEN R_Score >= 4 AND F_Score <= 2 THEN 'New / Promising'
         WHEN R_Score <= 2 AND F_Score >= 3 THEN 'At Risk'
         WHEN R_Score <= 2 AND F_Score <= 2 THEN 'Hibernating'
         ELSE 'Needs Attention' END
ORDER BY TotalRevenue DESC
OPTION (MAX_GRANT_PERCENT = 1);
GO

/* STEP 13 — One-time vs repeat customers. */
SELECT
    CASE WHEN Orders = 1 THEN 'One-time' ELSE 'Repeat' END AS CustomerType,
    COUNT(*) AS Customers,
    CAST(AVG(Monetary) AS DECIMAL(18,2)) AS AvgMonetary
FROM (
    SELECT CustomerID, COUNT(DISTINCT OrderID) AS Orders, SUM(NetRevenue) AS Monetary
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY CustomerID
) b
GROUP BY CASE WHEN Orders = 1 THEN 'One-time' ELSE 'Repeat' END;
GO

/* STEP 14 — Customer revenue concentration (top 10% share). */
WITH cust AS (
    SELECT CustomerID, SUM(NetRevenue) AS Revenue
    FROM rpt.vw_SalesLines WHERE OrderStatus='Completed'
    GROUP BY CustomerID
),
ranked AS (
    SELECT *,
           NTILE(10) OVER (ORDER BY Revenue DESC) AS Decile
    FROM cust
)
SELECT
    SUM(CASE WHEN Decile = 1 THEN 1 ELSE 0 END) AS Top10pctCustomers,
    CAST(SUM(CASE WHEN Decile = 1 THEN Revenue END) AS DECIMAL(18,2)) AS Top10pctRevenue,
    CAST(SUM(Revenue) AS DECIMAL(18,2))                               AS TotalRevenue,
    CAST(100.0 * SUM(CASE WHEN Decile = 1 THEN Revenue END) / SUM(Revenue) AS DECIMAL(10,2)) AS Top10pctShare
FROM ranked;
GO

/* ===================== STEPS 15–16 : PAYMENT & STATUS ==================== */

/* STEP 15 — Payment-method mix (Completed). */
SELECT
    PaymentMethod,
    COUNT(DISTINCT OrderID)                 AS Orders,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))  AS NetRevenue,
    CAST(SUM(NetRevenue) / NULLIF(COUNT(DISTINCT OrderID), 0) AS DECIMAL(18,2)) AS AvgOrderValue
FROM rpt.vw_SalesLines
WHERE OrderStatus = 'Completed'
GROUP BY PaymentMethod
ORDER BY NetRevenue DESC
OPTION (MAX_GRANT_PERCENT = 1);
GO

/* STEP 16 — Status × payment cross-tab (order counts). */
SELECT
    OrderStatus,
    SUM(CASE WHEN PaymentMethod='Bank Transfer' THEN 1 ELSE 0 END) AS [Bank Transfer],
    SUM(CASE WHEN PaymentMethod='Card'          THEN 1 ELSE 0 END) AS [Card],
    SUM(CASE WHEN PaymentMethod='Cash'          THEN 1 ELSE 0 END) AS [Cash],
    SUM(CASE WHEN PaymentMethod='Mobile Wallet' THEN 1 ELSE 0 END) AS [Mobile Wallet],
    SUM(CASE WHEN PaymentMethod='Ussd'          THEN 1 ELSE 0 END) AS [Ussd],
    COUNT(*) AS Total
FROM (SELECT DISTINCT OrderID, OrderStatus, PaymentMethod FROM rpt.vw_SalesLines) d
GROUP BY OrderStatus;
GO

/* ====================== STEPS 17–20 : RETURNS / CANCELLATIONS =========== */

/* STEP 17 — Status exposure: share of orders by status. */
SELECT
    OrderStatus,
    COUNT(DISTINCT OrderID) AS Orders,
    CAST(100.0 * COUNT(DISTINCT OrderID) / SUM(COUNT(DISTINCT OrderID)) OVER () AS DECIMAL(10,2)) AS SharePct
FROM rpt.vw_SalesLines
GROUP BY OrderStatus
ORDER BY Orders DESC;
GO

/* STEP 18 — Non-completed value exposure. */
SELECT
    OrderStatus,
    COUNT(DISTINCT OrderID)                 AS Orders,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))  AS ValueExposure
FROM rpt.vw_SalesLines
WHERE OrderStatus <> 'Completed'
GROUP BY OrderStatus;
GO

/* STEP 19 — Return rate by category. */
SELECT
    CategoryName,
    SUM(CASE WHEN OrderStatus='Returned' THEN 1 ELSE 0 END) AS ReturnedLines,
    COUNT(*)                                                AS AllLines,
    CAST(100.0 * SUM(CASE WHEN OrderStatus='Returned' THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(10,2)) AS ReturnRatePct
FROM rpt.vw_SalesLines
GROUP BY CategoryName
ORDER BY ReturnRatePct DESC;
GO

/* STEP 20 — Cancellation rate by branch. */
SELECT
    BranchName,
    COUNT(DISTINCT OrderID) AS AllOrders,
    COUNT(DISTINCT CASE WHEN OrderStatus='Cancelled' THEN OrderID END) AS CancelledOrders,
    CAST(100.0 * COUNT(DISTINCT CASE WHEN OrderStatus='Cancelled' THEN OrderID END)
         / COUNT(DISTINCT OrderID) AS DECIMAL(10,2)) AS CancelRatePct
FROM rpt.vw_SalesLines
GROUP BY BranchName
ORDER BY CancelRatePct DESC;
GO

/* =================== STEPS 21–22 : DEMOGRAPHICS & CITY =================== */

/* STEP 21 — Revenue by gender (Completed). */
SELECT
    Gender,
    COUNT(DISTINCT CustomerID)              AS Customers,
    COUNT(DISTINCT OrderID)                 AS Orders,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))  AS NetRevenue,
    CAST(SUM(NetRevenue) / NULLIF(COUNT(DISTINCT OrderID), 0) AS DECIMAL(18,2)) AS AvgOrderValue
FROM rpt.vw_SalesLines
WHERE OrderStatus = 'Completed'
GROUP BY Gender
ORDER BY NetRevenue DESC
OPTION (MAX_GRANT_PERCENT = 1);
GO

/* STEP 22 — Revenue by customer city (blank → Unknown City). */
SELECT TOP 15
    CustomerCity,
    COUNT(DISTINCT CustomerID)              AS Customers,
    CAST(SUM(NetRevenue) AS DECIMAL(18,2))  AS NetRevenue
FROM rpt.vw_SalesLines
WHERE OrderStatus = 'Completed'
GROUP BY CustomerCity
ORDER BY NetRevenue DESC
OPTION (MAX_GRANT_PERCENT = 1);
GO
