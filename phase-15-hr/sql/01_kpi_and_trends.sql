/* Phase 15 — Human Resources & Workforce Analytics
   Steps 01-24: headcount, attrition, recruitment, attendance */

-- STEP 01 — Headcount by month
WITH m AS (SELECT MonthStart, COUNT(*) Active FROM FactAttendance GROUP BY MonthStart)
SELECT MonthStart, Active FROM m ORDER BY MonthStart;

-- STEP 02 — Headcount by department
SELECT d.DepartmentName, AVG(x.Active) AvgHeadcount
FROM (SELECT DepartmentID, MonthStart, COUNT(*) Active FROM FactAttendance GROUP BY DepartmentID, MonthStart) x
JOIN DimDepartment d ON d.DepartmentID = x.DepartmentID
GROUP BY d.DepartmentName ORDER BY AvgHeadcount DESC;

-- STEP 03 — Monthly hires trend
SELECT FORMAT(HireDate, 'yyyy-MM') AS Month, COUNT(*) AS Hires
FROM DimEmployee WHERE HireDate >= '2024-01-01'
GROUP BY FORMAT(HireDate, 'yyyy-MM') ORDER BY Month;

-- STEP 04 — Monthly attrition (exits)
SELECT FORMAT(ExitDate, 'yyyy-MM') AS Month, COUNT(*) AS Exits
FROM FactExit GROUP BY FORMAT(ExitDate, 'yyyy-MM') ORDER BY Month;

-- STEP 05 — Attrition rate by month
WITH hc AS (
  SELECT MonthStart, COUNT(*) Active FROM FactAttendance GROUP BY MonthStart
), ex AS (
  SELECT FORMAT(ExitDate, 'yyyy-MM') Month, COUNT(*) Exits FROM FactExit GROUP BY FORMAT(ExitDate, 'yyyy-MM')
)
SELECT ex.Month, ex.Exits, hc.Active AS HeadcountStart,
       100.0 * ex.Exits / NULLIF(hc.Active, 0) AS AttritionRatePct
FROM ex JOIN hc ON hc.MonthStart = DATEFROMPARTS(LEFT(ex.Month,4), RIGHT(ex.Month,2), 1)
ORDER BY ex.Month;

-- STEP 06 — Attrition rate by department
WITH hc AS (
  SELECT DepartmentID, AVG(x.Active) AvgHeadcount
  FROM (SELECT DepartmentID, MonthStart, COUNT(*) Active FROM FactAttendance GROUP BY DepartmentID, MonthStart) x
  GROUP BY DepartmentID
), ex AS (
  SELECT DepartmentID, COUNT(*) Exits FROM FactExit GROUP BY DepartmentID
)
SELECT d.DepartmentName, ex.Exits, hc.AvgHeadcount,
       100.0 * ex.Exits / NULLIF(hc.AvgHeadcount, 0) AS AttritionRatePct
FROM ex JOIN hc ON hc.DepartmentID = ex.DepartmentID
JOIN DimDepartment d ON d.DepartmentID = ex.DepartmentID ORDER BY AttritionRatePct DESC;

-- STEP 07 — Attrition by tenure band
SELECT CASE WHEN TenureMonths < 12 THEN '<12 months'
            WHEN TenureMonths < 24 THEN '12-24 months'
            WHEN TenureMonths < 36 THEN '24-36 months' ELSE '36+ months' END AS TenureBand,
       COUNT(*) AS Exits, 100.0 * COUNT(*) / (SELECT COUNT(*) FROM FactExit) AS SharePct
FROM FactExit GROUP BY CASE WHEN TenureMonths < 12 THEN '<12 months'
            WHEN TenureMonths < 24 THEN '12-24 months'
            WHEN TenureMonths < 36 THEN '24-36 months' ELSE '36+ months' END;

-- STEP 08 — Attrition by exit reason
SELECT ExitReason, COUNT(*) AS Exits, 100.0 * COUNT(*) / (SELECT COUNT(*) FROM FactExit) AS SharePct
FROM FactExit GROUP BY ExitReason ORDER BY Exits DESC;

-- STEP 09 — Regrettable attrition share
SELECT COUNT(*) AS Exits, SUM(RegrettableFlag) AS RegrettableExits,
       100.0 * SUM(RegrettableFlag) / COUNT(*) AS RegrettableSharePct
FROM FactExit;

-- STEP 10 — Average tenure (active employees)
SELECT COUNT(*) AS ActiveEmployees, AVG(DATEDIFF(month, HireDate, '2025-12-31') / 12.0) AS AvgTenureYears
FROM DimEmployee WHERE ExitDate IS NULL OR ExitDate > '2025-12-31';

-- STEP 11 — Average tenure by department
SELECT d.DepartmentName, AVG(DATEDIFF(month, e.HireDate, '2025-12-31') / 12.0) AS AvgTenureYears
FROM DimEmployee e JOIN DimDepartment d ON d.DepartmentID = e.DepartmentID
WHERE e.ExitDate IS NULL OR e.ExitDate > '2025-12-31'
GROUP BY d.DepartmentName ORDER BY AvgTenureYears DESC;

-- STEP 12 — Applications by source
SELECT Source, COUNT(*) AS Applications, SUM(HiredFlag) AS Hires,
       100.0 * SUM(HiredFlag) / COUNT(*) AS HireRatePct
FROM FactApplication GROUP BY Source ORDER BY Applications DESC;

-- STEP 13 — Recruitment funnel
SELECT 'Applied' AS Stage, COUNT(*) AS Count FROM FactApplication WHERE StageCode >= 1
UNION ALL SELECT 'Screened', COUNT(*) FROM FactApplication WHERE StageCode >= 2
UNION ALL SELECT 'Interview', COUNT(*) FROM FactApplication WHERE StageCode >= 3
UNION ALL SELECT 'Offer', COUNT(*) FROM FactApplication WHERE StageCode >= 4
UNION ALL SELECT 'Hired', COUNT(*) FROM FactApplication WHERE StageCode >= 5;

-- STEP 14 — Time to hire (overall)
SELECT COUNT(*) AS Hires, AVG(1.0 * TimeToHireDays) AS AvgDays,
       MIN(TimeToHireDays) AS MinDays, MAX(TimeToHireDays) AS MaxDays
FROM FactApplication WHERE HiredFlag = 1;

-- STEP 15 — Time to hire by department
SELECT d.DepartmentName, AVG(1.0 * a.TimeToHireDays) AS AvgTimeToHireDays
FROM FactApplication a JOIN DimDepartment d ON d.DepartmentID = a.DepartmentID
WHERE a.HiredFlag = 1 GROUP BY d.DepartmentName ORDER BY AvgTimeToHireDays;

-- STEP 16 — Offer acceptance rate
SELECT COUNT(CASE WHEN StageCode >= 4 THEN 1 END) AS Offers, SUM(HiredFlag) AS Hires,
       100.0 * SUM(HiredFlag) / COUNT(CASE WHEN StageCode >= 4 THEN 1 END) AS OfferAcceptancePct
FROM FactApplication;

-- STEP 17 — Cost per hire by department
SELECT d.DepartmentName, COUNT(*) AS Hires, AVG(a.RecruitmentCostUsd) AS CostPerHire
FROM FactApplication a JOIN DimDepartment d ON d.DepartmentID = a.DepartmentID
WHERE a.HiredFlag = 1 GROUP BY d.DepartmentName ORDER BY CostPerHire DESC;

-- STEP 18 — Recruitment performance by source
SELECT Source, COUNT(*) AS Applications, SUM(HiredFlag) AS Hires,
       100.0 * SUM(HiredFlag) / COUNT(*) AS HireRatePct,
       AVG(CASE WHEN HiredFlag = 1 THEN 1.0 * TimeToHireDays END) AS AvgTimeToHire,
       AVG(CASE WHEN HiredFlag = 1 THEN RecruitmentCostUsd END) AS AvgCostPerHire
FROM FactApplication GROUP BY Source ORDER BY HireRatePct DESC;

-- STEP 19 — Monthly applications trend
SELECT FORMAT(AppliedDate, 'yyyy-MM') AS Month, COUNT(*) AS Applications
FROM FactApplication GROUP BY FORMAT(AppliedDate, 'yyyy-MM') ORDER BY Month;

-- STEP 20 — Monthly hires by department
SELECT FORMAT(e.HireDate, 'yyyy-MM') AS Month, d.DepartmentName, COUNT(*) AS Hires
FROM DimEmployee e JOIN DimDepartment d ON d.DepartmentID = e.DepartmentID
WHERE e.HireDate >= '2024-01-01'
GROUP BY FORMAT(e.HireDate, 'yyyy-MM'), d.DepartmentName ORDER BY Month, Hires DESC;

-- STEP 21 — Attendance rate by month
SELECT MonthStart, 100.0 * SUM(PresentDays) / SUM(WorkingDays) AS AttendanceRatePct,
       100.0 * SUM(AbsentDays) / SUM(WorkingDays) AS AbsenceRatePct
FROM FactAttendance GROUP BY MonthStart ORDER BY MonthStart;

-- STEP 22 — Attendance rate by department
SELECT d.DepartmentName, 100.0 * SUM(a.PresentDays) / SUM(a.WorkingDays) AS AttendanceRatePct
FROM FactAttendance a JOIN DimDepartment d ON d.DepartmentID = a.DepartmentID
GROUP BY d.DepartmentName ORDER BY AttendanceRatePct DESC;

-- STEP 23 — Absence rate by month
SELECT MonthStart, 100.0 * SUM(AbsentDays) / SUM(WorkingDays) AS AbsenceRatePct,
       100.0 * SUM(LateArrivals) / SUM(PresentDays) AS LateRatePct
FROM FactAttendance GROUP BY MonthStart ORDER BY MonthStart;

-- STEP 24 — Late arrival rate by department
SELECT d.DepartmentName, 100.0 * SUM(a.LateArrivals) / SUM(a.PresentDays) AS LateRatePct
FROM FactAttendance a JOIN DimDepartment d ON d.DepartmentID = a.DepartmentID
GROUP BY d.DepartmentName ORDER BY LateRatePct DESC;
