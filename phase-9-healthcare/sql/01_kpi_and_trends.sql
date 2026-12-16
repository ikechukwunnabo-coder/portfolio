USE HealthcareAnalytics;
GO
/* STEP 1 — Monthly admissions trend. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart, COUNT(*) AS Admissions
FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 2 — Monthly admissions by admission type. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart, a.AdmissionType, COUNT(*) AS Admissions
FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
GROUP BY d.[Year],d.[Month],a.AdmissionType ORDER BY d.[Year],d.[Month],a.AdmissionType;
GO
/* STEP 3 — Monthly average waiting time. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       CAST(AVG(CAST(a.WaitingMinutes AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgWaitMinutes,
       CAST(AVG(CAST(a.LengthOfStayDays AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgLOS
FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 4 — Monthly treatment and billing totals. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       CAST(SUM(a.TreatmentCostUsd) AS DECIMAL(18,2)) AS TreatmentCostUsd,
       CAST(SUM(a.TotalBillUsd) AS DECIMAL(18,2)) AS TotalBillUsd
FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 5 — Monthly bed-days used. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       SUM(a.BedDays) AS BedDays
FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 6 — Admissions by department. */
SELECT dp.DepartmentName, COUNT(*) AS Admissions,
       CAST(AVG(CAST(a.WaitingMinutes AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgWaitMinutes,
       CAST(SUM(a.TotalBillUsd) AS DECIMAL(18,2)) AS TotalBillUsd
FROM dbo.FactAdmissions a JOIN dbo.DimDepartment dp ON dp.DepartmentID=a.DepartmentID
GROUP BY dp.DepartmentName ORDER BY Admissions DESC;
GO
/* STEP 7 — Bed utilization proxy by department/month (bed-days / capacity / days). */
WITH m AS (
  SELECT a.DepartmentID, d.[Year], d.[Month], COUNT(DISTINCT d.DateKey) AS DaysInMonth, SUM(a.BedDays) AS BedDays
  FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
  GROUP BY a.DepartmentID,d.[Year],d.[Month]
)
SELECT dp.DepartmentName, m.[Year], m.[Month],
       CAST(m.BedDays*100.0/NULLIF(dp.BedCapacity*m.DaysInMonth,0) AS DECIMAL(10,2)) AS BedUtilizationPct
FROM m JOIN dbo.DimDepartment dp ON dp.DepartmentID=m.DepartmentID
ORDER BY dp.DepartmentName,m.[Year],m.[Month];
GO
/* STEP 8 — Waiting time by triage level. */
SELECT TriageLevel, COUNT(*) AS Admissions,
       CAST(AVG(CAST(WaitingMinutes AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgWaitMinutes,
       MAX(WaitingMinutes) AS MaxWaitMinutes
FROM dbo.FactAdmissions GROUP BY TriageLevel ORDER BY AvgWaitMinutes DESC;
GO
/* STEP 9 — Waiting time by admission type. */
SELECT AdmissionType, COUNT(*) AS Admissions,
       CAST(AVG(CAST(WaitingMinutes AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgWaitMinutes,
       CAST(AVG(CAST(LengthOfStayDays AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgLOS
FROM dbo.FactAdmissions GROUP BY AdmissionType ORDER BY AvgWaitMinutes DESC;
GO
/* STEP 10 — Top 10 doctors by admissions. */
SELECT TOP 10 doc.DoctorName, dp.DepartmentName, COUNT(*) AS Admissions,
       CAST(AVG(CAST(a.WaitingMinutes AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgWaitMinutes
FROM dbo.FactAdmissions a JOIN dbo.DimDoctor doc ON doc.DoctorID=a.DoctorID JOIN dbo.DimDepartment dp ON dp.DepartmentID=doc.DepartmentID
GROUP BY doc.DoctorName, dp.DepartmentName ORDER BY Admissions DESC;
GO
/* STEP 11 — Outcomes distribution. */
SELECT Outcome, COUNT(*) AS Admissions,
       CAST(COUNT(*)*100.0/SUM(COUNT(*)) OVER() AS DECIMAL(10,2)) AS SharePct
FROM dbo.FactAdmissions GROUP BY Outcome ORDER BY Admissions DESC;
GO
/* STEP 12 — Readmission rate by department. */
SELECT dp.DepartmentName,
       COUNT(*) AS Admissions,
       SUM(CASE WHEN a.Readmitted30d=1 THEN 1 ELSE 0 END) AS Readmissions30d,
       CAST(SUM(CASE WHEN a.Readmitted30d=1 THEN 1 ELSE 0 END)*100.0/COUNT(*) AS DECIMAL(10,2)) AS ReadmissionRatePct
FROM dbo.FactAdmissions a JOIN dbo.DimDepartment dp ON dp.DepartmentID=a.DepartmentID
GROUP BY dp.DepartmentName ORDER BY ReadmissionRatePct DESC;
GO
/* STEP 13 — Average treatment cost by department. */
SELECT dp.DepartmentName,
       CAST(AVG(a.TreatmentCostUsd) AS DECIMAL(18,2)) AS AvgTreatmentCostUsd,
       CAST(SUM(a.TreatmentCostUsd) AS DECIMAL(18,2)) AS TotalTreatmentCostUsd
FROM dbo.FactAdmissions a JOIN dbo.DimDepartment dp ON dp.DepartmentID=a.DepartmentID
GROUP BY dp.DepartmentName ORDER BY TotalTreatmentCostUsd DESC;
GO
/* STEP 14 — Treatment type mix and cost. */
SELECT t.TreatmentType, COUNT(*) AS TreatmentCount,
       CAST(SUM(t.TreatmentCostUsd) AS DECIMAL(18,2)) AS TotalCostUsd,
       CAST(AVG(t.TreatmentCostUsd) AS DECIMAL(18,2)) AS AvgCostUsd
FROM dbo.FactTreatment t GROUP BY t.TreatmentType ORDER BY TotalCostUsd DESC;
GO
/* STEP 15 — Monthly treatment cost by treatment type (top-level rollup). */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       CAST(SUM(t.TreatmentCostUsd) AS DECIMAL(18,2)) AS TreatmentCostUsd
FROM dbo.FactTreatment t JOIN dbo.DimDate d ON d.DateKey=t.TreatmentDateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 16 — Length of stay distribution bucket. */
SELECT CASE WHEN LengthOfStayDays <=2 THEN '1-2 days'
            WHEN LengthOfStayDays <=5 THEN '3-5 days'
            WHEN LengthOfStayDays <=10 THEN '6-10 days'
            ELSE '11+ days' END AS LOSBucket,
       COUNT(*) AS Admissions
FROM dbo.FactAdmissions
GROUP BY CASE WHEN LengthOfStayDays <=2 THEN '1-2 days'
            WHEN LengthOfStayDays <=5 THEN '3-5 days'
            WHEN LengthOfStayDays <=10 THEN '6-10 days'
            ELSE '11+ days' END
ORDER BY Admissions DESC;
GO
/* STEP 17 — Waiting-time SLA proxy (<=60 min). */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       SUM(CASE WHEN a.WaitingMinutes <= 60 THEN 1 ELSE 0 END) AS Within60Min,
       COUNT(*) AS Admissions,
       CAST(SUM(CASE WHEN a.WaitingMinutes <= 60 THEN 1 ELSE 0 END)*100.0/COUNT(*) AS DECIMAL(10,2)) AS PctWithin60Min
FROM dbo.FactAdmissions a JOIN dbo.DimDate d ON d.DateKey=a.AdmissionDateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 18 — Admissions by insurance type. */
SELECT p.InsuranceType, COUNT(*) AS Admissions,
       CAST(SUM(a.TotalBillUsd) AS DECIMAL(18,2)) AS TotalBillUsd,
       CAST(AVG(a.TotalBillUsd) AS DECIMAL(18,2)) AS AvgBillUsd
FROM dbo.FactAdmissions a JOIN dbo.DimPatient p ON p.PatientID=a.PatientID
GROUP BY p.InsuranceType ORDER BY Admissions DESC;
GO
/* STEP 19 — Average age proxy by department (based on admission year). */
SELECT dp.DepartmentName,
       CAST(AVG(2025 - p.BirthYear) AS DECIMAL(10,2)) AS AvgAgeProxy
FROM dbo.FactAdmissions a JOIN dbo.DimPatient p ON p.PatientID=a.PatientID JOIN dbo.DimDepartment dp ON dp.DepartmentID=a.DepartmentID
GROUP BY dp.DepartmentName ORDER BY AvgAgeProxy DESC;
GO
/* STEP 20 — Monthly pharmacy dispensed quantity. */
SELECT d.[Year], d.[Month], MIN(d.FullDate) AS MonthStart,
       SUM(i.DispensedQty) AS DispensedQty,
       SUM(i.StockoutFlag) AS StockoutEvents
FROM dbo.FactPharmacyInventory i JOIN dbo.DimDate d ON d.DateKey=i.SnapshotDateKey
GROUP BY d.[Year],d.[Month] ORDER BY d.[Year],d.[Month];
GO
/* STEP 21 — Top medicines by dispensed quantity. */
SELECT TOP 10 m.MedicineName, m.Category,
       SUM(i.DispensedQty) AS DispensedQty,
       SUM(i.ClosingStock) AS ClosingStockSnapshotSum
FROM dbo.FactPharmacyInventory i JOIN dbo.DimMedicine m ON m.MedicineID=i.MedicineID
GROUP BY m.MedicineName,m.Category ORDER BY DispensedQty DESC;
GO
/* STEP 22 — Stockout events by medicine. */
SELECT TOP 10 m.MedicineName, m.Category, SUM(i.StockoutFlag) AS StockoutEvents,
       SUM(i.DispensedQty) AS DispensedQty
FROM dbo.FactPharmacyInventory i JOIN dbo.DimMedicine m ON m.MedicineID=i.MedicineID
GROUP BY m.MedicineName,m.Category ORDER BY StockoutEvents DESC, DispensedQty DESC;
GO
/* STEP 23 — Stockout events by department. */
SELECT dp.DepartmentName, SUM(i.StockoutFlag) AS StockoutEvents,
       SUM(i.DispensedQty) AS DispensedQty
FROM dbo.FactPharmacyInventory i JOIN dbo.DimDepartment dp ON dp.DepartmentID=i.DepartmentID
GROUP BY dp.DepartmentName ORDER BY StockoutEvents DESC;
GO
/* STEP 24 — Inventory turnover proxy by medicine category. */
SELECT m.Category,
       SUM(i.DispensedQty) AS DispensedQty,
       CAST(AVG(CAST(i.ClosingStock AS DECIMAL(10,2))) AS DECIMAL(10,2)) AS AvgClosingStock,
       CAST(SUM(i.DispensedQty)/NULLIF(AVG(NULLIF(i.ClosingStock,0)),0) AS DECIMAL(10,2)) AS TurnoverProxy
FROM dbo.FactPharmacyInventory i JOIN dbo.DimMedicine m ON m.MedicineID=i.MedicineID
GROUP BY m.Category ORDER BY TurnoverProxy DESC;
GO
