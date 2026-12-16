-- Phase 12: Education & EdTech Analytics
-- Database: EducationAnalytics (synthetic/practice model)
-- Script: 01_kpi_and_trends.sql
-- Steps 1-24

/* STEP 1: Enrolment by term */
SELECT Term, AcademicYear, COUNT(DISTINCT StudentID) AS EnrolledStudents, COUNT(*) AS EnrollmentRecords
FROM dbo.FactEnrollment
GROUP BY Term, AcademicYear
ORDER BY Term;
GO

/* STEP 2: New vs returning students by term (proxy using first term seen) */
WITH first_term AS (
  SELECT StudentID, MIN(Term) AS FirstTerm FROM dbo.FactEnrollment GROUP BY StudentID
)
SELECT f.Term,
       SUM(CASE WHEN f.Term = ft.FirstTerm THEN 1 ELSE 0 END) AS NewEnrollments,
       SUM(CASE WHEN f.Term <> ft.FirstTerm THEN 1 ELSE 0 END) AS ReturningEnrollments
FROM dbo.FactEnrollment f JOIN first_term ft ON ft.StudentID=f.StudentID
GROUP BY f.Term
ORDER BY f.Term;
GO

/* STEP 3: Enrolment by program and term */
SELECT s.Program, f.Term, COUNT(DISTINCT f.StudentID) AS Students
FROM dbo.FactEnrollment f JOIN dbo.DimStudent s ON s.StudentID=f.StudentID
GROUP BY s.Program, f.Term
ORDER BY f.Term, Students DESC;
GO

/* STEP 4: Enrolment by subject/department */
SELECT sub.Department, sub.SubjectName, f.Term, COUNT(*) AS Enrollments
FROM dbo.FactEnrollment f JOIN dbo.DimSubject sub ON sub.SubjectID=f.SubjectID
GROUP BY sub.Department, sub.SubjectName, f.Term
ORDER BY f.Term, Enrollments DESC;
GO

/* STEP 5: Average class fill rate by term */
SELECT c.Term, AVG(1.0*e.Enrollments/c.Capacity)*100 AS AvgFillRatePct
FROM dbo.DimClass c
JOIN (SELECT ClassID, COUNT(*) AS Enrollments FROM dbo.FactEnrollment GROUP BY ClassID) e ON e.ClassID=c.ClassID
GROUP BY c.Term
ORDER BY c.Term;
GO

/* STEP 6: Student status mix */
SELECT EnrollmentStatus, COUNT(*) AS Students
FROM dbo.DimStudent
GROUP BY EnrollmentStatus
ORDER BY Students DESC;
GO

/* STEP 7: Average score by subject */
SELECT sub.SubjectName, AVG(a.Score / a.MaxScore * 100.0) AS AvgScorePct, COUNT(*) AS Assessments
FROM dbo.FactAssessment a JOIN dbo.DimSubject sub ON sub.SubjectID=a.SubjectID
GROUP BY sub.SubjectName
ORDER BY AvgScorePct DESC;
GO

/* STEP 8: Average score by term */
SELECT Term, AVG(Score / MaxScore * 100.0) AS AvgScorePct
FROM dbo.FactAssessment
GROUP BY Term
ORDER BY Term;
GO

/* STEP 9: Pass rate by subject (>=50%) */
SELECT sub.SubjectName,
       AVG(CASE WHEN a.Score / a.MaxScore >= 0.5 THEN 1.0 ELSE 0 END)*100 AS PassRatePct
FROM dbo.FactAssessment a JOIN dbo.DimSubject sub ON sub.SubjectID=a.SubjectID
GROUP BY sub.SubjectName
ORDER BY PassRatePct DESC;
GO

/* STEP 10: Top 10 students by average score */
SELECT TOP 10 s.StudentCode, s.Program, AVG(a.Score / a.MaxScore * 100.0) AS AvgScorePct
FROM dbo.FactAssessment a JOIN dbo.DimStudent s ON s.StudentID=a.StudentID
GROUP BY s.StudentCode, s.Program
ORDER BY AvgScorePct DESC;
GO

/* STEP 11: Bottom 10 students by average score (at-risk) */
SELECT TOP 10 s.StudentCode, s.Program, AVG(a.Score / a.MaxScore * 100.0) AS AvgScorePct
FROM dbo.FactAssessment a JOIN dbo.DimStudent s ON s.StudentID=a.StudentID
GROUP BY s.StudentCode, s.Program
ORDER BY AvgScorePct ASC;
GO

/* STEP 12: Score distribution buckets */
SELECT CASE
  WHEN Score/MaxScore*100 < 50 THEN '<50 Fail'
  WHEN Score/MaxScore*100 < 70 THEN '50-69 Pass'
  WHEN Score/MaxScore*100 < 85 THEN '70-84 Merit'
  ELSE '85+ Distinction' END AS ScoreBucket,
  COUNT(*) AS Assessments
FROM dbo.FactAssessment
GROUP BY CASE
  WHEN Score/MaxScore*100 < 50 THEN '<50 Fail'
  WHEN Score/MaxScore*100 < 70 THEN '50-69 Pass'
  WHEN Score/MaxScore*100 < 85 THEN '70-84 Merit'
  ELSE '85+ Distinction' END
ORDER BY ScoreBucket;
GO

/* STEP 13: Attendance rate by term */
SELECT Term, AVG(CAST(PresentFlag AS float))*100 AS AttendanceRatePct, AVG(CAST(LateFlag AS float))*100 AS LateRatePct
FROM dbo.FactAttendance
GROUP BY Term
ORDER BY Term;
GO

/* STEP 14: Attendance rate by subject */
SELECT sub.SubjectName, AVG(CAST(a.PresentFlag AS float))*100 AS AttendanceRatePct
FROM dbo.FactAttendance a JOIN dbo.DimSubject sub ON sub.SubjectID=a.SubjectID
GROUP BY sub.SubjectName
ORDER BY AttendanceRatePct ASC;
GO

/* STEP 15: Attendance rate by program */
SELECT s.Program, AVG(CAST(a.PresentFlag AS float))*100 AS AttendanceRatePct
FROM dbo.FactAttendance a JOIN dbo.DimStudent s ON s.StudentID=a.StudentID
GROUP BY s.Program
ORDER BY AttendanceRatePct ASC;
GO

/* STEP 16: Students with low attendance (<75%) */
SELECT TOP 20 st.StudentCode, st.Program, AVG(CAST(a.PresentFlag AS float))*100 AS AttendanceRatePct
FROM dbo.FactAttendance a JOIN dbo.DimStudent st ON st.StudentID=a.StudentID
GROUP BY st.StudentCode, st.Program
HAVING AVG(CAST(a.PresentFlag AS float))*100 < 75
ORDER BY AttendanceRatePct ASC;
GO

/* STEP 17: Fee collection by term */
SELECT Term, SUM(AmountDueUsd) AS AmountDueUsd, SUM(AmountPaidUsd) AS AmountPaidUsd,
       SUM(BalanceUsd) AS BalanceUsd, AVG(CASE WHEN PaymentStatus='Paid' THEN 1.0 ELSE 0 END)*100 AS PaidRatePct
FROM dbo.FactFeePayment
GROUP BY Term
ORDER BY Term;
GO

/* STEP 18: Outstanding balance by program */
SELECT s.Program, SUM(f.BalanceUsd) AS OutstandingBalanceUsd, SUM(f.AmountDueUsd) AS AmountDueUsd
FROM dbo.FactFeePayment f JOIN dbo.DimStudent s ON s.StudentID=f.StudentID
GROUP BY s.Program
ORDER BY OutstandingBalanceUsd DESC;
GO

/* STEP 19: Fee payment status distribution */
SELECT PaymentStatus, COUNT(*) AS Records, SUM(AmountDueUsd) AS AmountDueUsd, SUM(AmountPaidUsd) AS AmountPaidUsd
FROM dbo.FactFeePayment
GROUP BY PaymentStatus
ORDER BY Records DESC;
GO

/* STEP 20: Top students by outstanding balance */
SELECT TOP 20 st.StudentCode, st.Program, SUM(f.BalanceUsd) AS BalanceUsd
FROM dbo.FactFeePayment f JOIN dbo.DimStudent st ON st.StudentID=f.StudentID
GROUP BY st.StudentCode, st.Program
HAVING SUM(f.BalanceUsd) > 0
ORDER BY BalanceUsd DESC;
GO

/* STEP 21: Teacher effectiveness (avg score and pass rate) */
SELECT t.TeacherCode, t.Department, AVG(a.Score/a.MaxScore*100.0) AS AvgScorePct,
       AVG(CASE WHEN a.Score/a.MaxScore>=0.5 THEN 1.0 ELSE 0 END)*100 AS PassRatePct,
       COUNT(*) AS Assessments
FROM dbo.FactAssessment a JOIN dbo.DimTeacher t ON t.TeacherID=a.TeacherID
GROUP BY t.TeacherCode, t.Department
ORDER BY AvgScorePct DESC;
GO

/* STEP 22: Teacher workload (classes/enrolments) */
SELECT t.TeacherCode, t.Department, COUNT(DISTINCT e.ClassID) AS Classes, COUNT(DISTINCT e.StudentID) AS Students, COUNT(*) AS Enrollments
FROM dbo.FactEnrollment e JOIN dbo.DimTeacher t ON t.TeacherID=e.TeacherID
GROUP BY t.TeacherCode, t.Department
ORDER BY Enrollments DESC;
GO

/* STEP 23: Teacher attendance outcomes (class attendance rate) */
SELECT t.TeacherCode, AVG(CAST(a.PresentFlag AS float))*100 AS AttendanceRatePct
FROM dbo.FactAttendance a JOIN dbo.DimTeacher t ON t.TeacherID=a.TeacherID
GROUP BY t.TeacherCode
ORDER BY AttendanceRatePct DESC;
GO

/* STEP 24: Department performance summary */
SELECT t.Department,
       AVG(a.Score/a.MaxScore*100.0) AS AvgScorePct,
       AVG(CASE WHEN a.Score/a.MaxScore>=0.5 THEN 1.0 ELSE 0 END)*100 AS PassRatePct
FROM dbo.FactAssessment a JOIN dbo.DimTeacher t ON t.TeacherID=a.TeacherID
GROUP BY t.Department
ORDER BY AvgScorePct DESC;
GO
