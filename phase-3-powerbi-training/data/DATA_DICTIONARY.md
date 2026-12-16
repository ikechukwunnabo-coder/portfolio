# Northern Skills Training Centre — Data Dictionary

Synthetic star schema for the Phase 3 Power BI project. Period: 2025. Currency: NGN.

## Dimensions

| Table | Grain | Rows | Key fields |
|---|---|---:|---|
| DimStudents | one row per student | 1,200 | StudentID, Gender, Age, Campus, EnrolDate |
| DimCourses | one row per course | 24 | CourseID, CourseName, Category, Level, Fee, DurationWeeks |
| DimInstructors | one row per instructor | 30 | InstructorID, InstructorName, Campus, Specialism |
| DimDate | one row per day | 365 | Date, Year, Quarter, Month, MonthName, Weekday |

## Facts

| Table | Grain | Rows | Key fields |
|---|---|---:|---|
| FactEnrollments | one row per enrolment | 2,520 | EnrollmentID, StudentID, CourseID, InstructorID, StartDate, Status, FeePaid |
| FactAttendance | one row per session attendance | 8,000 | AttendanceID, EnrollmentID, SessionDate, Present |
| FactAssessments | one row per assessment | 4,000 | AssessmentID, EnrollmentID, AssessmentDate, Score, Outcome |

## Relationships (star schema)

- FactEnrollments[StudentID] → DimStudents[StudentID]
- FactEnrollments[CourseID] → DimCourses[CourseID]
- FactEnrollments[InstructorID] → DimInstructors[InstructorID]
- FactEnrollments[StartDate] → DimDate[Date]
- FactAttendance[EnrollmentID] → FactEnrollments[EnrollmentID]
- FactAssessments[EnrollmentID] → FactEnrollments[EnrollmentID]
- FactAttendance[SessionDate] → DimDate[Date] (inactive/role-playing date, optional)
- FactAssessments[AssessmentDate] → DimDate[Date] (inactive/role-playing date, optional)

## Planted data-quality issues

1. Inconsistent campus labels (`Lagos`, `lagos`, `LAGOS`, `Lagos Campus`).
2. Gender variants (`F`, `M`).
3. Duplicate enrolments (~20 with new IDs).
4. Missing fee values (~80).
5. Out-of-range assessment scores (-5, 120, 150) and blanks.

## Cleaning rules

- Normalise campus to Lagos / Abuja / Kano / Port Harcourt / Ibadan.
- Normalise gender to Female / Male.
- De-duplicate enrolments on (StudentID, CourseID, StartDate), keep lowest EnrollmentID.
- Keep missing fees as blank (do not assume zero) and flag them.
- Set invalid scores to blank; recompute Outcome from valid scores (Pass ≥ 50).
