/* Phase 14 — Marketing & Customer Intelligence
   Steps 01-24: spend efficiency, acquisition, retention, customer value
   Assumes CSVs in ./data loaded as typed tables (see README). */

-- STEP 01 — Monthly advertising spend trend
SELECT d.Year, d.Month, d.MonthName, SUM(f.SpendUsd) AS SpendUsd
FROM FactAdSpend f JOIN DimDate d ON d.DateKey = f.DateKey
GROUP BY d.Year, d.Month, d.MonthName ORDER BY d.Year, d.Month;

-- STEP 02 — Monthly impressions, clicks and CTR
SELECT d.Year, d.Month, SUM(f.Impressions) AS Impressions, SUM(f.Clicks) AS Clicks,
       100.0 * SUM(f.Clicks) / NULLIF(SUM(f.Impressions), 0) AS CtrPct
FROM FactAdSpend f JOIN DimDate d ON d.DateKey = f.DateKey
GROUP BY d.Year, d.Month ORDER BY d.Year, d.Month;

-- STEP 03 — Spend by channel
SELECT c.ChannelName, SUM(f.SpendUsd) AS SpendUsd
FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
JOIN DimChannel c ON c.ChannelID = cp.ChannelID
GROUP BY c.ChannelName ORDER BY SpendUsd DESC;

-- STEP 04 — ROAS by channel
SELECT c.ChannelName, SUM(f.SpendUsd) AS SpendUsd, SUM(s.RevenueUsd) AS RevenueUsd,
       SUM(s.RevenueUsd) / NULLIF(SUM(f.SpendUsd), 0) AS Roas
FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
JOIN DimChannel c ON c.ChannelID = cp.ChannelID
LEFT JOIN FactSale s ON s.ChannelID = c.ChannelID
GROUP BY c.ChannelName ORDER BY Roas DESC;

-- STEP 05 — CPC and CPM by channel
SELECT c.ChannelName, SUM(f.SpendUsd) AS SpendUsd,
       SUM(f.SpendUsd) / NULLIF(SUM(f.Clicks), 0) AS Cpc,
       1000.0 * SUM(f.SpendUsd) / NULLIF(SUM(f.Impressions), 0) AS Cpm
FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
JOIN DimChannel c ON c.ChannelID = cp.ChannelID
GROUP BY c.ChannelName ORDER BY Cpc;

-- STEP 06 — Monthly leads by channel
SELECT d.Year, d.Month, c.ChannelName, COUNT(*) AS Leads
FROM FactLead l JOIN DimDate d ON d.DateKey = l.DateKey
JOIN DimChannel c ON c.ChannelID = l.ChannelID
GROUP BY d.Year, d.Month, c.ChannelName ORDER BY d.Year, d.Month, Leads DESC;

-- STEP 07 — Conversion rate by channel
SELECT c.ChannelName, COUNT(*) AS Leads, SUM(l.ConvertedFlag) AS Conversions,
       100.0 * SUM(l.ConvertedFlag) / COUNT(*) AS ConversionRatePct
FROM FactLead l JOIN DimChannel c ON c.ChannelID = l.ChannelID
GROUP BY c.ChannelName ORDER BY ConversionRatePct DESC;

-- STEP 08 — Cost per acquisition (CPA) by channel
SELECT c.ChannelName, SUM(f.SpendUsd) AS SpendUsd,
       (SELECT COUNT(*) FROM FactSale s WHERE s.ChannelID = c.ChannelID) AS Conversions,
       SUM(f.SpendUsd) / NULLIF((SELECT COUNT(*) FROM FactSale s WHERE s.ChannelID = c.ChannelID), 0) AS Cpa
FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
JOIN DimChannel c ON c.ChannelID = cp.ChannelID
GROUP BY c.ChannelName ORDER BY Cpa;

-- STEP 09 — Campaign performance summary
SELECT cp.CampaignID, cp.CampaignName, c.ChannelName, cp.Objective,
       SUM(f.SpendUsd) AS SpendUsd, SUM(f.Impressions) AS Impressions, SUM(f.Clicks) AS Clicks,
       SUM(f.SpendUsd) / NULLIF(SUM(f.Clicks), 0) AS Cpc
FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
JOIN DimChannel c ON c.ChannelID = cp.ChannelID
GROUP BY cp.CampaignID, cp.CampaignName, c.ChannelName, cp.Objective
ORDER BY SpendUsd DESC;

-- STEP 10 — Top campaigns by ROAS
SELECT TOP 5 cp.CampaignName, c.ChannelName, SUM(f.SpendUsd) AS SpendUsd, SUM(s.RevenueUsd) AS RevenueUsd,
       SUM(s.RevenueUsd) / NULLIF(SUM(f.SpendUsd), 0) AS Roas
FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
JOIN DimChannel c ON c.ChannelID = cp.ChannelID
JOIN FactSale s ON s.CampaignID = cp.CampaignID
GROUP BY cp.CampaignName, c.ChannelName ORDER BY Roas DESC;

-- STEP 11 — Bottom campaigns by ROAS
SELECT TOP 5 cp.CampaignName, c.ChannelName, SUM(f.SpendUsd) AS SpendUsd, SUM(s.RevenueUsd) AS RevenueUsd,
       SUM(s.RevenueUsd) / NULLIF(SUM(f.SpendUsd), 0) AS Roas
FROM FactAdSpend f JOIN DimCampaign cp ON cp.CampaignID = f.CampaignID
JOIN DimChannel c ON c.ChannelID = cp.ChannelID
JOIN FactSale s ON s.CampaignID = cp.CampaignID
GROUP BY cp.CampaignName, c.ChannelName ORDER BY Roas ASC;

-- STEP 12 — Monthly conversions and revenue
SELECT d.Year, d.Month, COUNT(*) AS Orders, SUM(s.RevenueUsd) AS RevenueUsd
FROM FactSale s JOIN DimDate d ON d.DateKey = s.DateKey
GROUP BY d.Year, d.Month ORDER BY d.Year, d.Month;

-- STEP 13 — Average order value (overall)
SELECT COUNT(*) AS Orders, SUM(RevenueUsd) AS RevenueUsd, AVG(RevenueUsd) AS AvgOrderValue
FROM FactSale;

-- STEP 14 — Average order value by channel
SELECT c.ChannelName, COUNT(*) AS Orders, SUM(s.RevenueUsd) AS RevenueUsd,
       AVG(s.RevenueUsd) AS AvgOrderValue
FROM FactSale s JOIN DimChannel c ON c.ChannelID = s.ChannelID
GROUP BY c.ChannelName ORDER BY AvgOrderValue DESC;

-- STEP 15 — Customer acquisition by channel (first purchase)
WITH f AS (
  SELECT CustomerID, MIN(SaleDate) AS FirstSale FROM FactSale GROUP BY CustomerID
)
SELECT c.ChannelName, COUNT(*) AS NewCustomers
FROM f JOIN FactSale s ON s.CustomerID = f.CustomerID AND s.SaleDate = f.FirstSale
JOIN DimChannel c ON c.ChannelID = s.ChannelID
GROUP BY c.ChannelName ORDER BY NewCustomers DESC;

-- STEP 16 — Customer acquisition by month
WITH f AS (
  SELECT CustomerID, MIN(SaleDate) AS FirstSale FROM FactSale GROUP BY CustomerID
)
SELECT YEAR(FirstSale) AS Year, MONTH(FirstSale) AS Month, COUNT(*) AS NewCustomers
FROM f GROUP BY YEAR(FirstSale), MONTH(FirstSale) ORDER BY Year, Month;

-- STEP 17 — New customers by segment
WITH f AS (
  SELECT CustomerID, MIN(SaleDate) AS FirstSale FROM FactSale GROUP BY CustomerID
)
SELECT cu.Segment, COUNT(*) AS NewCustomers
FROM f JOIN DimCustomer cu ON cu.CustomerID = f.CustomerID
GROUP BY cu.Segment ORDER BY NewCustomers DESC;

-- STEP 18 — Monthly retention rate
WITH m AS (
  SELECT DateKey, COUNT(*) AS Active FROM FactCustomerMonthly WHERE ActiveFlag = 1 GROUP BY DateKey
), r AS (
  SELECT DateKey, Active, LAG(Active) OVER (ORDER BY DateKey) AS PrevActive FROM m
)
SELECT DateKey, Active, PrevActive, 100.0 * Active / NULLIF(PrevActive, 0) AS RetentionRatePct
FROM r ORDER BY DateKey;

-- STEP 19 — Monthly churn rate
WITH m AS (
  SELECT DateKey, COUNT(*) AS Active FROM FactCustomerMonthly WHERE ActiveFlag = 1 GROUP BY DateKey
), r AS (
  SELECT DateKey, Active, LAG(Active) OVER (ORDER BY DateKey) AS PrevActive FROM m
)
SELECT DateKey, 100.0 - 100.0 * Active / NULLIF(PrevActive, 0) AS ChurnRatePct
FROM r ORDER BY DateKey;

-- STEP 20 — Repeat purchase rate
WITH o AS (SELECT CustomerID, COUNT(*) AS Orders FROM FactSale GROUP BY CustomerID)
SELECT COUNT(*) AS Customers, SUM(CASE WHEN Orders > 1 THEN 1 ELSE 0 END) AS RepeatCustomers,
       100.0 * SUM(CASE WHEN Orders > 1 THEN 1 ELSE 0 END) / COUNT(*) AS RepeatRatePct
FROM o;

-- STEP 21 — Revenue by customer segment
SELECT cu.Segment, COUNT(DISTINCT s.CustomerID) AS Customers, SUM(s.RevenueUsd) AS RevenueUsd
FROM FactSale s JOIN DimCustomer cu ON cu.CustomerID = s.CustomerID
GROUP BY cu.Segment ORDER BY RevenueUsd DESC;

-- STEP 22 — Customer lifetime value (CLV) proxy by channel
WITH f AS (
  SELECT CustomerID, MIN(SaleDate) AS FirstSale FROM FactSale GROUP BY CustomerID
), acq AS (
  SELECT f.CustomerID, s.ChannelID FROM f JOIN FactSale s
    ON s.CustomerID = f.CustomerID AND s.SaleDate = f.FirstSale
)
SELECT c.ChannelName, COUNT(DISTINCT s.CustomerID) AS Customers,
       SUM(s.RevenueUsd) AS RevenueUsd, SUM(s.RevenueUsd) / COUNT(DISTINCT s.CustomerID) AS ClvProxy
FROM FactSale s JOIN acq a ON a.CustomerID = s.CustomerID
JOIN DimChannel c ON c.ChannelID = a.ChannelID
GROUP BY c.ChannelName ORDER BY ClvProxy DESC;

-- STEP 23 — CLV by segment
SELECT cu.Segment, COUNT(DISTINCT s.CustomerID) AS Customers, SUM(s.RevenueUsd) AS RevenueUsd,
       SUM(s.RevenueUsd) / COUNT(DISTINCT s.CustomerID) AS ClvProxy
FROM FactSale s JOIN DimCustomer cu ON cu.CustomerID = s.CustomerID
GROUP BY cu.Segment ORDER BY ClvProxy DESC;

-- STEP 24 — Average lifetime months by channel
WITH f AS (
  SELECT CustomerID, MIN(SaleDate) AS FirstSale FROM FactSale GROUP BY CustomerID
), acq AS (
  SELECT f.CustomerID, s.ChannelID FROM f JOIN FactSale s
    ON s.CustomerID = f.CustomerID AND s.SaleDate = f.FirstSale
)
SELECT c.ChannelName, COUNT(DISTINCT cm.CustomerID) AS Customers,
       AVG(1.0 * cm.LifetimeMonths) AS AvgLifetimeMonths
FROM (SELECT CustomerID, COUNT(*) AS LifetimeMonths FROM FactCustomerMonthly GROUP BY CustomerID) cm
JOIN acq a ON a.CustomerID = cm.CustomerID
JOIN DimChannel c ON c.ChannelID = a.ChannelID
GROUP BY c.ChannelName ORDER BY AvgLifetimeMonths DESC;
