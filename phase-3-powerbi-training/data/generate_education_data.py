#!/usr/bin/env python3
"""
Phase 3 — Northern Skills Training Centre
generate_education_data.py

Creates a synthetic star schema for Power BI, with planted data-quality issues.

Dimensions : DimStudents, DimCourses, DimInstructors, DimDate
Facts      : FactEnrollments, FactAttendance, FactAssessments
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE
DATA.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(2025)

FIRST = ["Amina", "Chidi", "Fatima", "Emeka", "Ngozi", "Tunde", "Zainab", "Obi", "Halima",
         "Kelechi", "Ifeoma", "Yusuf", "Bisi", "Nnamdi", "Aisha", "Segun", "Adaeze", "Musa",
         "Funmi", "Chinedu", "Grace", "Daniel", "Sarah", "Michael", "Linda", "James"]
LAST = ["Okafor", "Bello", "Adeyemi", "Eze", "Musa", "Ibrahim", "Olu", "Nwosu", "Abubakar",
        "Chukwu", "Lawal", "Okonkwo", "Adebayo", "Yakubu", "Obi", "Aliyu", "Ogun", "Kanu"]
CAMPUSES = ["Lagos", "Abuja", "Kano", "Port Harcourt", "Ibadan"]
COURSE_DATA = [
    ("Data Analytics with Python", "Data & Analytics", "Beginner", 85000, 8),
    ("SQL for Business", "Data & Analytics", "Beginner", 65000, 6),
    ("Power BI Essentials", "Data & Analytics", "Intermediate", 95000, 8),
    ("Advanced Excel", "Data & Analytics", "Beginner", 50000, 4),
    ("Machine Learning Foundations", "Data & Analytics", "Advanced", 180000, 12),
    ("Python Programming", "Software Development", "Beginner", 90000, 10),
    ("Web Development Bootcamp", "Software Development", "Intermediate", 220000, 16),
    ("Mobile App Development", "Software Development", "Advanced", 240000, 16),
    ("Cloud Fundamentals", "Software Development", "Beginner", 110000, 8),
    ("Cybersecurity Basics", "Software Development", "Intermediate", 150000, 10),
    ("Digital Marketing", "Digital Marketing", "Beginner", 70000, 6),
    ("Social Media Strategy", "Digital Marketing", "Intermediate", 85000, 6),
    ("SEO & Content", "Digital Marketing", "Beginner", 60000, 4),
    ("Email Marketing", "Digital Marketing", "Beginner", 45000, 3),
    ("Business Analysis", "Business", "Intermediate", 120000, 8),
    ("Project Management", "Business", "Intermediate", 130000, 10),
    ("Entrepreneurship", "Business", "Beginner", 55000, 6),
    ("Financial Modelling", "Business", "Advanced", 160000, 10),
    ("Graphic Design", "Design", "Beginner", 65000, 8),
    ("UI/UX Design", "Design", "Intermediate", 110000, 10),
    ("Video Editing", "Design", "Beginner", 55000, 6),
    ("Electrical Installation", "Trades", "Beginner", 75000, 12),
    ("Solar Technology", "Trades", "Intermediate", 95000, 12),
    ("Welding & Fabrication", "Trades", "Beginner", 70000, 10),
]

# ---- DimStudents ----
n_students = 1200
students = pd.DataFrame({
    "StudentID": np.arange(1, n_students + 1),
    "FirstName": rng.choice(FIRST, n_students),
    "LastName": rng.choice(LAST, n_students),
    "Gender": rng.choice(["Female", "Male"], n_students),
    "Age": rng.integers(18, 46, n_students),
    "Campus": rng.choice(CAMPUSES, n_students),
    "EnrolDate": (pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 730, n_students), unit="D")).strftime("%Y-%m-%d"),
})
# Plant: inconsistency
for i in rng.choice(students.index, size=50, replace=False):
    students.at[i, "Campus"] = rng.choice([students.at[i, "Campus"].lower(), students.at[i, "Campus"].upper(),
                                           students.at[i, "Campus"] + " Campus"])
for i in rng.choice(students.index, size=12, replace=False):
    students.at[i, "Gender"] = "F" if students.at[i, "Gender"] == "Female" else "M"

# ---- DimCourses ----
courses = pd.DataFrame([
    {"CourseID": i + 1, "CourseName": c[0], "Category": c[1], "Level": c[2],
     "Fee": c[3], "DurationWeeks": c[4]}
    for i, c in enumerate(COURSE_DATA)
])

# ---- DimInstructors ----
instructors = pd.DataFrame({
    "InstructorID": np.arange(1, 31),
    "InstructorName": [f"{rng.choice(FIRST)} {rng.choice(LAST)}" for _ in range(30)],
    "Campus": rng.choice(CAMPUSES, 30),
    "Specialism": rng.choice([c[1] for c in COURSE_DATA], 30),
})

# ---- DimDate ----
dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")
dim_date = pd.DataFrame({
    "Date": dates,
    "Year": dates.year,
    "Quarter": dates.quarter,
    "Month": dates.month,
    "MonthName": dates.strftime("%b"),
    "Weekday": dates.strftime("%A"),
})
dim_date["DateKey"] = dim_date["Date"].dt.strftime("%Y%m%d").astype(int)
dim_date["Date"] = dim_date["Date"].dt.strftime("%Y-%m-%d")

# ---- FactEnrollments ----
n_enroll = 2500
start = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n_enroll), unit="D")
status = rng.choice(["Completed", "Enrolled", "Withdrawn", "Failed"], p=[0.55, 0.25, 0.12, 0.08], size=n_enroll)
course_ids = rng.integers(1, len(courses) + 1, n_enroll)
fees = courses.set_index("CourseID")["Fee"].reindex(course_ids).values
paid_factor = np.where(status == "Completed", 1.0, np.where(status == "Enrolled", 0.6,
                        np.where(status == "Withdrawn", 0.3, 0.5)))
fee_paid = (fees * paid_factor).round(0)
enroll = pd.DataFrame({
    "EnrollmentID": np.arange(1, n_enroll + 1),
    "StudentID": rng.integers(1, n_students + 1, n_enroll),
    "CourseID": course_ids,
    "InstructorID": rng.integers(1, 31, n_enroll),
    "StartDate": start.strftime("%Y-%m-%d"),
    "Status": status,
    "FeePaid": fee_paid,
})
# Plant: missing fees and duplicate enrolments
enroll.loc[rng.choice(enroll.index, size=80, replace=False), "FeePaid"] = np.nan
dupes = enroll.sample(20, random_state=11).copy()
dupes["EnrollmentID"] = np.arange(n_enroll + 1, n_enroll + 1 + len(dupes))
enroll = pd.concat([enroll, dupes], ignore_index=True)
enroll["StartDate"] = pd.to_datetime(enroll["StartDate"]).dt.strftime("%Y-%m-%d")

# ---- FactAttendance ----
n_att = 8000
att_enroll = rng.choice(enroll["EnrollmentID"].values, n_att, replace=True)
attendance = pd.DataFrame({
    "AttendanceID": np.arange(1, n_att + 1),
    "EnrollmentID": att_enroll,
    "SessionDate": (pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n_att), unit="D")).strftime("%Y-%m-%d"),
    "Present": rng.choice([1, 0], n_att, p=[0.8, 0.2]),
})

# ---- FactAssessments ----
n_assess = 4000
ass_enroll = rng.choice(enroll["EnrollmentID"].values, n_assess, replace=True)
score = np.clip(rng.normal(68, 16, n_assess), 0, 100)
assess = pd.DataFrame({
    "AssessmentID": np.arange(1, n_assess + 1),
    "EnrollmentID": ass_enroll,
    "AssessmentDate": (pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n_assess), unit="D")).strftime("%Y-%m-%d"),
    "Score": score.round(1),
})
assess["Outcome"] = np.where(assess["Score"] >= 50, "Pass", "Fail")
# Plant: out-of-range and missing scores
assess.loc[rng.choice(assess.index, size=25, replace=False), "Score"] = rng.choice([-5, 120, 150], 25)
assess.loc[rng.choice(assess.index, size=20, replace=False), "Score"] = np.nan

# ---- Write ----
students.to_csv(DATA / "DimStudents.csv", index=False)
courses.to_csv(DATA / "DimCourses.csv", index=False)
instructors.to_csv(DATA / "DimInstructors.csv", index=False)
dim_date.to_csv(DATA / "DimDate.csv", index=False)
enroll.to_csv(DATA / "FactEnrollments.csv", index=False)
attendance.to_csv(DATA / "FactAttendance.csv", index=False)
assess.to_csv(DATA / "FactAssessments.csv", index=False)

print("Students", len(students), "| Courses", len(courses), "| Instructors", len(instructors))
print("DimDate", len(dim_date), "| Enrollments", len(enroll), "| Attendance", len(attendance), "| Assessments", len(assess))

dictionary = """# Northern Skills Training Centre — Data Dictionary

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
"""
(DATA / "DATA_DICTIONARY.md").write_text(dictionary, encoding="utf-8")
print("wrote DATA_DICTIONARY.md")
