USE LogisticsAnalytics;
GO
SET NOCOUNT ON;
GO
/* STEP 1: Monthly delivery volume and revenue */
SELECT d.Year, d.Month, d.MonthName,
       COUNT(f.DeliveryID) AS Deliveries,
       SUM(CASE WHEN f.DeliveryStatus='Delivered' THEN 1 ELSE 0 END) AS Delivered,
       SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month,d.MonthName ORDER BY d.Year,d.Month;
GO
/* STEP 2: Monthly on-time rate */
SELECT d.Year,d.Month,d.MonthName,
       AVG(CASE WHEN f.DeliveryStatus='Delivered' THEN CAST(f.OnTime AS float) END)*100.0 AS OnTimePct,
       SUM(CASE WHEN f.OnTime=0 AND f.DeliveryStatus='Delivered' THEN 1 ELSE 0 END) AS LateDeliveries
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month,d.MonthName ORDER BY d.Year,d.Month;
GO
/* STEP 3: Monthly fuel and operating cost */
SELECT d.Year,d.Month,d.MonthName,
       SUM(f.FuelCostUsd) AS FuelCostUsd,
       SUM(f.MaintenanceCostUsd) AS MaintenanceCostUsd,
       SUM(f.TollCostUsd) AS TollCostUsd,
       SUM(f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd) AS TotalOpsCostUsd
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month,d.MonthName ORDER BY d.Year,d.Month;
GO
/* STEP 4: Delivery status mix */
SELECT f.DeliveryStatus, COUNT(*) AS Deliveries, SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactDeliveries f GROUP BY f.DeliveryStatus ORDER BY Deliveries DESC;
GO
/* STEP 5: Revenue by warehouse */
SELECT w.WarehouseName,w.Region,SUM(f.RevenueUsd) AS RevenueUsd, COUNT(*) AS Deliveries
FROM dbo.FactDeliveries f JOIN dbo.DimWarehouse w ON f.WarehouseID=w.WarehouseID
GROUP BY w.WarehouseName,w.Region ORDER BY RevenueUsd DESC;
GO
/* STEP 6: On-time rate by warehouse */
SELECT w.WarehouseName,
       COUNT(*) AS Deliveries,
       AVG(CASE WHEN f.DeliveryStatus='Delivered' THEN CAST(f.OnTime AS float) END)*100.0 AS OnTimePct
FROM dbo.FactDeliveries f JOIN dbo.DimWarehouse w ON f.WarehouseID=w.WarehouseID
GROUP BY w.WarehouseName ORDER BY OnTimePct ASC;
GO
/* STEP 7: Cost per delivery by warehouse */
SELECT w.WarehouseName,
       SUM(f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd)/NULLIF(COUNT(*),0) AS CostPerDeliveryUsd
FROM dbo.FactDeliveries f JOIN dbo.DimWarehouse w ON f.WarehouseID=w.WarehouseID
GROUP BY w.WarehouseName ORDER BY CostPerDeliveryUsd DESC;
GO
/* STEP 8: Revenue by route */
SELECT r.RouteName, r.Region, SUM(f.RevenueUsd) AS RevenueUsd, COUNT(*) AS Deliveries
FROM dbo.FactDeliveries f JOIN dbo.DimRoute r ON f.RouteID=r.RouteID
GROUP BY r.RouteName,r.Region ORDER BY RevenueUsd DESC;
GO
/* STEP 9: Distance and fuel by route */
SELECT r.RouteName, AVG(f.DistanceKm) AS AvgDistanceKm, SUM(f.FuelLiters) AS FuelLiters, SUM(f.FuelCostUsd) AS FuelCostUsd
FROM dbo.FactDeliveries f JOIN dbo.DimRoute r ON f.RouteID=r.RouteID
GROUP BY r.RouteName ORDER BY FuelCostUsd DESC;
GO
/* STEP 10: Late deliveries by route */
SELECT TOP 10 r.RouteName,
       SUM(CASE WHEN f.OnTime=0 AND f.DeliveryStatus='Delivered' THEN 1 ELSE 0 END) AS LateDeliveries,
       COUNT(*) AS Deliveries,
       SUM(CASE WHEN f.OnTime=0 AND f.DeliveryStatus='Delivered' THEN 1 ELSE 0 END)*100.0/COUNT(*) AS LatePct
FROM dbo.FactDeliveries f JOIN dbo.DimRoute r ON f.RouteID=r.RouteID
GROUP BY r.RouteName ORDER BY LateDeliveries DESC;
GO
/* STEP 11: Fleet utilization by vehicle type */
SELECT v.VehicleType, COUNT(*) AS Deliveries, SUM(f.DistanceKm) AS TotalKm, SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactDeliveries f JOIN dbo.DimVehicle v ON f.VehicleID=v.VehicleID
GROUP BY v.VehicleType ORDER BY Deliveries DESC;
GO
/* STEP 12: Top vehicles by revenue */
SELECT TOP 10 v.VehicleCode,v.VehicleType,SUM(f.RevenueUsd) AS RevenueUsd,SUM(f.DistanceKm) AS Km
FROM dbo.FactDeliveries f JOIN dbo.DimVehicle v ON f.VehicleID=v.VehicleID
GROUP BY v.VehicleCode,v.VehicleType ORDER BY RevenueUsd DESC;
GO
/* STEP 13: Vehicle maintenance cost */
SELECT TOP 10 v.VehicleCode, SUM(f.MaintenanceCostUsd) AS MaintenanceCostUsd, COUNT(*) AS Deliveries
FROM dbo.FactDeliveries f JOIN dbo.DimVehicle v ON f.VehicleID=v.VehicleID
GROUP BY v.VehicleCode ORDER BY MaintenanceCostUsd DESC;
GO
/* STEP 14: Fuel efficiency by vehicle type */
SELECT v.VehicleType, SUM(f.DistanceKm)/NULLIF(SUM(f.FuelLiters),0) AS KmPerLiter, SUM(f.FuelCostUsd) AS FuelCostUsd
FROM dbo.FactDeliveries f JOIN dbo.DimVehicle v ON f.VehicleID=v.VehicleID
GROUP BY v.VehicleType ORDER BY KmPerLiter DESC;
GO
/* STEP 15: Driver delivery volume */
SELECT TOP 10 dr.DriverName, dr.Region, COUNT(*) AS Deliveries, SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactDeliveries f JOIN dbo.DimDriver dr ON f.DriverID=dr.DriverID
GROUP BY dr.DriverName,dr.Region ORDER BY Deliveries DESC;
GO
/* STEP 16: Driver on-time performance */
SELECT TOP 10 dr.DriverName,
       COUNT(*) AS Deliveries,
       AVG(CASE WHEN f.DeliveryStatus='Delivered' THEN CAST(f.OnTime AS float) END)*100.0 AS OnTimePct
FROM dbo.FactDeliveries f JOIN dbo.DimDriver dr ON f.DriverID=dr.DriverID
GROUP BY dr.DriverName HAVING COUNT(*)>=100 ORDER BY OnTimePct DESC;
GO
/* STEP 17: Driver late deliveries */
SELECT TOP 10 dr.DriverName,
       SUM(CASE WHEN f.OnTime=0 AND f.DeliveryStatus='Delivered' THEN 1 ELSE 0 END) AS LateDeliveries
FROM dbo.FactDeliveries f JOIN dbo.DimDriver dr ON f.DriverID=dr.DriverID
GROUP BY dr.DriverName ORDER BY LateDeliveries DESC;
GO
/* STEP 18: Customer segment revenue */
SELECT c.Segment, COUNT(*) AS Deliveries, SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactDeliveries f JOIN dbo.DimCustomer c ON f.CustomerID=c.CustomerID
GROUP BY c.Segment ORDER BY RevenueUsd DESC;
GO
/* STEP 19: Top customers by revenue */
SELECT TOP 10 c.CustomerName,c.Segment,SUM(f.RevenueUsd) AS RevenueUsd, COUNT(*) AS Deliveries
FROM dbo.FactDeliveries f JOIN dbo.DimCustomer c ON f.CustomerID=c.CustomerID
GROUP BY c.CustomerName,c.Segment ORDER BY RevenueUsd DESC;
GO
/* STEP 20: Region revenue and cost */
SELECT w.Region, SUM(f.RevenueUsd) AS RevenueUsd, SUM(f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd) AS OpsCostUsd
FROM dbo.FactDeliveries f JOIN dbo.DimWarehouse w ON f.WarehouseID=w.WarehouseID
GROUP BY w.Region ORDER BY RevenueUsd DESC;
GO
/* STEP 21: Average delivery delay hours */
SELECT d.Year,d.Month, AVG(DATEDIFF(hour,f.PlannedDelivery,f.ActualDelivery)) AS AvgDelayHours
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
WHERE f.DeliveryStatus='Delivered' AND f.ActualDelivery IS NOT NULL
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 22: Delay distribution buckets */
SELECT CASE WHEN DATEDIFF(hour,f.PlannedDelivery,f.ActualDelivery) <= 0 THEN 'On time/early'
            WHEN DATEDIFF(hour,f.PlannedDelivery,f.ActualDelivery) <= 2 THEN '1-2 hrs late'
            WHEN DATEDIFF(hour,f.PlannedDelivery,f.ActualDelivery) <= 6 THEN '3-6 hrs late'
            WHEN DATEDIFF(hour,f.PlannedDelivery,f.ActualDelivery) <= 24 THEN '7-24 hrs late'
            ELSE '24+ hrs late' END AS DelayBucket,
       COUNT(*) AS Deliveries
FROM dbo.FactDeliveries f
WHERE f.DeliveryStatus='Delivered' AND f.ActualDelivery IS NOT NULL
GROUP BY CASE WHEN DATEDIFF(hour,f.PlannedDelivery,f.ActualDelivery) <= 0 THEN 'On time/early'
            WHEN DATEDIFF(hour,f.PlannedDelivery,f.ActualDelivery) <= 2 THEN '1-2 hrs late'
            WHEN DATEDIFF(hour,f.PlannedDelivery,f.ActualDelivery) <= 6 THEN '3-6 hrs late'
            WHEN DATEDIFF(hour,f.PlannedDelivery,f.ActualDelivery) <= 24 THEN '7-24 hrs late'
            ELSE '24+ hrs late' END
ORDER BY Deliveries DESC;
GO
/* STEP 23: Weight shipped by month */
SELECT d.Year,d.Month,SUM(f.WeightKg) AS WeightKg, SUM(f.Packages) AS Packages
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 24: Cost per km by vehicle type */
SELECT v.VehicleType,
       SUM(f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd)/NULLIF(SUM(f.DistanceKm),0) AS CostPerKmUsd
FROM dbo.FactDeliveries f JOIN dbo.DimVehicle v ON f.VehicleID=v.VehicleID
GROUP BY v.VehicleType ORDER BY CostPerKmUsd DESC;
GO
