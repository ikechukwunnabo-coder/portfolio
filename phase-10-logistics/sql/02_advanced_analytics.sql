USE LogisticsAnalytics;
GO
SET NOCOUNT ON;
GO
/* STEP 25: Warehouse throughput monthly */
SELECT d.Year,d.Month, SUM(o.InboundPallets) AS InboundPallets, SUM(o.OutboundPallets) AS OutboundPallets
FROM dbo.FactWarehouseOps o JOIN dbo.DimDate d ON o.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 26: Warehouse utilization by warehouse */
SELECT w.WarehouseName, AVG(o.StorageUtilizationPct) AS AvgUtilizationPct, MAX(o.StorageUtilizationPct) AS PeakUtilizationPct
FROM dbo.FactWarehouseOps o JOIN dbo.DimWarehouse w ON o.WarehouseID=w.WarehouseID
GROUP BY w.WarehouseName ORDER BY AvgUtilizationPct DESC;
GO
/* STEP 27: Warehouse labor hours by warehouse */
SELECT w.WarehouseName, SUM(o.LaborHours) AS LaborHours, SUM(o.OrdersPicked) AS OrdersPicked,
       SUM(o.OrdersPicked)/NULLIF(SUM(o.LaborHours),0) AS PicksPerLaborHour
FROM dbo.FactWarehouseOps o JOIN dbo.DimWarehouse w ON o.WarehouseID=w.WarehouseID
GROUP BY w.WarehouseName ORDER BY PicksPerLaborHour DESC;
GO
/* STEP 28: Equipment downtime by warehouse */
SELECT w.WarehouseName, SUM(o.EquipmentDowntimeHours) AS DowntimeHours
FROM dbo.FactWarehouseOps o JOIN dbo.DimWarehouse w ON o.WarehouseID=w.WarehouseID
GROUP BY w.WarehouseName ORDER BY DowntimeHours DESC;
GO
/* STEP 29: Orders picked monthly */
SELECT d.Year,d.Month, SUM(o.OrdersPicked) AS OrdersPicked, SUM(o.LaborHours) AS LaborHours
FROM dbo.FactWarehouseOps o JOIN dbo.DimDate d ON o.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 30: High utilization days */
SELECT TOP 15 w.WarehouseName,d.FullDate,o.StorageUtilizationPct,o.InboundPallets,o.OutboundPallets
FROM dbo.FactWarehouseOps o JOIN dbo.DimWarehouse w ON o.WarehouseID=w.WarehouseID JOIN dbo.DimDate d ON o.DateKey=d.DateKey
WHERE o.StorageUtilizationPct >= 90
ORDER BY o.StorageUtilizationPct DESC, d.FullDate DESC;
GO
/* STEP 31: Revenue per km */
SELECT d.Year,d.Month, SUM(f.RevenueUsd)/NULLIF(SUM(f.DistanceKm),0) AS RevenuePerKmUsd
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 32: Cost per kg */
SELECT d.Year,d.Month, SUM(f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd)/NULLIF(SUM(f.WeightKg),0) AS CostPerKgUsd
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 33: Contribution margin proxy by month */
SELECT d.Year,d.Month, SUM(f.RevenueUsd) AS RevenueUsd, SUM(f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd) AS OpsCostUsd,
       SUM(f.RevenueUsd) - SUM(f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd) AS MarginProxyUsd
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 34: Worst routes by margin proxy */
SELECT TOP 10 r.RouteName,
       SUM(f.RevenueUsd) - SUM(f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd) AS MarginProxyUsd,
       SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactDeliveries f JOIN dbo.DimRoute r ON f.RouteID=r.RouteID
GROUP BY r.RouteName ORDER BY MarginProxyUsd ASC;
GO
/* STEP 35: Best routes by margin proxy */
SELECT TOP 10 r.RouteName,
       SUM(f.RevenueUsd) - SUM(f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd) AS MarginProxyUsd,
       SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactDeliveries f JOIN dbo.DimRoute r ON f.RouteID=r.RouteID
GROUP BY r.RouteName ORDER BY MarginProxyUsd DESC;
GO
/* STEP 36: On-time rate by vehicle type */
SELECT v.VehicleType, AVG(CASE WHEN f.DeliveryStatus='Delivered' THEN CAST(f.OnTime AS float) END)*100.0 AS OnTimePct
FROM dbo.FactDeliveries f JOIN dbo.DimVehicle v ON f.VehicleID=v.VehicleID
GROUP BY v.VehicleType ORDER BY OnTimePct DESC;
GO
/* STEP 37: Deliveries by weekday */
SELECT d.DayOfWeek, COUNT(*) AS Deliveries, AVG(CASE WHEN f.DeliveryStatus='Delivered' THEN CAST(f.OnTime AS float) END)*100.0 AS OnTimePct
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.DayOfWeek ORDER BY Deliveries DESC;
GO
/* STEP 38: Monthly deliveries by region */
SELECT d.Year,d.Month,w.Region, COUNT(*) AS Deliveries
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey JOIN dbo.DimWarehouse w ON f.WarehouseID=w.WarehouseID
GROUP BY d.Year,d.Month,w.Region ORDER BY d.Year,d.Month,w.Region;
GO
/* STEP 39: Cancelled/returned deliveries */
SELECT d.Year,d.Month,
       SUM(CASE WHEN f.DeliveryStatus<>'Delivered' THEN 1 ELSE 0 END) AS FailedDeliveries,
       COUNT(*) AS Deliveries
FROM dbo.FactDeliveries f JOIN dbo.DimDate d ON f.DateKey=d.DateKey
GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month;
GO
/* STEP 40: Top lanes origin-destination */
SELECT TOP 10 ow.WarehouseName AS OriginWarehouse, dw.WarehouseName AS DestWarehouse, COUNT(*) AS Deliveries, SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactDeliveries f
JOIN dbo.DimRoute r ON f.RouteID=r.RouteID
JOIN dbo.DimWarehouse ow ON r.OriginWarehouseID=ow.WarehouseID
JOIN dbo.DimWarehouse dw ON r.DestWarehouseID=dw.WarehouseID
GROUP BY ow.WarehouseName,dw.WarehouseName ORDER BY Deliveries DESC;
GO
/* STEP 41: Fleet age vs maintenance */
SELECT v.MakeYear, COUNT(*) AS Deliveries, AVG(f.MaintenanceCostUsd) AS AvgMaintenanceCostUsd
FROM dbo.FactDeliveries f JOIN dbo.DimVehicle v ON f.VehicleID=v.VehicleID
GROUP BY v.MakeYear ORDER BY v.MakeYear;
GO
/* STEP 42: Capacity utilization proxy */
SELECT v.VehicleType, AVG(f.WeightKg/NULLIF(v.CapacityKg,0))*100.0 AS AvgLoadUtilizationPct
FROM dbo.FactDeliveries f JOIN dbo.DimVehicle v ON f.VehicleID=v.VehicleID
GROUP BY v.VehicleType ORDER BY AvgLoadUtilizationPct DESC;
GO
/* STEP 43: Warehouse service area revenue */
SELECT w.Region, w.WarehouseName, SUM(f.RevenueUsd) AS RevenueUsd
FROM dbo.FactDeliveries f JOIN dbo.DimWarehouse w ON f.WarehouseID=w.WarehouseID
GROUP BY w.Region,w.WarehouseName ORDER BY w.Region,RevenueUsd DESC;
GO
/* STEP 44: Driver efficiency */
SELECT TOP 10 dr.DriverName, SUM(f.RevenueUsd)/NULLIF(SUM(f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd),0) AS RevenuePerCost
FROM dbo.FactDeliveries f JOIN dbo.DimDriver dr ON f.DriverID=dr.DriverID
GROUP BY dr.DriverName HAVING COUNT(*)>=100 ORDER BY RevenuePerCost DESC;
GO
/* STEP 45: Late delivery cost exposure */
SELECT r.RouteName,
       SUM(CASE WHEN f.OnTime=0 AND f.DeliveryStatus='Delivered' THEN (f.FuelCostUsd+f.MaintenanceCostUsd+f.TollCostUsd) ELSE 0 END) AS LateDeliveryOpsCostUsd
FROM dbo.FactDeliveries f JOIN dbo.DimRoute r ON f.RouteID=r.RouteID
GROUP BY r.RouteName ORDER BY LateDeliveryOpsCostUsd DESC;
GO
/* STEP 46: DQ - deliveries with missing actual on delivered */
SELECT SUM(CASE WHEN DeliveryStatus='Delivered' AND ActualDelivery IS NULL THEN 1 ELSE 0 END) AS MissingActualDelivered,
       SUM(CASE WHEN DistanceKm <= 0 THEN 1 ELSE 0 END) AS NonPositiveDistance,
       SUM(CASE WHEN RevenueUsd < 0 THEN 1 ELSE 0 END) AS NegativeRevenue
FROM dbo.FactDeliveries;
GO
/* STEP 47: DQ - duplicate delivery IDs / orphan refs */
SELECT COUNT(*) AS RowsCount, COUNT(DISTINCT DeliveryID) AS DistinctDeliveryIDs,
       SUM(CASE WHEN w.WarehouseID IS NULL THEN 1 ELSE 0 END) AS OrphanWarehouse
FROM dbo.FactDeliveries f LEFT JOIN dbo.DimWarehouse w ON f.WarehouseID=w.WarehouseID;
GO
/* STEP 48: KPI control totals */
SELECT COUNT(*) AS Deliveries,
       SUM(CASE WHEN DeliveryStatus='Delivered' THEN 1 ELSE 0 END) AS Delivered,
       SUM(RevenueUsd) AS RevenueUsd,
       SUM(FuelCostUsd) AS FuelCostUsd,
       SUM(FuelCostUsd+MaintenanceCostUsd+TollCostUsd) AS OpsCostUsd,
       AVG(CASE WHEN DeliveryStatus='Delivered' THEN CAST(OnTime AS float) END)*100.0 AS OnTimePct
FROM dbo.FactDeliveries;
GO
