USE OilGasAnalytics;
GO
/* STEP 25 — Monthly opex per BOE. */
WITH prod AS (
 SELECT d.[Year],d.[Month],MIN(d.FullDate) MonthStart, SUM(p.OilBbl + p.GasMcf/6.0) BOE, SUM(p.OpexUsd) OpexUsd
 FROM dbo.FactProduction p JOIN dbo.DimDate d ON d.DateKey=p.DateKey GROUP BY d.[Year],d.[Month]
)
SELECT [Year],[Month],MonthStart, CAST(BOE AS DECIMAL(18,2)) BOE, CAST(OpexUsd AS DECIMAL(18,2)) OpexUsd,
       CAST(OpexUsd/NULLIF(BOE,0) AS DECIMAL(10,2)) AS OpexPerBOE
FROM prod ORDER BY [Year],[Month];
GO
/* STEP 26 — Monthly energy cost per BOE. */
WITH prod AS (
 SELECT d.[Year],d.[Month], SUM(p.OilBbl + p.GasMcf/6.0) BOE FROM dbo.FactProduction p JOIN dbo.DimDate d ON d.DateKey=p.DateKey GROUP BY d.[Year],d.[Month]
), en AS (
 SELECT d.[Year],d.[Month], SUM(e.EnergyCostUsd) EnergyCostUsd FROM dbo.FactEnergyConsumption e JOIN dbo.DimDate d ON d.DateKey=e.DateKey GROUP BY d.[Year],d.[Month]
)
SELECT p.[Year],p.[Month], CAST(p.BOE AS DECIMAL(18,2)) BOE, CAST(en.EnergyCostUsd AS DECIMAL(18,2)) EnergyCostUsd,
       CAST(en.EnergyCostUsd/NULLIF(p.BOE,0) AS DECIMAL(10,2)) AS EnergyCostPerBOE
FROM prod p JOIN en ON en.[Year]=p.[Year] AND en.[Month]=p.[Month]
ORDER BY p.[Year],p.[Month];
GO
/* STEP 27 — Total cost per BOE by field. */
WITH prod AS (
 SELECT w.FieldID, SUM(p.OilBbl + p.GasMcf/6.0) BOE, SUM(p.OpexUsd) OpexUsd
 FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID GROUP BY w.FieldID
), dtc AS (
 SELECT e.FieldID, SUM(dt.CostImpactUsd) DowntimeCost FROM dbo.FactDowntime dt JOIN dbo.DimEquipment e ON e.EquipmentID=dt.EquipmentID GROUP BY e.FieldID
), mc AS (
 SELECT e.FieldID, SUM(m.TotalCostUsd) MaintCost FROM dbo.FactMaintenance m JOIN dbo.DimEquipment e ON e.EquipmentID=m.EquipmentID GROUP BY e.FieldID
), ec AS (
 SELECT FieldID, SUM(EnergyCostUsd) EnergyCost FROM dbo.FactEnergyConsumption GROUP BY FieldID
)
SELECT f.FieldName, CAST(prod.BOE AS DECIMAL(18,2)) BOE,
       CAST(prod.OpexUsd+ISNULL(dtc.DowntimeCost,0)+ISNULL(mc.MaintCost,0)+ISNULL(ec.EnergyCost,0) AS DECIMAL(18,2)) AS TotalCostUsd,
       CAST((prod.OpexUsd+ISNULL(dtc.DowntimeCost,0)+ISNULL(mc.MaintCost,0)+ISNULL(ec.EnergyCost,0))/NULLIF(prod.BOE,0) AS DECIMAL(10,2)) AS CostPerBOE
FROM prod JOIN dbo.DimField f ON f.FieldID=prod.FieldID
LEFT JOIN dtc ON dtc.FieldID=prod.FieldID LEFT JOIN mc ON mc.FieldID=prod.FieldID LEFT JOIN ec ON ec.FieldID=prod.FieldID
ORDER BY CostPerBOE DESC;
GO
/* STEP 28 — Opex by field. */
SELECT f.FieldName, CAST(SUM(p.OpexUsd) AS DECIMAL(18,2)) AS OpexUsd,
       CAST(SUM(p.OilBbl+p.GasMcf/6.0) AS DECIMAL(18,2)) AS BOE,
       CAST(SUM(p.OpexUsd)/NULLIF(SUM(p.OilBbl+p.GasMcf/6.0),0) AS DECIMAL(10,2)) AS OpexPerBOE
FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID JOIN dbo.DimField f ON f.FieldID=w.FieldID
GROUP BY f.FieldName ORDER BY OpexPerBOE DESC;
GO
/* STEP 29 — Energy consumption by field. */
SELECT f.FieldName,
       CAST(SUM(e.FuelGasMcf) AS DECIMAL(18,2)) AS FuelGasMcf,
       CAST(SUM(e.DieselGallons) AS DECIMAL(18,2)) AS DieselGallons,
       CAST(SUM(e.ElectricityKwh) AS DECIMAL(18,2)) AS ElectricityKwh,
       CAST(SUM(e.EnergyCostUsd) AS DECIMAL(18,2)) AS EnergyCostUsd
FROM dbo.FactEnergyConsumption e JOIN dbo.DimField f ON f.FieldID=e.FieldID
GROUP BY f.FieldName ORDER BY EnergyCostUsd DESC;
GO
/* STEP 30 — Energy intensity (kWh per BOE) by field. */
WITH prod AS (
 SELECT w.FieldID, SUM(p.OilBbl+p.GasMcf/6.0) BOE FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID GROUP BY w.FieldID
), en AS (
 SELECT FieldID, SUM(ElectricityKwh) Kwh FROM dbo.FactEnergyConsumption GROUP BY FieldID
)
SELECT f.FieldName, CAST(en.Kwh AS DECIMAL(18,2)) ElectricityKwh, CAST(prod.BOE AS DECIMAL(18,2)) BOE,
       CAST(en.Kwh/NULLIF(prod.BOE,0) AS DECIMAL(10,4)) AS KwhPerBOE
FROM prod JOIN en ON en.FieldID=prod.FieldID JOIN dbo.DimField f ON f.FieldID=prod.FieldID
ORDER BY KwhPerBOE DESC;
GO
/* STEP 31 — Top wells by opex per BOE. */
SELECT TOP 10 w.WellName, f.FieldName,
       CAST(SUM(p.OpexUsd) AS DECIMAL(18,2)) AS OpexUsd,
       CAST(SUM(p.OilBbl+p.GasMcf/6.0) AS DECIMAL(18,2)) AS BOE,
       CAST(SUM(p.OpexUsd)/NULLIF(SUM(p.OilBbl+p.GasMcf/6.0),0) AS DECIMAL(10,2)) AS OpexPerBOE
FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID JOIN dbo.DimField f ON f.FieldID=w.FieldID
GROUP BY w.WellName,f.FieldName
HAVING SUM(p.OilBbl+p.GasMcf/6.0) > 0
ORDER BY OpexPerBOE DESC;
GO
/* STEP 32 — Low-production wells (bottom 10 by BOE). */
SELECT TOP 10 w.WellName, f.FieldName, w.WellType,
       CAST(SUM(p.OilBbl+p.GasMcf/6.0) AS DECIMAL(18,2)) AS BOE,
       CAST(SUM(p.OpexUsd) AS DECIMAL(18,2)) AS OpexUsd
FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID JOIN dbo.DimField f ON f.FieldID=w.FieldID
GROUP BY w.WellName,f.FieldName,w.WellType ORDER BY BOE ASC;
GO
/* STEP 33 — Maintenance cost trend monthly. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) MonthStart,
       CAST(SUM(m.TotalCostUsd) AS DECIMAL(18,2)) AS TotalCostUsd,
       COUNT(*) AS WorkOrders
FROM dbo.FactMaintenance m JOIN dbo.DimDate d ON d.DateKey=m.DateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 34 — Corrective vs preventive maintenance share. */
SELECT MaintenanceType, COUNT(*) WorkOrders,
       CAST(SUM(TotalCostUsd) AS DECIMAL(18,2)) AS TotalCostUsd,
       CAST(SUM(TotalCostUsd)*100.0/NULLIF(SUM(SUM(TotalCostUsd)) OVER(),0) AS DECIMAL(10,2)) AS CostSharePct
FROM dbo.FactMaintenance GROUP BY MaintenanceType ORDER BY TotalCostUsd DESC;
GO
/* STEP 35 — Mean maintenance cost by equipment type. */
SELECT e.EquipmentType,
       CAST(AVG(m.TotalCostUsd) AS DECIMAL(18,2)) AS AvgWorkOrderCost,
       CAST(SUM(m.TotalCostUsd) AS DECIMAL(18,2)) AS TotalCostUsd,
       COUNT(*) AS WorkOrders
FROM dbo.FactMaintenance m JOIN dbo.DimEquipment e ON e.EquipmentID=m.EquipmentID
GROUP BY e.EquipmentType ORDER BY AvgWorkOrderCost DESC;
GO
/* STEP 36 — High-cost maintenance work orders (top 15). */
SELECT TOP 15 m.WorkOrderNo, d.FullDate, e.EquipmentName, f.FieldName, m.MaintenanceType, m.Priority,
       CAST(m.TotalCostUsd AS DECIMAL(18,2)) AS TotalCostUsd, CAST(m.DowntimeHours AS DECIMAL(10,2)) AS DowntimeHours
FROM dbo.FactMaintenance m JOIN dbo.DimDate d ON d.DateKey=m.DateKey
JOIN dbo.DimEquipment e ON e.EquipmentID=m.EquipmentID JOIN dbo.DimField f ON f.FieldID=e.FieldID
ORDER BY m.TotalCostUsd DESC;
GO
/* STEP 37 — Repeat-failure equipment (most downtime events). */
SELECT TOP 10 e.EquipmentName, e.EquipmentType, f.FieldName,
       COUNT(*) AS DowntimeEvents,
       CAST(SUM(dt.DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours,
       CAST(SUM(dt.CostImpactUsd) AS DECIMAL(18,2)) AS CostImpactUsd
FROM dbo.FactDowntime dt JOIN dbo.DimEquipment e ON e.EquipmentID=dt.EquipmentID JOIN dbo.DimField f ON f.FieldID=e.FieldID
GROUP BY e.EquipmentName,e.EquipmentType,f.FieldName
ORDER BY DowntimeEvents DESC, DowntimeHours DESC;
GO
/* STEP 38 — Downtime cost impact by cause. */
SELECT CauseCategory,
       CAST(SUM(CostImpactUsd) AS DECIMAL(18,2)) AS CostImpactUsd,
       CAST(SUM(ProductionLossBbl) AS DECIMAL(18,2)) AS ProductionLossBbl,
       CAST(AVG(DowntimeHours) AS DECIMAL(10,2)) AS AvgHoursPerEvent
FROM dbo.FactDowntime GROUP BY CauseCategory ORDER BY CostImpactUsd DESC;
GO
/* STEP 39 — Planned vs unplanned downtime. */
SELECT CASE WHEN CauseCategory='Planned' THEN 'Planned' ELSE 'Unplanned' END AS DowntimeClass,
       COUNT(*) AS Events,
       CAST(SUM(DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours,
       CAST(SUM(CostImpactUsd) AS DECIMAL(18,2)) AS CostImpactUsd
FROM dbo.FactDowntime GROUP BY CASE WHEN CauseCategory='Planned' THEN 'Planned' ELSE 'Unplanned' END;
GO
/* STEP 40 — Field scorecard (production, opex, downtime, maintenance). */
WITH prod AS (
 SELECT w.FieldID, SUM(p.OilBbl+p.GasMcf/6.0) BOE, SUM(p.OpexUsd) OpexUsd
 FROM dbo.FactProduction p JOIN dbo.DimWell w ON w.WellID=p.WellID GROUP BY w.FieldID
), dt AS (
 SELECT e.FieldID, SUM(dt.DowntimeHours) DowntimeHours, SUM(dt.CostImpactUsd) DowntimeCost
 FROM dbo.FactDowntime dt JOIN dbo.DimEquipment e ON e.EquipmentID=dt.EquipmentID GROUP BY e.FieldID
), m AS (
 SELECT e.FieldID, SUM(m.TotalCostUsd) MaintCost FROM dbo.FactMaintenance m JOIN dbo.DimEquipment e ON e.EquipmentID=m.EquipmentID GROUP BY e.FieldID
)
SELECT f.FieldName, CAST(prod.BOE AS DECIMAL(18,2)) BOE, CAST(prod.OpexUsd AS DECIMAL(18,2)) OpexUsd,
       CAST(ISNULL(dt.DowntimeHours,0) AS DECIMAL(18,2)) DowntimeHours,
       CAST(ISNULL(m.MaintCost,0) AS DECIMAL(18,2)) MaintCost
FROM dbo.DimField f LEFT JOIN prod ON prod.FieldID=f.FieldID LEFT JOIN dt ON dt.FieldID=f.FieldID LEFT JOIN m ON m.FieldID=f.FieldID
ORDER BY BOE DESC;
GO
/* STEP 41 — Worst month by downtime impact. */
SELECT TOP 5 d.[Year], d.[Month],
       CAST(SUM(dt.DowntimeHours) AS DECIMAL(18,2)) AS DowntimeHours,
       CAST(SUM(dt.ProductionLossBbl) AS DECIMAL(18,2)) AS ProductionLossBbl,
       CAST(SUM(dt.CostImpactUsd) AS DECIMAL(18,2)) AS CostImpactUsd
FROM dbo.FactDowntime dt JOIN dbo.DimDate d ON d.DateKey=dt.DateKey
GROUP BY d.[Year],d.[Month] ORDER BY CostImpactUsd DESC;
GO
/* STEP 42 — Quarterly production and cost summary. */
WITH prod AS (
 SELECT d.[Year], DATEPART(QUARTER,d.FullDate) Qtr, SUM(p.OilBbl+p.GasMcf/6.0) BOE, SUM(p.OpexUsd) OpexUsd
 FROM dbo.FactProduction p JOIN dbo.DimDate d ON d.DateKey=p.DateKey GROUP BY d.[Year], DATEPART(QUARTER,d.FullDate)
), en AS (
 SELECT d.[Year], DATEPART(QUARTER,d.FullDate) Qtr, SUM(e.EnergyCostUsd) EnergyCost
 FROM dbo.FactEnergyConsumption e JOIN dbo.DimDate d ON d.DateKey=e.DateKey GROUP BY d.[Year], DATEPART(QUARTER,d.FullDate)
)
SELECT p.[Year], p.Qtr, CAST(p.BOE AS DECIMAL(18,2)) BOE, CAST(p.OpexUsd AS DECIMAL(18,2)) OpexUsd,
       CAST(en.EnergyCost AS DECIMAL(18,2)) EnergyCost
FROM prod p LEFT JOIN en ON en.[Year]=p.[Year] AND en.Qtr=p.Qtr
ORDER BY p.[Year],p.Qtr;
GO
/* STEP 43 — Energy use and cost totals. */
SELECT CAST(SUM(FuelGasMcf) AS DECIMAL(18,2)) FuelGasMcf,
       CAST(SUM(DieselGallons) AS DECIMAL(18,2)) DieselGallons,
       CAST(SUM(ElectricityKwh) AS DECIMAL(18,2)) ElectricityKwh,
       CAST(SUM(EnergyCostUsd) AS DECIMAL(18,2)) EnergyCostUsd
FROM dbo.FactEnergyConsumption;
GO
/* STEP 44 — Maintenance backlog/open work orders. */
SELECT Status, COUNT(*) AS WorkOrders, CAST(SUM(TotalCostUsd) AS DECIMAL(18,2)) AS TotalCostUsd
FROM dbo.FactMaintenance GROUP BY Status;
GO
/* STEP 45 — Data quality: null/negative checks. */
SELECT
 (SELECT COUNT(*) FROM dbo.FactProduction WHERE OilBbl < 0 OR GasMcf < 0 OR WaterBbl < 0 OR OpexUsd < 0) AS BadProductionRows,
 (SELECT COUNT(*) FROM dbo.FactDowntime WHERE DowntimeHours < 0 OR DowntimeHours > 24 OR CostImpactUsd < 0) AS BadDowntimeRows,
 (SELECT COUNT(*) FROM dbo.FactMaintenance WHERE TotalCostUsd < 0 OR LaborHours < 0) AS BadMaintenanceRows,
 (SELECT COUNT(*) FROM dbo.FactEnergyConsumption WHERE EnergyCostUsd < 0 OR ElectricityKwh < 0) AS BadEnergyRows;
GO
/* STEP 46 — Data quality: orphan key checks. */
SELECT
 (SELECT COUNT(*) FROM dbo.FactProduction p LEFT JOIN dbo.DimWell w ON w.WellID=p.WellID WHERE w.WellID IS NULL) AS OrphanProductionWell,
 (SELECT COUNT(*) FROM dbo.FactDowntime dt LEFT JOIN dbo.DimEquipment e ON e.EquipmentID=dt.EquipmentID WHERE e.EquipmentID IS NULL) AS OrphanDowntimeEquipment,
 (SELECT COUNT(*) FROM dbo.FactMaintenance m LEFT JOIN dbo.DimEquipment e ON e.EquipmentID=m.EquipmentID WHERE e.EquipmentID IS NULL) AS OrphanMaintenanceEquipment,
 (SELECT COUNT(*) FROM dbo.FactEnergyConsumption ec LEFT JOIN dbo.DimField f ON f.FieldID=ec.FieldID WHERE f.FieldID IS NULL) AS OrphanEnergyField;
GO
/* STEP 47 — Audit row counts. */
SELECT 'DimDate' AS TableName, COUNT(*) AS [RowCount] FROM dbo.DimDate
UNION ALL SELECT 'DimField', COUNT(*) FROM dbo.DimField
UNION ALL SELECT 'DimWell', COUNT(*) FROM dbo.DimWell
UNION ALL SELECT 'DimEquipment', COUNT(*) FROM dbo.DimEquipment
UNION ALL SELECT 'FactProduction', COUNT(*) FROM dbo.FactProduction
UNION ALL SELECT 'FactDowntime', COUNT(*) FROM dbo.FactDowntime
UNION ALL SELECT 'FactMaintenance', COUNT(*) FROM dbo.FactMaintenance
UNION ALL SELECT 'FactEnergyConsumption', COUNT(*) FROM dbo.FactEnergyConsumption;
GO
/* STEP 48 — KPI reconciliation totals. */
SELECT
 (SELECT CAST(SUM(OilBbl) AS DECIMAL(18,2)) FROM dbo.FactProduction) AS TotalOilBbl,
 (SELECT CAST(SUM(GasMcf) AS DECIMAL(18,2)) FROM dbo.FactProduction) AS TotalGasMcf,
 (SELECT CAST(SUM(OpexUsd) AS DECIMAL(18,2)) FROM dbo.FactProduction) AS TotalOpexUsd,
 (SELECT CAST(SUM(CostImpactUsd) AS DECIMAL(18,2)) FROM dbo.FactDowntime) AS TotalDowntimeCostUsd,
 (SELECT CAST(SUM(TotalCostUsd) AS DECIMAL(18,2)) FROM dbo.FactMaintenance) AS TotalMaintenanceCostUsd,
 (SELECT CAST(SUM(EnergyCostUsd) AS DECIMAL(18,2)) FROM dbo.FactEnergyConsumption) AS TotalEnergyCostUsd;
GO
