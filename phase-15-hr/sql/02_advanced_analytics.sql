/* Phase 15 — Human Resources & Workforce Analytics
   Steps 25-48: leave, productivity, payroll, mix, controls */

-- STEP 25 — Leave utilization by month
SELECT MonthStart, SUM(LeaveDays) AS LeaveDays, SUM(WorkingDays) AS WorkingDays,
       100.0 * SUM(LeaveDays) / SUM(WorkingDays) AS LeaveUtilizationPct
FROM FactAttendance GROUP BY MonthStart ORDER BY MonthStart;

-- STEP 26 — Output value by month
SELECT MonthStart, SUM(OutputUnits) AS OutputUnits, SUM(OutputValueUsd) AS OutputValueUsd,
       SUM(BillableHours) AS BillableHours
FROM FactProductivity GROUP BY MonthStart ORDER BY MonthStart;

-- STEP 27 — Output value by department
SELECT d.DepartmentName, SUM(p.OutputUnits) AS OutputUnits, SUM(p.OutputValueUsd) AS OutputValueUsd,
       COUNT(*) AS EmployeeMonths, SUM(p.OutputValueUsd) / COUNT(*) AS OutputValuePerEmployeeMonth
FROM FactProductivity p JOIN DimDepartment d ON d.DepartmentID = p.DepartmentID
GROUP BY d.DepartmentName ORDER BY OutputValueUsd DESC;

-- STEP 28 — Output value per payroll dollar by department
SELECT d.DepartmentName, SUM(p.OutputValueUsd) AS OutputValueUsd, SUM(y.TotalCostUsd) AS PayrollCostUsd,
       SUM(p.OutputValueUsd) / NULLIF(SUM(y.TotalCostUsd), 0) AS RevenuePerPayrollDollar
FROM FactProductivity p JOIN DimDepartment d ON d.DepartmentID = p.DepartmentID
JOIN FactPayroll y ON y.EmployeeID = p.EmployeeID AND y.MonthStart = p.MonthStart
GROUP BY d.DepartmentName ORDER BY RevenuePerPayrollDollar DESC;

-- STEP 29 — Output value per working day by department
SELECT d.DepartmentName, SUM(p.OutputValueUsd) AS OutputValueUsd, SUM(a.PresentDays) AS PresentDays,
       SUM(p.OutputValueUsd) / NULLIF(SUM(a.PresentDays), 0) AS OutputValuePerWorkingDay
FROM FactProductivity p JOIN DimDepartment d ON d.DepartmentID = p.DepartmentID
JOIN FactAttendance a ON a.EmployeeID = p.EmployeeID AND a.MonthStart = p.MonthStart
GROUP BY d.DepartmentName ORDER BY OutputValuePerWorkingDay DESC;

-- STEP 30 — Payroll cost by month
SELECT MonthStart, SUM(BasePayUsd) AS BasePayUsd, SUM(BenefitsUsd) AS BenefitsUsd,
       SUM(OvertimePayUsd) AS OvertimePayUsd, SUM(TrainingCostUsd) AS TrainingCostUsd,
       SUM(TotalCostUsd) AS TotalCostUsd
FROM FactPayroll GROUP BY MonthStart ORDER BY MonthStart;

-- STEP 31 — Payroll cost by department
SELECT d.DepartmentName, SUM(y.BasePayUsd) AS BasePayUsd, SUM(y.BenefitsUsd) AS BenefitsUsd,
       SUM(y.OvertimePayUsd) AS OvertimePayUsd, SUM(y.TrainingCostUsd) AS TrainingCostUsd,
       SUM(y.TotalCostUsd) AS TotalCostUsd, COUNT(*) AS EmployeeMonths
FROM FactPayroll y JOIN DimDepartment d ON d.DepartmentID = y.DepartmentID
GROUP BY d.DepartmentName ORDER BY TotalCostUsd DESC;

-- STEP 32 — Average monthly cost per employee by department
SELECT d.DepartmentName, COUNT(*) AS EmployeeMonths, AVG(y.TotalCostUsd) AS AvgMonthlyCostPerEmployee
FROM FactPayroll y JOIN DimDepartment d ON d.DepartmentID = y.DepartmentID
GROUP BY d.DepartmentName ORDER BY AvgMonthlyCostPerEmployee DESC;

-- STEP 33 — Overtime share of payroll by department
SELECT d.DepartmentName, SUM(y.OvertimePayUsd) AS OvertimePayUsd, SUM(y.TotalCostUsd) AS TotalCostUsd,
       100.0 * SUM(y.OvertimePayUsd) / SUM(y.TotalCostUsd) AS OvertimeSharePct
FROM FactPayroll y JOIN DimDepartment d ON d.DepartmentID = y.DepartmentID
GROUP BY d.DepartmentName ORDER BY OvertimeSharePct DESC;

-- STEP 34 — Benefits share of payroll by department
SELECT d.DepartmentName, SUM(y.BenefitsUsd) AS BenefitsUsd, SUM(y.TotalCostUsd) AS TotalCostUsd,
       100.0 * SUM(y.BenefitsUsd) / SUM(y.TotalCostUsd) AS BenefitsSharePct
FROM FactPayroll y JOIN DimDepartment d ON d.DepartmentID = y.DepartmentID
GROUP BY d.DepartmentName ORDER BY BenefitsSharePct DESC;

-- STEP 35 — Training investment by department
SELECT d.DepartmentName, SUM(y.TrainingCostUsd) AS TrainingCostUsd
FROM FactPayroll y JOIN DimDepartment d ON d.DepartmentID = y.DepartmentID
GROUP BY d.DepartmentName ORDER BY TrainingCostUsd DESC;

-- STEP 36 — Output value versus payroll cost by month
SELECT p.MonthStart, SUM(p.OutputValueUsd) AS OutputValueUsd, SUM(y.TotalCostUsd) AS TotalCostUsd,
       SUM(p.OutputValueUsd) / NULLIF(SUM(y.TotalCostUsd), 0) AS OutputPerPayrollDollar
FROM FactProductivity p JOIN FactPayroll y ON y.EmployeeID = p.EmployeeID AND y.MonthStart = p.MonthStart
GROUP BY p.MonthStart ORDER BY p.MonthStart;

-- STEP 37 — Salary band distribution
SELECT CASE WHEN MonthlySalaryUsd < 3000 THEN '< $3k'
            WHEN MonthlySalaryUsd < 5000 THEN '$3-5k'
            WHEN MonthlySalaryUsd < 8000 THEN '$5-8k'
            WHEN MonthlySalaryUsd < 12000 THEN '$8-12k' ELSE '$12k+' END AS SalaryBand,
       COUNT(*) AS Employees,
       100.0 * COUNT(*) / (SELECT COUNT(*) FROM DimEmployee) AS SharePct
FROM DimEmployee GROUP BY CASE WHEN MonthlySalaryUsd < 3000 THEN '< $3k'
            WHEN MonthlySalaryUsd < 5000 THEN '$3-5k'
            WHEN MonthlySalaryUsd < 8000 THEN '$5-8k'
            WHEN MonthlySalaryUsd < 12000 THEN '$8-12k' ELSE '$12k+' END;

-- STEP 38 — Gender diversity (overall)
SELECT Gender, COUNT(*) AS Employees, 100.0 * COUNT(*) / (SELECT COUNT(*) FROM DimEmployee) AS SharePct
FROM DimEmployee GROUP BY Gender ORDER BY Employees DESC;

-- STEP 39 — Female representation by department
SELECT d.DepartmentName,
       100.0 * SUM(CASE WHEN e.Gender = 'Female' THEN 1 ELSE 0 END) / COUNT(*) AS FemaleSharePct
FROM DimEmployee e JOIN DimDepartment d ON d.DepartmentID = e.DepartmentID
GROUP BY d.DepartmentName ORDER BY FemaleSharePct DESC;

-- STEP 40 — Age band distribution
SELECT AgeBand, COUNT(*) AS Employees, 100.0 * COUNT(*) / (SELECT COUNT(*) FROM DimEmployee) AS SharePct
FROM DimEmployee GROUP BY AgeBand ORDER BY AgeBand;

-- STEP 41 — Employment type mix
SELECT EmploymentType, COUNT(*) AS Employees, 100.0 * COUNT(*) / (SELECT COUNT(*) FROM DimEmployee) AS SharePct
FROM DimEmployee GROUP BY EmploymentType ORDER BY Employees DESC;

-- STEP 42 — Performance rating distribution
SELECT PerformanceRating, COUNT(*) AS Employees,
       100.0 * COUNT(*) / (SELECT COUNT(*) FROM DimEmployee) AS SharePct
FROM DimEmployee GROUP BY PerformanceRating ORDER BY PerformanceRating;

-- STEP 43 — Attrition by performance rating
SELECT e.PerformanceRating, COUNT(f.ExitID) AS Exits, COUNT(e.EmployeeID) AS Headcount,
       100.0 * COUNT(f.ExitID) / COUNT(e.EmployeeID) AS ExitRatePct
FROM DimEmployee e LEFT JOIN FactExit f ON f.EmployeeID = e.EmployeeID
GROUP BY e.PerformanceRating ORDER BY e.PerformanceRating;

-- STEP 44 — Output value per employee by department
SELECT d.DepartmentName, COUNT(*) AS EmployeeMonths,
       SUM(p.OutputValueUsd) / COUNT(*) AS OutputValuePerEmployee
FROM FactProductivity p JOIN DimDepartment d ON d.DepartmentID = p.DepartmentID
GROUP BY d.DepartmentName ORDER BY OutputValuePerEmployee DESC;

-- STEP 45 — Workforce cost profile by department
SELECT d.DepartmentName, COUNT(*) AS Employees, AVG(e.MonthlySalaryUsd) AS AvgSalary,
       AVG(1.0 * e.PerformanceRating) AS AvgRating
FROM DimEmployee e JOIN DimDepartment d ON d.DepartmentID = e.DepartmentID
GROUP BY d.DepartmentName ORDER BY AvgSalary DESC;

-- STEP 46 — Data quality: null and invalid records
SELECT
  (SELECT COUNT(*) FROM DimEmployee WHERE MonthlySalaryUsd <= 0) AS NegativeSalary,
  (SELECT COUNT(*) FROM FactAttendance WHERE PresentDays > WorkingDays OR PresentDays < 0) AS BadAttendance,
  (SELECT COUNT(*) FROM FactProductivity WHERE OutputValueUsd < 0) AS NegativeOutput,
  (SELECT COUNT(*) FROM DimEmployee WHERE ExitDate IS NOT NULL AND ExitReason IS NULL) AS MissingExitReason,
  (SELECT COUNT(*) FROM DimEmployee WHERE ExitDate IS NOT NULL AND HireDate > ExitDate) AS HireAfterExit;

-- STEP 47 — Data quality: orphan foreign keys
SELECT
  (SELECT COUNT(*) FROM DimEmployee e LEFT JOIN DimDepartment d ON d.DepartmentID = e.DepartmentID WHERE d.DepartmentID IS NULL) AS OrphanEmployeeDept,
  (SELECT COUNT(*) FROM DimEmployee e LEFT JOIN DimPosition p ON p.PositionID = e.PositionID WHERE p.PositionID IS NULL) AS OrphanEmployeePosition,
  (SELECT COUNT(*) FROM FactAttendance a LEFT JOIN DimEmployee e ON e.EmployeeID = a.EmployeeID WHERE e.EmployeeID IS NULL) AS OrphanAttendanceEmployee,
  (SELECT COUNT(*) FROM FactPayroll y LEFT JOIN DimEmployee e ON e.EmployeeID = y.EmployeeID WHERE e.EmployeeID IS NULL) AS OrphanPayrollEmployee,
  (SELECT COUNT(*) FROM FactApplication a LEFT JOIN DimDepartment d ON d.DepartmentID = a.DepartmentID WHERE d.DepartmentID IS NULL) AS OrphanApplicationDept;

-- STEP 48 — KPI control totals
SELECT
  (SELECT COUNT(*) FROM DimEmployee) AS Employees,
  (SELECT COUNT(*) FROM DimEmployee WHERE ExitDate IS NULL OR ExitDate > '2025-12-31') AS ActiveEmployees,
  (SELECT COUNT(*) FROM DimEmployee WHERE HireDate >= '2024-01-01') AS Hires,
  (SELECT COUNT(*) FROM FactExit) AS Exits,
  (SELECT COUNT(*) FROM FactApplication) AS Applications,
  (SELECT SUM(HiredFlag) FROM FactApplication) AS RecruitmentHires,
  (SELECT SUM(TotalCostUsd) FROM FactPayroll) AS PayrollCostUsd,
  (SELECT SUM(OutputValueUsd) FROM FactProductivity) AS OutputValueUsd,
  (SELECT AVG(1.0 * TimeToHireDays) FROM FactApplication WHERE HiredFlag = 1) AS AvgTimeToHireDays;
