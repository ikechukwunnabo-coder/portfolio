/* Phase 14 — Marketing & Customer Intelligence
   Steps 25-48: concentration, cohorts, funnels, ratios, controls */

-- STEP 25 — Top customers by revenue
SELECT TOP 10 s.CustomerID, cu.CustomerCode, cu.Segment, COUNT(*) AS Orders, SUM(s.RevenueUsd) AS RevenueUsd
FROM FactSale s JOIN DimCustomer cu ON cu.CustomerID = s.CustomerID
GROUP BY s.CustomerID, cu.CustomerCode, cu.Segment ORDER BY RevenueUsd DESC;

-- STEP 26 — Revenue concentration (top decile share)
WITH c AS (SELECT CustomerID, SUM(RevenueUsd) AS Rev FROM FactSale GROUP BY CustomerID),
rk AS (SELECT Rev, NTILE(10) OVER (ORDER BY Rev DESC) AS Decile FROM c)
SELECT SUM(Rev) AS TotalRevenue, SUM(CASE WHEN Decile = 1 THEN Rev ELSE 0 END) AS TopDecileRevenue,
       100.0 * SUM(CASE WHEN Decile = 1 THEN Rev ELSE 0 END) / SUM(Rev) AS TopDecileSharePct
FROM rk;

-- STEP 27 — Cohort retention proxy (month 3)
WITH acq AS (
  SELECT CustomerID, DATEFROMPARTS(YEAR(MIN(SaleDate)), MONTH(MIN(SaleDate)), 1) AS CohortMonth
  FROM FactSale GROUP BY CustomerID
), base AS (
  SELECT CohortMonth, COUNT(*) AS CohortSize FROM acq GROUP BY CohortMonth
), m3 AS (
  SELECT a.CohortMonth, COUNT(DISTINCT cm.CustomerID) AS Retained
  FROM acq a JOIN FactCustomerMonthly cm ON cm.CustomerID = a.CustomerID
  WHERE cm.MonthStart = DATEADD(month, 3, a.CohortMonth)
  GROUP BY a.CohortMonth
)
SELECT b.CohortMonth, b.CohortSize, ISNULL(m3.Retained, 0) AS RetainedMonth3,
       100.0 * ISNULL(m3.Retained, 0) / b.CohortSize AS RetentionMonth3Pct
FROM base b LEFT JOIN m3 ON m3.CohortMonth = b.CohortMonth ORDER BY b.CohortMonth;

-- STEP 28 — Monthly active customers
SELECT d.Year, d.Month, COUNT(DISTINCT cm.CustomerID) AS ActiveCustomers
FROM FactCustomerMonthly cm JOIN DimDate d ON d.DateKey = cm.DateKey
WHERE cm.ActiveFlag = 1
GROUP BY d.Year, d.Month ORDER BY d.Year, d.Month;

-- STEP 29 — Lead-to-conversion funnel by channel
SELECT c.ChannelName, COUNT(*) AS Leads, SUM(l.ConvertedFlag) AS ConvertedLeads,
       (SELECT COUNT(*) FROM FactSale s WHERE s.ChannelID = c.ChannelID) AS Orders,
       100.0 * SUM(l.ConvertedFlag) / COUNT(*) AS LeadConversionPct
FROM FactLead l JOIN DimChannel c ON c.ChannelID = l.ChannelID
GROUP BY c.ChannelName ORDER BY LeadConversionPct DESC;

-- STEP 30 — Campaign conversion funnel
SELECT cp.CampaignName, COUNT(l.LeadID) AS Leads, SUM(l.ConvertedFlag) AS Conversions,
       COUNT(s.SaleID) AS Orders, SUM(s.RevenueUsd) AS RevenueUsd
FROM DimCampaign cp LEFT JOIN FactLead l ON l.CampaignID = cp.CampaignID
LEFT JOIN FactSale s ON s.CampaignID = cp.CampaignID
GROUP BY cp.CampaignName ORDER BY Orders DESC;

-- STEP 31 — Cost per lead by channel
SELECT c.ChannelName, SUM(f.SpendUsd) AS SpendUsd,
       (SELECT COUNT(*) FROM FactLead l WHERE l.ChannelID = c.ChannelID) AS Leads,
       SUM(f.SpendUsd) / NULLIF((SELECT COUNT(*) FROM FactLead l WHERE l.ChannelID = c.ChannelID), 0) AS CostPerLead
FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
JOIN DimChannel c ON c.ChannelID = cp.ChannelID
GROUP BY c.ChannelName ORDER BY CostPerLead;

-- STEP 32 — Cost per acquisition by campaign
SELECT cp.CampaignID, cp.CampaignName, SUM(f.SpendUsd) AS SpendUsd,
       COUNT(s.SaleID) AS Conversions,
       SUM(f.SpendUsd) / NULLIF(COUNT(s.SaleID), 0) AS Cpa
FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
LEFT JOIN FactSale s ON s.CampaignID = cp.CampaignID
GROUP BY cp.CampaignID, cp.CampaignName ORDER BY Cpa;

-- STEP 33 — Monthly ROAS
SELECT d.Year, d.Month, SUM(f.SpendUsd) AS SpendUsd,
       (SELECT SUM(s.RevenueUsd) FROM FactSale s JOIN DimDate ds ON ds.DateKey = s.DateKey
        WHERE ds.Year = d.Year AND ds.Month = d.Month) AS RevenueUsd
FROM FactAdSpend f JOIN DimDate d ON d.DateKey = f.DateKey
GROUP BY d.Year, d.Month ORDER BY d.Year, d.Month;

-- STEP 34 — Marketing spend share by channel
SELECT c.ChannelName, SUM(f.SpendUsd) AS SpendUsd,
       100.0 * SUM(f.SpendUsd) / (SELECT SUM(SpendUsd) FROM FactAdSpend) AS SpendSharePct
FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
JOIN DimChannel c ON c.ChannelID = cp.ChannelID
GROUP BY c.ChannelName ORDER BY SpendUsd DESC;

-- STEP 35 — Revenue by month
SELECT d.Year, d.Month, COUNT(*) AS Orders, SUM(s.RevenueUsd) AS RevenueUsd
FROM FactSale s JOIN DimDate d ON d.DateKey = s.DateKey
GROUP BY d.Year, d.Month ORDER BY d.Year, d.Month;

-- STEP 36 — Conversion rate trend
SELECT d.Year, d.Month,
       100.0 * SUM(l.ConvertedFlag) / NULLIF(COUNT(*), 0) AS LeadConversionPct
FROM FactLead l JOIN DimDate d ON d.DateKey = l.DateKey
GROUP BY d.Year, d.Month ORDER BY d.Year, d.Month;

-- STEP 37 — Customer acquisition cost (CAC) by channel
WITH f AS (
  SELECT CustomerID, MIN(SaleDate) AS FirstSale FROM FactSale GROUP BY CustomerID
), acq AS (
  SELECT f.CustomerID, s.ChannelID FROM f JOIN FactSale s
    ON s.CustomerID = f.CustomerID AND s.SaleDate = f.FirstSale
), news AS (
  SELECT ChannelID, COUNT(*) AS NewCustomers FROM acq GROUP BY ChannelID
), spend AS (
  SELECT cp.ChannelID, SUM(f.SpendUsd) AS SpendUsd
  FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
  GROUP BY cp.ChannelID
)
SELECT c.ChannelName, news.NewCustomers, spend.SpendUsd,
       spend.SpendUsd / NULLIF(news.NewCustomers, 0) AS Cac
FROM news JOIN spend ON spend.ChannelID = news.ChannelID
JOIN DimChannel c ON c.ChannelID = news.ChannelID ORDER BY Cac;

-- STEP 38 — CLV to CAC ratio by channel
WITH f AS (
  SELECT CustomerID, MIN(SaleDate) AS FirstSale FROM FactSale GROUP BY CustomerID
), acq AS (
  SELECT f.CustomerID, s.ChannelID FROM f JOIN FactSale s
    ON s.CustomerID = f.CustomerID AND s.SaleDate = f.FirstSale
), rev AS (
  SELECT a.ChannelID, SUM(s.RevenueUsd) AS RevenueUsd, COUNT(DISTINCT s.CustomerID) AS Customers
  FROM FactSale s JOIN acq a ON a.CustomerID = s.CustomerID GROUP BY a.ChannelID
), spend AS (
  SELECT cp.ChannelID, SUM(f.SpendUsd) AS SpendUsd
  FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID GROUP BY cp.ChannelID
), news AS (
  SELECT ChannelID, COUNT(*) AS NewCustomers FROM acq GROUP BY ChannelID
)
SELECT c.ChannelName,
       rev.RevenueUsd / rev.Customers AS Clv,
       spend.SpendUsd / NULLIF(news.NewCustomers, 0) AS Cac,
       (rev.RevenueUsd / rev.Customers) / NULLIF(spend.SpendUsd / NULLIF(news.NewCustomers, 0), 0) AS ClvCacRatio
FROM rev JOIN spend ON spend.ChannelID = rev.ChannelID
JOIN news ON news.ChannelID = rev.ChannelID
JOIN DimChannel c ON c.ChannelID = rev.ChannelID ORDER BY ClvCacRatio DESC;

-- STEP 39 — Customer count by acquisition channel
WITH f AS (
  SELECT CustomerID, MIN(SaleDate) AS FirstSale FROM FactSale GROUP BY CustomerID
)
SELECT c.ChannelName, COUNT(*) AS Customers
FROM f JOIN FactSale s ON s.CustomerID = f.CustomerID AND s.SaleDate = f.FirstSale
JOIN DimChannel c ON c.ChannelID = s.ChannelID
GROUP BY c.ChannelName ORDER BY Customers DESC;

-- STEP 40 — First-time vs repeat purchase revenue
WITH fo AS (
  SELECT CustomerID, MIN(SaleDate) AS FirstSale FROM FactSale GROUP BY CustomerID
)
SELECT CASE WHEN s.SaleDate = fo.FirstSale THEN 'First purchase' ELSE 'Repeat purchase' END AS PurchaseType,
       COUNT(*) AS Orders, SUM(s.RevenueUsd) AS RevenueUsd
FROM FactSale s JOIN fo ON fo.CustomerID = s.CustomerID
GROUP BY CASE WHEN s.SaleDate = fo.FirstSale THEN 'First purchase' ELSE 'Repeat purchase' END;

-- STEP 41 — Conversion rate by day of week
SELECT d.DayOfWeek, COUNT(*) AS Leads, SUM(l.ConvertedFlag) AS Conversions,
       100.0 * SUM(l.ConvertedFlag) / COUNT(*) AS ConversionRatePct
FROM FactLead l JOIN DimDate d ON d.DateKey = l.DateKey
GROUP BY d.DayOfWeek, d.DayOfWeekNum ORDER BY ConversionRatePct DESC;

-- STEP 42 — Top campaigns by conversions
SELECT TOP 5 cp.CampaignName, c.ChannelName, COUNT(s.SaleID) AS Conversions, SUM(s.RevenueUsd) AS RevenueUsd
FROM FactSale s JOIN DimCampaign cp ON cp.CampaignID = s.CampaignID
JOIN DimChannel c ON c.ChannelID = cp.ChannelID
GROUP BY cp.CampaignName, c.ChannelName ORDER BY Conversions DESC;

-- STEP 43 — Campaign budget utilization
SELECT cp.CampaignID, cp.CampaignName, cp.BudgetUsd,
       ISNULL(SUM(f.SpendUsd), 0) AS SpendUsd,
       100.0 * ISNULL(SUM(f.SpendUsd), 0) / NULLIF(cp.BudgetUsd, 0) AS UtilizationPct
FROM DimCampaign cp LEFT JOIN FactAdSpend f ON f.CampaignID = cp.CampaignID
GROUP BY cp.CampaignID, cp.CampaignName, cp.BudgetUsd ORDER BY UtilizationPct DESC;

-- STEP 44 — Customer segment performance
SELECT cu.Segment, COUNT(DISTINCT s.CustomerID) AS Customers, COUNT(*) AS Orders,
       SUM(s.RevenueUsd) AS RevenueUsd, AVG(s.RevenueUsd) AS AvgOrderValue
FROM FactSale s JOIN DimCustomer cu ON cu.CustomerID = s.CustomerID
GROUP BY cu.Segment ORDER BY RevenueUsd DESC;

-- STEP 45 — Retention by segment (average active months)
SELECT cu.Segment, COUNT(DISTINCT cm.CustomerID) AS Customers,
       AVG(1.0 * x.Months) AS AvgActiveMonths
FROM (SELECT CustomerID, COUNT(*) AS Months FROM FactCustomerMonthly GROUP BY CustomerID) x
JOIN DimCustomer cu ON cu.CustomerID = x.CustomerID
JOIN FactCustomerMonthly cm ON cm.CustomerID = x.CustomerID
GROUP BY cu.Segment ORDER BY AvgActiveMonths DESC;

-- STEP 46 — Data quality: null and invalid records
SELECT
  (SELECT COUNT(*) FROM FactAdSpend WHERE SpendUsd < 0 OR Impressions <= 0) AS BadSpendRows,
  (SELECT COUNT(*) FROM FactAdSpend WHERE Clicks > Impressions) AS BadClickRows,
  (SELECT COUNT(*) FROM FactSale WHERE RevenueUsd <= 0) AS BadSaleRows,
  (SELECT COUNT(*) FROM FactLead WHERE ConvertedFlag NOT IN (0, 1)) AS BadLeadRows;

-- STEP 47 — Data quality: orphan foreign keys
SELECT
  (SELECT COUNT(*) FROM FactSale s LEFT JOIN DimCustomer c ON c.CustomerID = s.CustomerID WHERE c.CustomerID IS NULL) AS OrphanSaleCustomer,
  (SELECT COUNT(*) FROM FactSale s LEFT JOIN DimCampaign c ON c.CampaignID = s.CampaignID WHERE c.CampaignID IS NULL) AS OrphanSaleCampaign,
  (SELECT COUNT(*) FROM FactLead l LEFT JOIN DimCampaign c ON c.CampaignID = l.CampaignID WHERE c.CampaignID IS NULL) AS OrphanLeadCampaign,
  (SELECT COUNT(*) FROM FactAdSpend f LEFT JOIN DimDate d ON d.DateKey = f.DateKey WHERE d.DateKey IS NULL) AS OrphanSpendDate;

-- STEP 48 — KPI control totals
SELECT
  (SELECT COUNT(*) FROM DimCustomer) AS Customers,
  (SELECT COUNT(*) FROM DimCampaign) AS Campaigns,
  (SELECT COUNT(*) FROM FactSale) AS Orders,
  (SELECT COUNT(*) FROM FactLead) AS Leads,
  (SELECT SUM(SpendUsd) FROM FactAdSpend) AS SpendUsd,
  (SELECT SUM(RevenueUsd) FROM FactSale) AS RevenueUsd,
  (SELECT SUM(RevenueUsd) FROM FactSale) / (SELECT SUM(SpendUsd) FROM FactAdSpend) AS Roas,
  (SELECT AVG(RevenueUsd) FROM FactSale) AS AvgOrderValue;
