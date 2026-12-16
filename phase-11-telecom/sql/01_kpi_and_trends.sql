USE TelecomAnalytics;
GO
SET NOCOUNT ON;
GO
/* STEP 1: Monthly active subscribers and churn */
SELECT d.Year,d.Month,d.MonthName,
       COUNT(DISTINCT f.SubscriberID) AS ActiveSubscribers,
       SUM(f.ChurnFlag) AS ChurnedSubscribers,
       AVG(CAST(f.ChurnFlag AS float))*100.0 AS ChurnRatePct
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month,d.MonthName ORDER BY d.Year,d.Month;
GO
/* STEP 2: Monthly revenue and ARPU */
SELECT d.Year,d.Month,d.MonthName,
       SUM(f.RevenueUsd) AS RevenueUsd,
       AVG(f.ARPUUsd) AS ARPUUsd
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month,d.MonthName ORDER BY d.Year,d.Month;
GO
/* STEP 3: Monthly data usage */
SELECT d.Year,d.Month,d.MonthName,
       SUM(f.DataUsageGb) AS DataUsageGb,
       AVG(f.DataUsageGb) AS AvgDataUsageGb
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month,d.MonthName ORDER BY d.Year,d.Month;
GO
/* STEP 4: Revenue by plan */
SELECT p.PlanName, SUM(f.RevenueUsd) AS RevenueUsd, COUNT(*) AS SubscriberMonths, AVG(f.ARPUUsd) AS ARPUUsd
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
GROUP BY p.PlanName ORDER BY RevenueUsd DESC;
GO
/* STEP 5: Churn rate by plan */
SELECT p.PlanName,
       SUM(f.ChurnFlag) AS Churned,
       COUNT(*) AS SubscriberMonths,
       AVG(CAST(f.ChurnFlag AS float))*100.0 AS ChurnRatePct
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
GROUP BY p.PlanName ORDER BY ChurnRatePct DESC;
GO
/* STEP 6: Revenue by region */
SELECT r.Region,r.City,SUM(f.RevenueUsd) AS RevenueUsd, COUNT(DISTINCT f.SubscriberID) AS Subscribers
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimRegion r ON f.RegionID=r.RegionID
GROUP BY r.Region,r.City ORDER BY RevenueUsd DESC;
GO
/* STEP 7: Churn by region */
SELECT r.Region, SUM(f.ChurnFlag) AS Churned, COUNT(*) AS SubscriberMonths,
       AVG(CAST(f.ChurnFlag AS float))*100.0 AS ChurnRatePct
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimRegion r ON f.RegionID=r.RegionID
GROUP BY r.Region ORDER BY ChurnRatePct DESC;
GO
/* STEP 8: Data usage by plan */
SELECT p.PlanName, AVG(f.DataUsageGb) AS AvgDataUsageGb, SUM(f.DataUsageGb) AS TotalDataUsageGb
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
GROUP BY p.PlanName ORDER BY AvgDataUsageGb DESC;
GO
/* STEP 9: Voice/SMS usage by plan */
SELECT p.PlanName, AVG(f.VoiceMins) AS AvgVoiceMins, AVG(f.SMS) AS AvgSMS
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
GROUP BY p.PlanName ORDER BY AvgVoiceMins DESC;
GO
/* STEP 10: Network outages by region-month */
SELECT d.Year,d.Month,r.Region, SUM(f.NetworkOutageCount) AS Outages, SUM(f.SupportTickets) AS Tickets
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey JOIN dbo.DimRegion r ON f.RegionID=r.RegionID
GROUP BY d.Year,d.Month,r.Region ORDER BY d.Year,d.Month,r.Region;
GO
/* STEP 11: Support tickets by plan */
SELECT p.PlanName, SUM(f.SupportTickets) AS Tickets, AVG(f.SupportTickets) AS AvgTicketsPerSubMonth
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
GROUP BY p.PlanName ORDER BY Tickets DESC;
GO
/* STEP 12: ARPU by segment */
SELECT s.Segment, AVG(f.ARPUUsd) AS ARPUUsd, SUM(f.RevenueUsd) AS RevenueUsd, COUNT(DISTINCT f.SubscriberID) AS Subscribers
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimSubscriber s ON f.SubscriberID=s.SubscriberID
GROUP BY s.Segment ORDER BY RevenueUsd DESC;
GO
/* STEP 13: Churn by segment */
SELECT s.Segment, SUM(f.ChurnFlag) AS Churned, AVG(CAST(f.ChurnFlag AS float))*100.0 AS ChurnRatePct
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimSubscriber s ON f.SubscriberID=s.SubscriberID
GROUP BY s.Segment ORDER BY ChurnRatePct DESC;
GO
/* STEP 14: High usage subscribers */
SELECT TOP 20 s.SubscriberCode,p.PlanName, SUM(f.DataUsageGb) AS DataUsageGb, SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimSubscriber s ON f.SubscriberID=s.SubscriberID JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
GROUP BY s.SubscriberCode,p.PlanName ORDER BY DataUsageGb DESC;
GO
/* STEP 15: Churned subscribers by last plan */
SELECT p.PlanName, COUNT(DISTINCT f.SubscriberID) AS ChurnedSubscribers
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimPlan p ON f.PlanID=p.PlanID
WHERE f.ChurnFlag=1 GROUP BY p.PlanName ORDER BY ChurnedSubscribers DESC;
GO
/* STEP 16: Revenue contribution by region share */
SELECT r.Region, SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimRegion r ON f.RegionID=r.RegionID
GROUP BY r.Region ORDER BY RevenueUsd DESC;
GO
/* STEP 17: Monthly network availability by region */
SELECT d.Year,d.Month,r.Region, AVG(n.AvailabilityPct) AS AvgAvailabilityPct
FROM dbo.FactNetworkDaily n JOIN dbo.DimDate d ON n.DateKey=d.DateKey JOIN dbo.DimRegion r ON n.RegionID=r.RegionID
GROUP BY d.Year,d.Month,r.Region ORDER BY d.Year,d.Month,r.Region;
GO
/* STEP 18: Average latency by region */
SELECT r.Region, AVG(n.AvgLatencyMs) AS AvgLatencyMs, AVG(n.PacketLossPct) AS AvgPacketLossPct
FROM dbo.FactNetworkDaily n JOIN dbo.DimRegion r ON n.RegionID=r.RegionID
GROUP BY r.Region ORDER BY AvgLatencyMs DESC;
GO
/* STEP 19: Dropped calls by region */
SELECT r.Region, SUM(n.DroppedCalls) AS DroppedCalls, AVG(n.AvailabilityPct) AS AvgAvailabilityPct
FROM dbo.FactNetworkDaily n JOIN dbo.DimRegion r ON n.RegionID=r.RegionID
GROUP BY r.Region ORDER BY DroppedCalls DESC;
GO
/* STEP 20: Worst availability days */
SELECT TOP 15 d.FullDate,r.Region,n.AvailabilityPct,n.AvgLatencyMs,n.PacketLossPct
FROM dbo.FactNetworkDaily n JOIN dbo.DimDate d ON n.DateKey=d.DateKey JOIN dbo.DimRegion r ON n.RegionID=r.RegionID
ORDER BY n.AvailabilityPct ASC, n.PacketLossPct DESC;
GO
/* STEP 21: Monthly dropped calls */
SELECT d.Year,d.Month, SUM(n.DroppedCalls) AS DroppedCalls
FROM dbo.FactNetworkDaily n JOIN dbo.DimDate d ON n.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 22: Availability trend monthly */
SELECT d.Year,d.Month, AVG(n.AvailabilityPct) AS AvgAvailabilityPct, AVG(n.AvgLatencyMs) AS AvgLatencyMs
FROM dbo.FactNetworkDaily n JOIN dbo.DimDate d ON n.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 23: Packet loss trend monthly */
SELECT d.Year,d.Month, AVG(n.PacketLossPct) AS AvgPacketLossPct
FROM dbo.FactNetworkDaily n JOIN dbo.DimDate d ON n.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 24: Outages vs churn (monthly) */
SELECT d.Year,d.Month, SUM(f.NetworkOutageCount) AS Outages, SUM(f.ChurnFlag) AS Churned
FROM dbo.FactSubscriberMonthly f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
