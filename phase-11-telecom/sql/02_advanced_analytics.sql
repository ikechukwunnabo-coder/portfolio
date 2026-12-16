USE TelecomAnalytics;
GO
SET NOCOUNT ON;
GO
/* STEP 25: Tickets vs churn (monthly) */
SELECT d.Year,d.Month, SUM(f.SupportTickets) AS Tickets, SUM(f.ChurnFlag) AS Churned
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 26: High-ticket subscribers */
SELECT TOP 20 s.SubscriberCode, SUM(f.SupportTickets) AS Tickets, SUM(f.NetworkOutageCount) AS Outages, MAX(f.ChurnFlag) AS Churned
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimSubscriber s ON f.SubscriberID=s.SubscriberID
GROUP BY s.SubscriberCode ORDER BY Tickets DESC;
GO
/* STEP 27: ARPU trend by plan */
SELECT d.Year,d.Month,p.PlanName, AVG(f.ARPUUsd) AS ARPUUsd
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
GROUP BY d.Year,d.Month,p.PlanName ORDER BY d.Year,d.Month,p.PlanName;
GO
/* STEP 28: Subscriber growth by join month */
SELECT DATEFROMPARTS(YEAR(s.JoinDate),MONTH(s.JoinDate),1) AS JoinMonth, COUNT(*) AS NewSubscribers
FROM dbo.DimSubscriber s GROUP BY DATEFROMPARTS(YEAR(s.JoinDate),MONTH(s.JoinDate),1) ORDER BY JoinMonth;
GO
/* STEP 29: Churned vs retained revenue */
SELECT CASE WHEN f.ChurnFlag=1 THEN 'Churned month' ELSE 'Retained month' END AS Status,
       COUNT(*) AS SubscriberMonths, SUM(f.RevenueUsd) AS RevenueUsd, AVG(f.ARPUUsd) AS ARPUUsd
FROM dbo.FactSubscriberMonthly f GROUP BY CASE WHEN f.ChurnFlag=1 THEN 'Churned month' ELSE 'Retained month' END;
GO
/* STEP 30: Usage overage proxy by plan */
SELECT p.PlanName,
       SUM(CASE WHEN f.DataUsageGb > p.DataAllowanceGb THEN 1 ELSE 0 END) AS OverageSubMonths,
       COUNT(*) AS SubscriberMonths
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
GROUP BY p.PlanName ORDER BY OverageSubMonths DESC;
GO
/* STEP 31: Region revenue per subscriber-month */
SELECT r.Region, SUM(f.RevenueUsd)/COUNT(*) AS RevenuePerSubMonth
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimRegion r ON f.RegionID=r.RegionID
GROUP BY r.Region ORDER BY RevenuePerSubMonth DESC;
GO
/* STEP 32: Top cities by revenue */
SELECT r.City,r.Region,SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimRegion r ON f.RegionID=r.RegionID
GROUP BY r.City,r.Region ORDER BY RevenueUsd DESC;
GO
/* STEP 33: Service quality score proxy by region */
SELECT r.Region, AVG(n.AvailabilityPct) AS AvgAvailabilityPct, AVG(n.AvgLatencyMs) AS AvgLatencyMs, AVG(n.PacketLossPct) AS AvgPacketLossPct
FROM dbo.FactNetworkDaily n JOIN dbo.DimRegion r ON n.RegionID=r.RegionID
GROUP BY r.Region ORDER BY AvgAvailabilityPct DESC;
GO
/* STEP 34: Monthly churn count */
SELECT d.Year,d.Month, SUM(f.ChurnFlag) AS ChurnedSubscribers
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 35: Cumulative churn */
SELECT d.Year,d.Month, SUM(SUM(f.ChurnFlag)) OVER (ORDER BY d.Year,d.Month) AS CumulativeChurn
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 36: Plan mix by month */
SELECT d.Year,d.Month,p.PlanName, COUNT(*) AS SubscriberMonths
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
GROUP BY d.Year,d.Month,p.PlanName ORDER BY d.Year,d.Month,p.PlanName;
GO
/* STEP 37: Revenue by month and segment */
SELECT d.Year,d.Month,s.Segment, SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey JOIN dbo.DimSubscriber s ON f.SubscriberID=s.SubscriberID
GROUP BY d.Year,d.Month,s.Segment ORDER BY d.Year,d.Month,s.Segment;
GO
/* STEP 38: Data usage distribution buckets */
SELECT CASE WHEN f.DataUsageGb < 10 THEN '<10 GB' WHEN f.DataUsageGb < 30 THEN '10-29 GB' WHEN f.DataUsageGb < 60 THEN '30-59 GB' WHEN f.DataUsageGb < 100 THEN '60-99 GB' ELSE '100+ GB' END AS UsageBucket,
       COUNT(*) AS SubscriberMonths
FROM dbo.FactSubscriberMonthly f
GROUP BY CASE WHEN f.DataUsageGb < 10 THEN '<10 GB' WHEN f.DataUsageGb < 30 THEN '10-29 GB' WHEN f.DataUsageGb < 60 THEN '30-59 GB' WHEN f.DataUsageGb < 100 THEN '60-99 GB' ELSE '100+ GB' END
ORDER BY SubscriberMonths DESC;
GO
/* STEP 39: Churn risk proxy (high tickets/outages) */
SELECT CASE WHEN f.SupportTickets>=2 OR f.NetworkOutageCount>=2 THEN 'High risk' WHEN f.SupportTickets=1 OR f.NetworkOutageCount=1 THEN 'Medium risk' ELSE 'Low risk' END AS RiskBucket,
       COUNT(*) AS SubscriberMonths, SUM(f.ChurnFlag) AS Churned, AVG(CAST(f.ChurnFlag AS float))*100.0 AS ChurnRatePct
FROM dbo.FactSubscriberMonthly f
GROUP BY CASE WHEN f.SupportTickets>=2 OR f.NetworkOutageCount>=2 THEN 'High risk' WHEN f.SupportTickets=1 OR f.NetworkOutageCount=1 THEN 'Medium risk' ELSE 'Low risk' END
ORDER BY ChurnRatePct DESC;
GO
/* STEP 40: Region availability vs churn */
SELECT r.Region, AVG(f.NetworkOutageCount) AS AvgOutages, AVG(CAST(f.ChurnFlag AS float))*100.0 AS ChurnRatePct
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimRegion r ON f.RegionID=r.RegionID
GROUP BY r.Region ORDER BY ChurnRatePct DESC;
GO
/* STEP 41: Best revenue months */
SELECT TOP 10 d.Year,d.Month,d.MonthName,SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month,d.MonthName ORDER BY RevenueUsd DESC;
GO
/* STEP 42: Worst churn months */
SELECT TOP 10 d.Year,d.Month,d.MonthName,SUM(f.ChurnFlag) AS Churned, AVG(CAST(f.ChurnFlag AS float))*100.0 AS ChurnRatePct
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month,d.MonthName ORDER BY ChurnRatePct DESC;
GO
/* STEP 43: Network worst regions by packet loss */
SELECT TOP 10 r.Region, AVG(n.PacketLossPct) AS AvgPacketLossPct, AVG(n.AvgLatencyMs) AS AvgLatencyMs
FROM dbo.FactNetworkDaily n JOIN dbo.DimRegion r ON n.RegionID=r.RegionID
GROUP BY r.Region ORDER BY AvgPacketLossPct DESC;
GO
/* STEP 44: Customer lifetime months proxy */
SELECT s.Segment, AVG(months.Mths) AS AvgMonths
FROM (SELECT SubscriberID, COUNT(*) AS Mths FROM dbo.FactSubscriberMonthly GROUP BY SubscriberID) months
JOIN dbo.DimSubscriber s ON months.SubscriberID=s.SubscriberID
GROUP BY s.Segment ORDER BY AvgMonths DESC;
GO
/* STEP 45: ARPU by region and plan */
SELECT r.Region,p.PlanName, AVG(f.ARPUUsd) AS ARPUUsd
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimRegion r ON f.RegionID=r.RegionID JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
GROUP BY r.Region,p.PlanName ORDER BY r.Region,ARPUUsd DESC;
GO
/* STEP 46: DQ - null/invalid checks */
SELECT SUM(CASE WHEN SubscriberID IS NULL THEN 1 ELSE 0 END) AS NullSubscriber,
       SUM(CASE WHEN RevenueUsd < 0 THEN 1 ELSE 0 END) AS NegativeRevenue,
       SUM(CASE WHEN DataUsageGb < 0 THEN 1 ELSE 0 END) AS NegativeUsage
FROM dbo.FactSubscriberMonthly;
GO
/* STEP 47: DQ - orphan refs */
SELECT SUM(CASE WHEN s.SubscriberID IS NULL THEN 1 ELSE 0 END) AS OrphanSubscriber,
       SUM(CASE WHEN p.PlanID IS NULL THEN 1 ELSE 0 END) AS OrphanPlan
FROM dbo.FactSubscriberMonthly f
LEFT JOIN dbo.DimSubscriber s ON f.SubscriberID=s.SubscriberID
LEFT JOIN dbo.DimPlan p ON f.PlanID=p.PlanID;
GO
/* STEP 48: KPI control totals */
SELECT COUNT(*) AS SubscriberMonths,
       COUNT(DISTINCT SubscriberID) AS Subscribers,
       SUM(RevenueUsd) AS RevenueUsd,
       AVG(ARPUUsd) AS ARPUUsd,
       SUM(ChurnFlag) AS Churned,
       AVG(CAST(ChurnFlag AS float))*100.0 AS ChurnRatePct
FROM dbo.FactSubscriberMonthly;
GO
