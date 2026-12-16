# DAX Library — Northern Skills Training Centre

Copy these measures into Power BI Desktop. Create a dedicated **`_Measures`** table
(Modeling → New table: `_Measures = {BLANK()}`) and keep every measure there so the
field list stays clean.

---

## 1. Date table

```dax
DimDate =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2025, 1, 1 ), DATE ( 2025, 12, 31 ) ),
    "Year",       YEAR ( [Date] ),
    "Quarter",    "Q" & QUARTER ( [Date] ),
    "Month",      MONTH ( [Date] ),
    "MonthName",  FORMAT ( [Date], "MMM" ),
    "MonthYear",  FORMAT ( [Date], "MMM YYYY" ),
    "Weekday",    FORMAT ( [Date], "dddd" ),
    "WeekdayNum", WEEKDAY ( [Date], 2 )
)
```

Mark `DimDate[Date]` as the date table (Table tools → Mark as date table).

---

## 2. Core enrolment measures

```dax
Total Enrolments = COUNTROWS ( FactEnrollments )
```

```dax
Completed Enrolments =
CALCULATE ( [Total Enrolments], FactEnrollments[Status] = "Completed" )
```

```dax
Completion Rate = DIVIDE ( [Completed Enrolments], [Total Enrolments] )
```

```dax
Finished Completion Rate =
DIVIDE (
    [Completed Enrolments],
    CALCULATE (
        [Total Enrolments],
        FactEnrollments[Status] IN { "Completed", "Withdrawn", "Failed" }
    )
)
```

```dax
Withdrawal Rate =
DIVIDE (
    CALCULATE ( [Total Enrolments], FactEnrollments[Status] = "Withdrawn" ),
    [Total Enrolments]
)
```

```dax
Failure Rate =
DIVIDE (
    CALCULATE ( [Total Enrolments], FactEnrollments[Status] = "Failed" ),
    [Total Enrolments]
)
```

```dax
Active Students = DISTINCTCOUNT ( FactEnrollments[StudentID] )
```

```dax
Avg Enrolments per Student = DIVIDE ( [Total Enrolments], [Active Students] )
```

---

## 3. Attendance measures

```dax
Attendance Records = COUNTROWS ( FactAttendance )
```

```dax
Sessions Attended = SUM ( FactAttendance[Present] )
```

```dax
Attendance % = DIVIDE ( [Sessions Attended], [Attendance Records] )
```

```dax
Attendance % (Completed) =
CALCULATE ( [Attendance %], FactEnrollments[Status] = "Completed" )
```

> **Model note:** `FactAttendance` joins to `FactEnrollments` on `EnrollmentID`.
> Filtering by course, campus or date flows from the dimensions through
> `FactEnrollments` into attendance automatically.

---

## 4. Assessment measures

```dax
Assessments Count = COUNTROWS ( FactAssessments )
```

```dax
Average Score = AVERAGE ( FactAssessments[Score] )
```

```dax
Passed Assessments =
CALCULATE ( COUNTROWS ( FactAssessments ), FactAssessments[Outcome] = "Pass" )
```

```dax
Pass Rate =
DIVIDE (
    [Passed Assessments],
    CALCULATE ( COUNTROWS ( FactAssessments ), NOT ISBLANK ( FactAssessments[Score] ) )
)
```

---

## 5. Finance measures

```dax
Fees Expected = SUMX ( FactEnrollments, RELATED ( DimCourses[Fee] ) )
```

```dax
Fees Collected = SUM ( FactEnrollments[FeePaid] )
```

```dax
Collection Rate = DIVIDE ( [Fees Collected], [Fees Expected] )
```

```dax
Outstanding Fees = [Fees Expected] - [Fees Collected]
```

```dax
Missing Fee Enrolments =
CALCULATE ( [Total Enrolments], ISBLANK ( FactEnrollments[FeePaid] ) )
```

---

## 6. Time-intelligence measures

```dax
Enrolments MTD = TOTALMTD ( [Total Enrolments], DimDate[Date] )
```

```dax
Enrolments MoM % =
VAR Current = [Total Enrolments]
VAR Previous =
    CALCULATE ( [Total Enrolments], DATEADD ( DimDate[Date], -1, MONTH ) )
RETURN DIVIDE ( Current - Previous, Previous )
```

```dax
Enrolments Running Total =
CALCULATE (
    [Total Enrolments],
    FILTER ( ALLSELECTED ( DimDate[Date] ), DimDate[Date] <= MAX ( DimDate[Date] ) )
)
```

---

## 7. Ranking measures

```dax
Course Rank =
RANKX ( ALLSELECTED ( DimCourses[CourseName] ), [Total Enrolments], , DESC, DENSE )
```

```dax
Campus Rank =
RANKX ( ALLSELECTED ( DimStudents[Campus] ), [Total Enrolments], , DESC, DENSE )
```

```dax
Instructor Rank =
RANKX ( ALLSELECTED ( DimInstructors[InstructorName] ), [Average Score], , DESC, DENSE )
```

---

## 8. Calculated columns

```dax
Age Band =
SWITCH (
    TRUE (),
    DimStudents[Age] < 25, "18–24",
    DimStudents[Age] < 35, "25–34",
    DimStudents[Age] < 45, "35–44",
    "45+"
)
```

```dax
Fee Band =
SWITCH (
    TRUE (),
    DimCourses[Fee] < 70000, "Budget (<70k)",
    DimCourses[Fee] < 120000, "Standard (70k–120k)",
    "Premium (120k+)"
)
```

```dax
Score Band =
SWITCH (
    TRUE (),
    ISBLANK ( FactAssessments[Score] ), "Not assessed",
    FactAssessments[Score] < 50, "Fail (0–49)",
    FactAssessments[Score] < 70, "Pass (50–69)",
    FactAssessments[Score] < 85, "Merit (70–84)",
    "Distinction (85+)"
)
```

```dax
Attendance Flag = IF ( FactAttendance[Present] = 1, "Present", "Absent" )
```

---

## 9. KPI card targets

| KPI | Measure | Target | Format |
|---|---|---:|---|
| Completion rate | `Completion Rate` | ≥ 60% | 0.0% |
| Attendance | `Attendance %` | ≥ 85% | 0.0% |
| Pass rate | `Pass Rate` | ≥ 80% | 0.0% |
| Fee collection | `Collection Rate` | ≥ 85% | 0.0% |
| Average score | `Average Score` | ≥ 70 | 0.0 |

Use **conditional formatting** on the card (colour: green ≥ target, amber within 5 pts,
red below) or a `KPI` visual with the target fields above.

---

## 10. Display folder layout (suggested)

```
_Measures
├── 01 Core
├── 02 Attendance
├── 03 Assessments
├── 04 Finance
├── 05 Time Intelligence
└── 06 Ranking
```
