# Phase 12 — Education & EdTech (SQL)

Student enrolment, attendance, academic performance, fee collection, and teacher effectiveness analysis on a synthetic dataset (practice project).

## Dataset
- `data/DimDate.csv` (731 rows)
- `data/DimStudent.csv` (900)
- `data/DimTeacher.csv` (40)
- `data/DimSubject.csv` (10)
- `data/DimClass.csv` (60)
- `data/FactEnrollment.csv` (16,516)
- `data/FactAssessment.csv` (63,833)
- `data/FactAttendance.csv` (192,000)
- `data/FactFeePayment.csv` (3,300)

## KPIs (from pipeline)
- Students: 900
- Enrollments: 16,516
- Avg score: 67.69%
- Pass rate: 93.09%
- Attendance rate: 87.40%
- Fee due: $1.96m / paid: $1.72m / balance: $237.3k
- Collection rate: 87.87%
- DQ issues: 0

## 48-step SQL audit
- `sql/01_kpi_and_trends.sql` — steps 1-24
- `sql/02_advanced_analytics.sql` — steps 25-48

## How to run
```bash
python analysis/education_pipeline.py
python analysis/build_report.py
python analysis/build_dashboard.py
```

## Deliverables
- `REPORT.html` / `REPORT.pdf` — 48-step Phase 1-structured audit
- `DASHBOARD.html` / `DASHBOARD.xlsx` — dashboard views
- `outputs/results/q01_...q48_*.csv` — step evidence
- `outputs/charts/` — charts
- `outputs/summary.json` — KPI/control summary

## Notes
- Synthetic/practice dataset; no real student data.
- Score % = Score/MaxScore*100 for comparable performance metrics.
