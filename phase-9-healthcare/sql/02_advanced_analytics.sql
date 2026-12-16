USE HealthcareAnalytics;
GO
/* STEP 25 — Department capacity vs average monthly bed-days. */
WITH m AS (
  SELECT a.DepartmentID, d.[Year], d.[Month], SUM(a.BedDays) AS BedDays
  FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
  GROUP BY a.DepartmentID,d.[Year],d.[Month]
)
SELECT dp.DepartmentName, dp.BedCapacity,
       CAST(AVG(CAST(m.BedDays AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgMonthlyBedDays,
       CAST(AVG(m.BedDays*100.0/NULLIF(dp.BedCapacity*DAY(EOMONTH(DATEFROMPARTS(m.[Year],m.[Month],1))),0)) AS DECIMAL(10,2)) AS AvgUtilizationPct
FROM m JOIN dbo.DimDepartment dp ON dp.DepartmentID=m.DepartmentID
GROUP BY dp.DepartmentName, dp.BedCapacity
ORDER BY AvgUtilizationPct DESC;
GO
/* STEP 26 — Peak bed-utilization months by department. */
WITH m AS (
  SELECT a.DepartmentID, d.[Year], d.[Month], SUM(a.BedDays) AS BedDays
  FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
  GROUP BY a.DepartmentID,d.[Year],d.[Month]
), scored AS (
  SELECT dp.DepartmentName, m.[Year], m.[Month], m.BedDays, dp.BedCapacity,
         CAST(m.BedDays*100.0/NULLIF(dp.BedCapacity*DAY(EOMONTH(DATEFROMPARTS(m.[Year],m.[Month],1))),0) AS DECIMAL(10,2)) AS UtilizationPct,
         ROW_NUMBER() OVER(PARTITION BY dp.DepartmentName ORDER BY m.BedDays*1.0/NULLIF(dp.BedCapacity*DAY(EOMONTH(DATEFROMPARTS(m.[Year],m.[Month],1))),0) DESC) rn
  FROM m JOIN dbo.DimDepartment dp ON dp.DepartmentID=m.DepartmentID
)
SELECT DepartmentName,[Year],[Month],BedDays,BedCapacity,UtilizationPct
FROM scored WHERE rn=1 ORDER BY UtilizationPct DESC;
GO
/* STEP 27 — Waiting time percentiles proxy (avg and p90-like via top 10%). */
WITH x AS (
  SELECT WaitingMinutes, NTILE(10) OVER(ORDER BY WaitingMinutes) AS decile
  FROM dbo.FactAdmissions
)
SELECT CAST(AVG(CAST(WaitingMinutes AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgWaitMinutes,
       MAX(CASE WHEN decile=9 THEN WaitingMinutes END) AS ApproxP90Minutes,
       MAX(WaitingMinutes) AS MaxWaitMinutes
FROM x;
GO
/* STEP 28 — Long-wait admissions (>120 min) by department. */
SELECT dp.DepartmentName,
       SUM(CASE WHEN a.WaitingMinutes>120 THEN 1 ELSE 0 END) AS LongWaitAdmissions,
       COUNT(*) AS Admissions,
       CAST(SUM(CASE WHEN a.WaitingMinutes>120 THEN 1 ELSE 0 END)*100.0/COUNT(*) AS DECIMAL(10,2)) AS LongWaitPct
FROM dbo.FactAdmissions a JOIN dbo.DimDepartment dp ON dp.DepartmentID=a.DepartmentID
GROUP BY dp.DepartmentName ORDER BY LongWaitPct DESC;
GO
/* STEP 29 — Long-wait admissions by triage and type. */
SELECT AdmissionType, TriageLevel, COUNT(*) AS Admissions,
       CAST(AVG(CAST(WaitingMinutes AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgWaitMinutes,
       SUM(CASE WHEN WaitingMinutes>120 THEN 1 ELSE 0 END) AS LongWaitAdmissions
FROM dbo.FactAdmissions
GROUP BY AdmissionType, TriageLevel
ORDER BY AvgWaitMinutes DESC;
GO
/* STEP 30 — Doctor workload vs wait. */
SELECT TOP 10 doc.DoctorName, dp.DepartmentName,
       COUNT(*) AS Admissions,
       CAST(AVG(CAST(a.WaitingMinutes AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgWaitMinutes,
       CAST(AVG(CAST(a.LengthOfStayDays AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgLOS
FROM dbo.FactAdmissions a JOIN dbo.DimDoctor doc ON doc.DoctorID=a.DoctorID JOIN dbo.DimDepartment dp ON dp.DepartmentID=dp.DepartmentID
GROUP BY doc.DoctorName, dp.DepartmentName
ORDER BY Admissions DESC;
GO
/* STEP 31 — Cost per admission by department. */
SELECT dp.DepartmentName,
       COUNT(*) AS Admissions,
       CAST(SUM(a.TreatmentCostUsd)/NULLIF(COUNT(*),0) AS DECIMAL(18,2)) AS CostPerAdmissionUsd,
       CAST(SUM(a.TotalBillUsd)/NULLIF(COUNT(*),0) AS DECIMAL(18,2)) AS BillPerAdmissionUsd
FROM dbo.FactAdmissions a JOIN dbo.DimDepartment dp ON dp.DepartmentID=a.DepartmentID
GROUP BY dp.DepartmentName ORDER BY CostPerAdmissionUsd DESC;
GO
/* STEP 32 — Cost per bed-day by department. */
SELECT dp.DepartmentName,
       CAST(SUM(a.TreatmentCostUsd)/NULLIF(SUM(a.BedDays),0) AS DECIMAL(18,2)) AS CostPerBedDayUsd,
       SUM(a.BedDays) AS BedDays
FROM dbo.FactAdmissions a JOIN dbo.DimDepartment dp ON dp.DepartmentID=a.DepartmentID
GROUP BY dp.DepartmentName ORDER BY CostPerBedDayUsd DESC;
GO
/* STEP 33 — High-cost admissions (top 15). */
SELECT TOP 15 a.AdmissionID, d.FullDate, dp.DepartmentName, p.InsuranceType, a.AdmissionType, a.TriageLevel,
       CAST(a.TreatmentCostUsd AS DECIMAL(18,2)) AS TreatmentCostUsd,
       CAST(a.TotalBillUsd AS DECIMAL(18,2)) AS TotalBillUsd,
       a.LengthOfStayDays
FROM dbo.FactAdmissions a
JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
JOIN dbo.DimDepartment dp ON dp.DepartmentID=a.DepartmentID
JOIN dbo.DimPatient p ON p.PatientID=a.PatientID
ORDER BY a.TreatmentCostUsd DESC;
GO
/* STEP 34 — Revenue/cost proxy margin by insurance type. */
SELECT p.InsuranceType,
       CAST(SUM(a.TotalBillUsd) AS DECIMAL(18,2)) AS TotalBillUsd,
       CAST(SUM(a.TreatmentCostUsd) AS DECIMAL(18,2)) AS TreatmentCostUsd,
       CAST(SUM(a.TotalBillUsd-a.TreatmentCostUsd) AS DECIMAL(18,2)) AS GrossMarginProxyUsd,
       CAST(SUM(a.TotalBillUsd-a.TreatmentCostUsd)*100.0/NULLIF(SUM(a.TotalBillUsd),0) AS DECIMAL(10,2)) AS MarginPct
FROM dbo.FactAdmissions a JOIN dbo.DimPatient p ON p.PatientID=a.PatientID
GROUP BY p.InsuranceType ORDER BY GrossMarginProxyUsd DESC;
GO
/* STEP 35 — Readmission rate trend. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       COUNT(*) AS Admissions,
       SUM(CASE WHEN a.Readmitted30d=1 THEN 1 ELSE 0 END) AS Readmissions30d,
       CAST(SUM(CASE WHEN a.Readmitted30d=1 THEN 1 ELSE 0 END)*100.0/COUNT(*) AS DECIMAL(10,2)) AS ReadmissionRatePct
FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 36 — Outcomes by triage level. */
SELECT TriageLevel, Outcome, COUNT(*) AS Admissions
FROM dbo.FactAdmissions
GROUP BY TriageLevel, Outcome
ORDER BY TriageLevel, Admissions DESC;
GO
/* STEP 37 — Pharmacy stockout rate by month. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       SUM(i.StockoutFlag) AS StockoutEvents,
       COUNT(*) AS InventoryRows,
       CAST(SUM(i.StockoutFlag)*100.0/COUNT(*) AS DECIMAL(10,2)) AS StockoutRatePct
FROM dbo.FactPharmacyInventory i JOIN dbo.DimDate d ON d.DateKey=i.SnapshotDateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 38 — Medicines below reorder level (latest month snapshot). */
WITH latest AS (SELECT MAX(SnapshotDateKey) AS MaxDateKey FROM dbo.FactPharmacyInventory)
SELECT m.MedicineName, m.Category, dp.DepartmentName, i.ClosingStock, m.ReorderLevel
FROM dbo.FactPharmacyInventory i
JOIN latest l ON l.MaxDateKey=i.SnapshotDateKey
JOIN dbo.DimMedicine m ON m.MedicineID=i.MedicineID
JOIN dbo.DimDepartment dp ON dp.DepartmentID=i.DepartmentID
WHERE i.ClosingStock <= m.ReorderLevel
ORDER BY i.ClosingStock ASC, m.ReorderLevel DESC;
GO
/* STEP 39 — Stockout-prone medicines (rate). */
SELECT m.MedicineName, m.Category,
       SUM(i.StockoutFlag) AS StockoutEvents,
       COUNT(*) AS Snapshots,
       CAST(SUM(i.StockoutFlag)*100.0/COUNT(*) AS DECIMAL(10,2)) AS StockoutRatePct
FROM dbo.FactPharmacyInventory i JOIN dbo.DimMedicine m ON m.MedicineID=i.MedicineID
GROUP BY m.MedicineName,m.Category
HAVING SUM(i.StockoutFlag) > 0
ORDER BY StockoutRatePct DESC, StockoutEvents DESC;
GO
/* STEP 40 — Inventory value at risk proxy (latest closing stock * unit cost). */
WITH latest AS (SELECT MAX(SnapshotDateKey) AS MaxDateKey FROM dbo.FactPharmacyInventory)
SELECT dp.DepartmentName,
       CAST(SUM(i.ClosingStock * m.UnitCostUsd) AS DECIMAL(18,2)) AS ClosingStockValueUsd,
       SUM(i.ClosingStock) AS ClosingUnits
FROM dbo.FactPharmacyInventory i
JOIN latest l ON l.MaxDateKey=i.SnapshotDateKey
JOIN dbo.DimMedicine m ON m.MedicineID=i.MedicineID
JOIN dbo.DimDepartment dp ON dp.DepartmentID=i.DepartmentID
GROUP BY dp.DepartmentName ORDER BY ClosingStockValueUsd DESC;
GO
/* STEP 41 — Dispensed volume by department and category. */
SELECT dp.DepartmentName, m.Category, SUM(i.DispensedQty) AS DispensedQty
FROM dbo.FactPharmacyInventory i
JOIN dbo.DimMedicine m ON m.MedicineID=i.MedicineID
JOIN dbo.DimDepartment dp ON dp.DepartmentID=i.DepartmentID
GROUP BY dp.DepartmentName,m.Category
ORDER BY dp.DepartmentName, DispensedQty DESC;
GO
/* STEP 42 — Quarterly admissions and cost summary. */
SELECT d.[Year], DATEPART(QUARTER,d.FullDate) AS Qtr,
       COUNT(*) AS Admissions,
       CAST(SUM(a.TreatmentCostUsd) AS DECIMAL(18,2)) AS TreatmentCostUsd,
       CAST(AVG(CAST(a.WaitingMinutes AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgWaitMinutes
FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
GROUP BY d.[Year], DATEPART(QUARTER,d.FullDate)
ORDER BY d.[Year], Qtr;
GO
/* STEP 43 — Top diagnosis/proxy load: admissions by department and admission type. */
SELECT dp.DepartmentName, a.AdmissionType, COUNT(*) AS Admissions,
       CAST(AVG(CAST(a.WaitingMinutes AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgWaitMinutes
FROM dbo.FactAdmissions a JOIN dbo.DimDepartment dp ON dp.DepartmentID=a.DepartmentID
GROUP BY dp.DepartmentName,a.AdmissionType
ORDER BY Admissions DESC;
GO
/* STEP 44 — Patient city load. */
SELECT p.City, COUNT(*) AS Admissions,
       CAST(SUM(a.TotalBillUsd) AS DECIMAL(18,2)) AS TotalBillUsd
FROM dbo.FactAdmissions a JOIN dbo.DimPatient p ON p.PatientID=a.PatientID
GROUP BY p.City ORDER BY Admissions DESC;
GO
/* STEP 45 — Data quality invalid values. */
SELECT
 (SELECT COUNT(*) FROM dbo.FactAdmissions WHERE WaitingMinutes < 0 OR LengthOfStayDays < 0 OR TreatmentCostUsd < 0 OR TotalBillUsd < 0) AS BadAdmissions,
 (SELECT COUNT(*) FROM dbo.FactTreatment WHERE TreatmentCostUsd < 0) AS BadTreatments,
 (SELECT COUNT(*) FROM dbo.FactPharmacyInventory WHERE OpeningStock < 0 OR ReceivedQty < 0 OR DispensedQty < 0 OR ClosingStock < 0) AS BadInventory;
GO
/* STEP 46 — Data quality orphan keys. */
SELECT
 (SELECT COUNT(*) FROM dbo.FactAdmissions a LEFT JOIN dbo.DimPatient p ON p.PatientID=a.PatientID WHERE p.PatientID IS NULL) AS OrphanAdmissionPatient,
 (SELECT COUNT(*) FROM dbo.FactAdmissions a LEFT JOIN dbo.DimDepartment d ON d.DepartmentID=a.DepartmentID WHERE d.DepartmentID IS NULL) AS OrphanAdmissionDept,
 (SELECT COUNT(*) FROM dbo.FactTreatment t LEFT JOIN dbo.FactAdmissions a ON a.AdmissionID=t.AdmissionID WHERE a.AdmissionID IS NULL) AS OrphanTreatmentAdmission,
 (SELECT COUNT(*) FROM dbo.FactPharmacyInventory i LEFT JOIN dbo.DimMedicine m ON m.MedicineID=i.MedicineID WHERE m.MedicineID IS NULL) AS OrphanInventoryMedicine;
GO
/* STEP 47 — Audit row counts. */
SELECT 'DimDate' AS TableName, COUNT(*) AS [RowCount] FROM dbo.DimDate
UNION ALL SELECT 'DimDepartment', COUNT(*) FROM dbo.DimDepartment
UNION ALL SELECT 'DimDoctor', COUNT(*) FROM dbo.DimDoctor
UNION ALL SELECT 'DimPatient', COUNT(*) FROM dbo.DimPatient
UNION ALL SELECT 'DimMedicine', COUNT(*) FROM dbo.DimMedicine
UNION ALL SELECT 'FactAdmissions', COUNT(*) FROM dbo.FactAdmissions
UNION ALL SELECT 'FactTreatment', COUNT(*) FROM dbo.FactTreatment
UNION ALL SELECT 'FactPharmacyInventory', COUNT(*) FROM dbo.FactPharmacyInventory;
GO
/* STEP 48 — KPI reconciliation totals. */
SELECT
 (SELECT COUNT(*) FROM dbo.FactAdmissions) AS Admissions,
 (SELECT CAST(SUM(TreatmentCostUsd) AS DECIMAL(18,2)) FROM dbo.FactAdmissions) AS AdmissionTreatmentCostUsd,
 (SELECT CAST(SUM(TotalBillUsd) AS DECIMAL(18,2)) FROM dbo.FactAdmissions) AS TotalBillUsd,
 (SELECT CAST(SUM(TreatmentCostUsd) AS DECIMAL(18,2)) FROM dbo.FactTreatment) AS TreatmentLineCostUsd,
 (SELECT SUM(DispensedQty) FROM dbo.FactPharmacyInventory) AS DispensedQty,
 (SELECT SUM(StockoutFlag) FROM dbo.FactPharmacyInventory) AS StockoutEvents;
GO
