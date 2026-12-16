-- Phase 12: Education & EdTech Analytics
-- Database: EducationAnalytics (synthetic/practice model)
-- Script: 02_advanced_analytics.sql
-- Steps 25-48

/* STEP 25: Correlation proxy - attendance vs score by student */
SELECT st.StudentCode,
       AVG(CAST(att.PresentFlag AS float))*100 AS AttendanceRatePct,
       AVG(asmt.Score/asmt.MaxScore*100.0) AS AvgScorePct
FROM dbo.DimStudent st
LEFT JOIN dbo.FactAttendance att ON att.StudentID=st.StudentID
LEFT JOIN dbo.FactAssessment asmt ON asmt.StudentID=st.StudentID
GROUP BY st.StudentCode;
GO

/* STEP 26: Attendance bucket vs average score */
WITH s_att AS (
  SELECT StudentID, AVG(CAST(PresentFlag AS float))*100 AS AttendanceRatePct FROM dbo.FactAttendance GROUP BY StudentID
), s_score AS (
  SELECT StudentID, AVG(Score/MaxScore*100.0) AS AvgScorePct FROM dbo.FactAssessment GROUP BY StudentID
)
SELECT CASE WHEN a.AttendanceRatePct < 75 THEN '<75%'
            WHEN a.AttendanceRatePct < 90 THEN '75-89%'
            ELSE '90%+' END AS AttendanceBucket,
       AVG(s.AvgScorePct) AS AvgScorePct, COUNT(*) AS Students
FROM s_att a JOIN s_score s ON s.StudentID=a.StudentID
GROUP BY CASE WHEN a.AttendanceRatePct < 75 THEN '<75%' WHEN a.AttendanceRatePct < 90 THEN '75-89%' ELSE '90%+' END
ORDER BY AttendanceBucket;
GO

/* STEP 27: Late attendance by term */
SELECT Term, SUM(LateFlag) AS LateArrivals, COUNT(*) AS AttendanceRecords,
       AVG(CAST(LateFlag AS float))*100 AS LateRatePct
FROM dbo.FactAttendance
GROUP BY Term
ORDER BY Term;
GO

/* STEP 28: Assessment performance by type */
SELECT AssessmentType, AVG(Score/MaxScore*100.0) AS AvgScorePct, COUNT(*) AS Records
FROM dbo.FactAssessment
GROUP BY AssessmentType
ORDER BY AvgScorePct DESC;
GO

/* STEP 29: Subject difficulty proxy (lowest pass rates) */
SELECT sub.SubjectName,
       AVG(a.Score/a.MaxScore*100.0) AS AvgScorePct,
       AVG(CASE WHEN a.Score/a.MaxScore>=0.5 THEN 1.0 ELSE 0 END)*100 AS PassRatePct
FROM dbo.FactAssessment a JOIN dbo.DimSubject sub ON sub.SubjectID=a.SubjectID
GROUP BY sub.SubjectName
ORDER BY PassRatePct ASC;
GO

/* STEP 30: Program performance comparison */
SELECT s.Program, AVG(a.Score/a.MaxScore*100.0) AS AvgScorePct,
       AVG(CASE WHEN a.Score/a.MaxScore>=0.5 THEN 1.0 ELSE 0 END)*100 AS PassRatePct
FROM dbo.FactAssessment a JOIN dbo.DimStudent s ON s.StudentID=a.StudentID
GROUP BY s.Program
ORDER BY AvgScorePct DESC;
GO

/* STEP 31: Gender performance comparison */
SELECT s.Gender, AVG(a.Score/a.MaxScore*100.0) AS AvgScorePct, COUNT(DISTINCT s.StudentID) AS Students
FROM dbo.FactAssessment a JOIN dbo.DimStudent s ON s.StudentID=a.StudentID
GROUP BY s.Gender
ORDER BY AvgScorePct DESC;
GO

/* STEP 32: Teacher value-add proxy (score vs dept avg) */
WITH t AS (
  SELECT a.TeacherID, AVG(a.Score/a.MaxScore*100.0) AS TeacherAvg
  FROM dbo.FactAssessment a GROUP BY a.TeacherID
), d AS (
  SELECT dt.Department, AVG(a.Score/a.MaxScore*100.0) AS DeptAvg
  FROM dbo.FactAssessment a JOIN dbo.DimTeacher dt ON dt.TeacherID=a.TeacherID GROUP BY dt.Department
)
SELECT dt.TeacherCode, dt.Department, t.TeacherAvg, d.DeptAvg, (t.TeacherAvg-d.DeptAvg) AS VsDeptPct
FROM t JOIN dbo.DimTeacher dt ON dt.TeacherID=t.TeacherID JOIN d ON d.Department=dt.Department
ORDER BY VsDeptPct DESC;
GO

/* STEP 33: Students at academic risk (low score and low attendance) */
WITH s_att AS (SELECT StudentID, AVG(CAST(PresentFlag AS float))*100 AS AttendanceRatePct FROM dbo.FactAttendance GROUP BY StudentID),
     s_score AS (SELECT StudentID, AVG(Score/MaxScore*100.0) AS AvgScorePct FROM dbo.FactAssessment GROUP BY StudentID)
SELECT st.StudentCode, st.Program, a.AttendanceRatePct, sc.AvgScorePct
FROM dbo.DimStudent st
JOIN s_att a ON a.StudentID=st.StudentID
JOIN s_score sc ON sc.StudentID=st.StudentID
WHERE a.AttendanceRatePct < 75 OR sc.AvgScorePct < 50
ORDER BY sc.AvgScorePct ASC, a.AttendanceRatePct ASC;
GO

/* STEP 34: Fee collection rate trend */
SELECT Term, SUM(AmountPaidUsd)/NULLIF(SUM(AmountDueUsd),0)*100 AS CollectionRatePct
FROM dbo.FactFeePayment
GROUP BY Term
ORDER BY Term;
GO

/* STEP 35: Discount impact */
SELECT Term, SUM(DiscountUsd) AS DiscountUsd, SUM(AmountDueUsd) AS AmountDueUsd, SUM(AmountPaidUsd) AS AmountPaidUsd
FROM dbo.FactFeePayment
GROUP BY Term
ORDER BY Term;
GO

/* STEP 36: Unpaid balance aging proxy by term */
SELECT Term, SUM(CASE WHEN PaymentStatus='Unpaid' THEN BalanceUsd ELSE 0 END) AS UnpaidBalanceUsd,
       SUM(CASE WHEN PaymentStatus='Partial' THEN BalanceUsd ELSE 0 END) AS PartialBalanceUsd,
       SUM(BalanceUsd) AS TotalBalanceUsd
FROM dbo.FactFeePayment
GROUP BY Term
ORDER BY Term;
GO

/* STEP 37: Revenue at risk (students with balance and low attendance) */
WITH bal AS (SELECT StudentID, SUM(BalanceUsd) AS BalanceUsd FROM dbo.FactFeePayment GROUP BY StudentID),
     att AS (SELECT StudentID, AVG(CAST(PresentFlag AS float))*100 AS AttendanceRatePct FROM dbo.FactAttendance GROUP BY StudentID)
SELECT st.StudentCode, st.Program, bal.BalanceUsd, att.AttendanceRatePct
FROM bal JOIN att ON att.StudentID=bal.StudentID JOIN dbo.DimStudent st ON st.StudentID=bal.StudentID
WHERE bal.BalanceUsd > 0
ORDER BY bal.BalanceUsd DESC;
GO

/* STEP 38: Class delivery mode performance */
SELECT c.DeliveryMode, AVG(a.Score/a.MaxScore*100.0) AS AvgScorePct,
       AVG(CAST(att.PresentFlag AS float))*100 AS AttendanceRatePct
FROM dbo.DimClass c
LEFT JOIN dbo.FactAssessment a ON a.ClassID=c.ClassID
LEFT JOIN dbo.FactAttendance att ON att.ClassID=c.ClassID
GROUP BY c.DeliveryMode;
GO

/* STEP 39: Capacity utilization by subject */
SELECT sub.SubjectName, AVG(1.0*e.Enrollments/c.Capacity)*100 AS FillRatePct
FROM dbo.DimClass c
JOIN dbo.DimSubject sub ON sub.SubjectID=c.SubjectID
JOIN (SELECT ClassID, COUNT(*) AS Enrollments FROM dbo.FactEnrollment GROUP BY ClassID) e ON e.ClassID=c.ClassID
GROUP BY sub.SubjectName
ORDER BY FillRatePct DESC;
GO

/* STEP 40: Retention proxy (active in next term) */
WITH t AS (SELECT DISTINCT StudentID, Term FROM dbo.FactEnrollment)
SELECT a.Term, COUNT(DISTINCT a.StudentID) AS Students,
       COUNT(DISTINCT b.StudentID) AS ReturnedNextTerm,
       1.0*COUNT(DISTINCT b.StudentID)/NULLIF(COUNT(DISTINCT a.StudentID),0)*100 AS RetentionPct
FROM t a LEFT JOIN t b ON b.StudentID=a.StudentID AND b.Term > a.Term
GROUP BY a.Term
ORDER BY a.Term;
GO

/* STEP 41: Best performing classes */
SELECT TOP 10 c.ClassCode, sub.SubjectName, t.TeacherCode, AVG(a.Score/a.MaxScore*100.0) AS AvgScorePct
FROM dbo.FactAssessment a
JOIN dbo.DimClass c ON c.ClassID=a.ClassID
JOIN dbo.DimSubject sub ON sub.SubjectID=a.SubjectID
JOIN dbo.DimTeacher t ON t.TeacherID=a.TeacherID
GROUP BY c.ClassCode, sub.SubjectName, t.TeacherCode
ORDER BY AvgScorePct DESC;
GO

/* STEP 42: Worst performing classes */
SELECT TOP 10 c.ClassCode, sub.SubjectName, t.TeacherCode, AVG(a.Score/a.MaxScore*100.0) AS AvgScorePct
FROM dbo.FactAssessment a
JOIN dbo.DimClass c ON c.ClassID=a.ClassID
JOIN dbo.DimSubject sub ON sub.SubjectID=a.SubjectID
JOIN dbo.DimTeacher t ON t.TeacherID=a.TeacherID
GROUP BY c.ClassCode, sub.SubjectName, t.TeacherCode
ORDER BY AvgScorePct ASC;
GO

/* STEP 43: Monthly attendance trend */
SELECT d.Year, d.Month, d.MonthName, AVG(CAST(a.PresentFlag AS float))*100 AS AttendanceRatePct
FROM dbo.FactAttendance a JOIN dbo.DimDate d ON d.DateKey=a.DateKey
GROUP BY d.Year, d.Month, d.MonthName
ORDER BY d.Year, d.Month;
GO

/* STEP 44: Monthly fee collection trend */
SELECT d.Year, d.Month, d.MonthName, SUM(f.AmountPaidUsd) AS AmountPaidUsd, SUM(f.BalanceUsd) AS BalanceUsd
FROM dbo.FactFeePayment f JOIN dbo.DimDate d ON d.DateKey=f.DateKey
GROUP BY d.Year, d.Month, d.MonthName
ORDER BY d.Year, d.Month;
GO

/* STEP 45: Scholarship/discount share */
SELECT CASE WHEN DiscountUsd>0 THEN 'Discounted' ELSE 'No discount' END AS DiscountFlag,
       COUNT(*) AS StudentsTerms, SUM(DiscountUsd) AS DiscountUsd, SUM(AmountPaidUsd) AS AmountPaidUsd
FROM dbo.FactFeePayment
GROUP BY CASE WHEN DiscountUsd>0 THEN 'Discounted' ELSE 'No discount' END;
GO

/* STEP 46: Data quality - null/invalid checks */
SELECT
  SUM(CASE WHEN StudentID IS NULL THEN 1 ELSE 0 END) AS NullStudentRefs,
  SUM(CASE WHEN Score < 0 OR Score > MaxScore THEN 1 ELSE 0 END) AS InvalidScores
FROM dbo.FactAssessment;
GO

/* STEP 47: Data quality - orphan keys */
SELECT
  SUM(CASE WHEN s.StudentID IS NULL THEN 1 ELSE 0 END) AS OrphanEnrollmentStudents,
  SUM(CASE WHEN c.ClassID IS NULL THEN 1 ELSE 0 END) AS OrphanEnrollmentClasses
FROM dbo.FactEnrollment f
LEFT JOIN dbo.DimStudent s ON s.StudentID=f.StudentID
LEFT JOIN dbo.DimClass c ON c.ClassID=f.ClassID;
GO

/* STEP 48: KPI control totals */
SELECT
  (SELECT COUNT(DISTINCT StudentID) FROM dbo.DimStudent) AS Students,
  (SELECT COUNT(*) FROM dbo.FactEnrollment) AS Enrollments,
  (SELECT AVG(Score/MaxScore*100.0) FROM dbo.FactAssessment) AS AvgScorePct,
  (SELECT AVG(CAST(PresentFlag AS float))*100.0 FROM dbo.FactAttendance) AS AttendanceRatePct,
  (SELECT SUM(AmountDueUsd) FROM dbo.FactFeePayment) AS FeeDueUsd,
  (SELECT SUM(AmountPaidUsd) FROM dbo.FactFeePayment) AS FeePaidUsd,
  (SELECT SUM(BalanceUsd) FROM dbo.FactFeePayment) AS FeeBalanceUsd;
GO
