USE OilGasAnalytics;
GO
/* STEP 1 — Monthly oil production trend. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       CAST(SUM(p.OilBbl) AS DECIMAL(18,2)) AS OilBbl,
       CAST(SUM(p.GasMcf) AS DECIMAL(18,2)) AS GasMcf,
       CAST(SUM(p.OilBbl + p.GasMcf/6.0) AS DECIMAL(18,2)) AS BOE
FROM dbo.FactProduction p JOIN dbo.DimDate d ON d.DateKey=p.DateKey
GROUP BY d.[Year], d.[Month] ORDER BY d.[Year], d.[Month];
GO
/* STEP 2 — Monthly gas and water production trend. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       CAST(SUM(p.GasMcf) AS DECIMAL(18,2)) AS GasMcf,
       CAST(SUM(p.WaterBbl) AS DECIMAL(18,2)) AS WaterBbl,
       CAST(SUM(p.WaterBbl)/NULLIF(SUM(p.OilBbl+p.WaterBbl),0)*100 AS DECIMAL(10,2)) AS WaterCutPct
FROM dbo.FactProduction p JOIN dbo.DimDate d ON d.DateKey=p.DateKey
GROUP BY d.[Year], d.[Month] ORDER BY d.[Year], d.[Month];
GO
/* STEP 3 — Monthly operating cost and energy cost trend. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       CAST(SUM(p.OpexUsd) AS DECIMAL(18,2)) AS OpexUsd
FROM dbo.FactProduction p JOIN dbo.DimDate d ON d.DateKey=p.DateKey
GROUP BY d.[Year], d.[Month] ORDER BY d.[Year], d.[Month];
GO
/* STEP 4 — Monthly energy cost trend. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       CAST(SUM(e.EnergyCostUsd) AS DECIMAL(18,2)) AS EnergyCostUsd,
       CAST(SUM(e.ElectricityKwh) AS DECIMAL(18,2)) AS ElectricityKwh,
       CAST(SUM(e.FuelGasMcf + e.DieselGallons/42.0) AS DECIMAL(18,2)) AS FuelUnits
FROM dbo.FactEnergyConsumption e JOIN dbo.DimDate d ON d.DateKey=e.DateKey
GROUP BY d.[Year], d.[Month] ORDER BY d.[Year], d.[Month];
GO
/* STEP 5 — Monthly downtime hours and production loss. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       CAST(SUM(dt.DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours,
       CAST(SUM(dt.ProductionLossBbl) AS DECIMAL(18,2)) AS ProductionLossBbl,
       CAST(SUM(dt.CostImpactUsd) AS DECIMAL(18,2)) AS DowntimeCostImpactUsd
FROM dbo.FactDowntime dt JOIN dbo.DimDate d ON d.DateKey=dt.DateKey
GROUP BY d.[Year], d.[Month] ORDER BY d.[Year], d.[Month];
GO
/* STEP 6 — Monthly maintenance cost trend. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       CAST(SUM(m.TotalCostUsd) AS DECIMAL(18,2)) AS MaintenanceCostUsd,
       CAST(SUM(m.LaborCostUsd) AS DECIMAL(18,2)) AS LaborCostUsd,
       CAST(SUM(m.PartsCostUsd) AS DECIMAL(18,2)) AS PartsCostUsd
FROM dbo.FactMaintenance m JOIN dbo.DimDate d ON d.DateKey=m.DateKey
GROUP BY d.[Year], d.[Month] ORDER BY d.[Year], d.[Month];
GO
/* STEP 7 — Production by field. */
SELECT f.FieldName, f.Region,
       CAST(SUM(p.OilBbl) AS DECIMAL(18,2)) AS OilBbl,
       CAST(SUM(p.GasMcf) AS DECIMAL(18,2)) AS GasMcf,
       CAST(SUM(p.OilBbl + p.GasMcf/6.0) AS DECIMAL(18,2)) AS BOE,
       CAST(SUM(p.OpexUsd) AS DECIMAL(18,2)) AS OpexUsd
FROM dbo.FactProduction p
JOIN dbo.DimWell w ON w.WellID=p.WellID
JOIN dbo.DimField f ON f.FieldID=w.FieldID
GROUP BY f.FieldName,f.Region ORDER BY BOE DESC;
GO
/* STEP 8 — Production by well (top 10). */
SELECT TOP 10 w.WellName, f.FieldName, w.WellType,
       CAST(SUM(p.OilBbl + p.GasMcf/6.0) AS DECIMAL(18,2)) AS BOE,
       CAST(SUM(p.OilBbl) AS DECIMAL(18,2)) AS OilBbl,
       CAST(SUM(p.GasMcf) AS DECIMAL(18,2)) AS GasMcf
FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID JOIN dbo.DimField f ON f.FieldID=w.FieldID
GROUP BY w.WellName,f.FieldName,w.WellType ORDER BY BOE DESC;
GO
/* STEP 9 — Production by well type. */
SELECT w.WellType,
       COUNT(DISTINCT w.WellID) AS Wells,
       CAST(SUM(p.OilBbl) AS DECIMAL(18,2)) AS OilBbl,
       CAST(SUM(p.GasMcf) AS DECIMAL(18,2)) AS GasMcf,
       CAST(SUM(p.OilBbl + p.GasMcf/6.0) AS DECIMAL(18,2)) AS BOE
FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID
GROUP BY w.WellType ORDER BY BOE DESC;
GO
/* STEP 10 — Production by lift method. */
SELECT w.LiftMethod,
       COUNT(DISTINCT w.WellID) AS Wells,
       CAST(SUM(p.OilBbl + p.GasMcf/6.0) AS DECIMAL(18,2)) AS BOE,
       CAST(AVG(p.OperatingHours) AS DECIMAL(10,2)) AS AvgOperatingHours
FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID
GROUP BY w.LiftMethod ORDER BY BOE DESC;
GO
/* STEP 11 — Average daily BOE by field. */
SELECT f.FieldName,
       CAST(AVG(x.DailyBOE) AS DECIMAL(18,2)) AS AvgDailyBOE
FROM (
  SELECT w.FieldID, p.DateKey, SUM(p.OilBbl + p.GasMcf/6.0) AS DailyBOE
  FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID
  GROUP BY w.FieldID,p.DateKey
) x JOIN dbo.DimField f ON f.FieldID=x.FieldID
GROUP BY f.FieldName ORDER BY AvgDailyBOE DESC;
GO
/* STEP 12 — Water cut by field. */
SELECT f.FieldName,
       CAST(SUM(p.OilBbl) AS DECIMAL(18,2)) AS OilBbl,
       CAST(SUM(p.WaterBbl) AS DECIMAL(18,2)) AS WaterBbl,
       CAST(SUM(p.WaterBbl)/NULLIF(SUM(p.OilBbl+p.WaterBbl),0)*100 AS DECIMAL(10,2)) AS WaterCutPct
FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID JOIN dbo.DimField f ON f.FieldID=w.FieldID
GROUP BY f.FieldName ORDER BY WaterCutPct DESC;
GO
/* STEP 13 — Downtime hours by cause category. */
SELECT CauseCategory,
       COUNT(*) AS Events,
       CAST(SUM(DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours,
       CAST(SUM(ProductionLossBbl) AS DECIMAL(18,2)) AS ProductionLossBbl,
       CAST(SUM(CostImpactUsd) AS DECIMAL(18,2)) AS CostImpactUsd
FROM dbo.FactDowntime GROUP BY CauseCategory ORDER BY DowntimeHours DESC;
GO
/* STEP 14 — Downtime by equipment type. */
SELECT e.EquipmentType,
       COUNT(*) AS Events,
       CAST(SUM(dt.DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours,
       CAST(SUM(dt.CostImpactUsd) AS DECIMAL(18,2)) AS CostImpactUsd
FROM dbo.FactDowntime dt JOIN dbo.DimEquipment e ON e.EquipmentID=dt.EquipmentID
GROUP BY e.EquipmentType ORDER BY DowntimeHours DESC;
GO
/* STEP 15 — Downtime by field. */
SELECT f.FieldName,
       CAST(SUM(dt.DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours,
       CAST(SUM(dt.ProductionLossBbl) AS DECIMAL(18,2)) AS ProductionLossBbl,
       CAST(SUM(dt.CostImpactUsd) AS DECIMAL(18,2)) AS CostImpactUsd
FROM dbo.FactDowntime dt JOIN dbo.DimEquipment e ON e.EquipmentID=dt.EquipmentID JOIN dbo.DimField f ON f.FieldID=e.FieldID
GROUP BY f.FieldName ORDER BY DowntimeHours DESC;
GO
/* STEP 16 — Top 10 equipment by downtime hours. */
SELECT TOP 10 e.EquipmentName, e.EquipmentType, f.FieldName,
       CAST(SUM(dt.DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours,
       COUNT(*) AS Events,
       CAST(SUM(dt.CostImpactUsd) AS DECIMAL(18,2)) AS CostImpactUsd
FROM dbo.FactDowntime dt JOIN dbo.DimEquipment e ON e.EquipmentID=dt.EquipmentID JOIN dbo.DimField f ON f.FieldID=e.FieldID
GROUP BY e.EquipmentName,e.EquipmentType,f.FieldName ORDER BY DowntimeHours DESC;
GO
/* STEP 17 — Monthly downtime trend. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       CAST(SUM(dt.DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours,
       COUNT(*) AS Events
FROM dbo.FactDowntime dt JOIN dbo.DimDate d ON d.DateKey=dt.DateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 18 — Downtime cause detail (top 10). */
SELECT TOP 10 CauseCategory, CauseDetail,
       COUNT(*) AS Events,
       CAST(SUM(DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours,
       CAST(SUM(CostImpactUsd) AS DECIMAL(18,2)) AS CostImpactUsd
FROM dbo.FactDowntime GROUP BY CauseCategory,CauseDetail ORDER BY DowntimeHours DESC;
GO
/* STEP 19 — Equipment availability proxy by equipment. */
SELECT e.EquipmentName, e.EquipmentType, f.FieldName,
       CAST(8760 - ISNULL(SUM(dt.DowntimeHours),0) AS DECIMAL(18,2)) AS AvailableHoursProxy,
       CAST((1 - ISNULL(SUM(dt.DowntimeHours),0)/8760.0)*100 AS DECIMAL(10,2)) AS AvailabilityPct
FROM dbo.DimEquipment e
JOIN dbo.DimField f ON f.FieldID=e.FieldID
LEFT JOIN dbo.FactDowntime dt ON dt.EquipmentID=e.EquipmentID
GROUP BY e.EquipmentName,e.EquipmentType,f.FieldName
ORDER BY AvailabilityPct ASC;
GO
/* STEP 20 — Well operating-hours availability proxy by field. */
SELECT f.FieldName,
       CAST(AVG(p.OperatingHours/24.0*100) AS DECIMAL(10,2)) AS AvgOperatingAvailabilityPct,
       CAST(SUM(p.OperatingHours) AS DECIMAL(18,2)) AS OperatingHours
FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID JOIN dbo.DimField f ON f.FieldID=w.FieldID
GROUP BY f.FieldName ORDER BY AvgOperatingAvailabilityPct ASC;
GO
/* STEP 21 — Maintenance count and cost by type. */
SELECT MaintenanceType,
       COUNT(*) AS WorkOrders,
       CAST(SUM(TotalCostUsd) AS DECIMAL(18,2)) AS TotalCostUsd,
       CAST(AVG(TotalCostUsd) AS DECIMAL(18,2)) AS AvgCostUsd,
       CAST(SUM(DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours
FROM dbo.FactMaintenance GROUP BY MaintenanceType ORDER BY TotalCostUsd DESC;
GO
/* STEP 22 — Maintenance by priority. */
SELECT Priority,
       COUNT(*) AS WorkOrders,
       CAST(SUM(TotalCostUsd) AS DECIMAL(18,2)) AS TotalCostUsd,
       CAST(AVG(LaborHours) AS DECIMAL(10,2)) AS AvgLaborHours
FROM dbo.FactMaintenance GROUP BY Priority ORDER BY TotalCostUsd DESC;
GO
/* STEP 23 — Maintenance cost by field. */
SELECT f.FieldName,
       CAST(SUM(m.TotalCostUsd) AS DECIMAL(18,2)) AS MaintenanceCostUsd,
       COUNT(*) AS WorkOrders,
       CAST(SUM(m.DowntimeHours) AS DECIMAL(18,2)) AS MaintenanceDowntimeHours
FROM dbo.FactMaintenance m JOIN dbo.DimEquipment e ON e.EquipmentID=m.EquipmentID JOIN dbo.DimField f ON f.FieldID=e.FieldID
GROUP BY f.FieldName ORDER BY MaintenanceCostUsd DESC;
GO
/* STEP 24 — Maintenance cost by equipment type. */
SELECT e.EquipmentType,
       COUNT(*) AS WorkOrders,
       CAST(SUM(m.TotalCostUsd) AS DECIMAL(18,2)) AS TotalCostUsd,
       CAST(SUM(m.PartsCostUsd) AS DECIMAL(18,2)) AS PartsCostUsd,
       CAST(SUM(m.LaborCostUsd) AS DECIMAL(18,2)) AS LaborCostUsd
FROM dbo.FactMaintenance m JOIN dbo.DimEquipment e ON e.EquipmentID=m.EquipmentID
GROUP BY e.EquipmentType ORDER BY TotalCostUsd DESC;
GO
