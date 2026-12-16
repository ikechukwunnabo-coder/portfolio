# Phase 15 — Human Resources & Workforce Analytics (SQL)

Recruitment, employee turnover, attendance, productivity and workforce costs on a synthetic dataset (practice project).

## Dataset
| Table | Grain | Rows |
|---|---|---|
| `data/DimDate.csv` | Date | 731 |
| `data/DimDepartment.csv` | Department | 8 |
| `data/DimPosition.csv` | Position | 16 |
| `data/DimEmployee.csv` | Employee | 700 |
| `data/FactApplication.csv` | Application | 3,000 |
| `data/FactAttendance.csv` | Employee-month | 10,946 |
| `data/FactProductivity.csv` | Employee-month | 10,946 |
| `data/FactPayroll.csv` | Employee-month | 10,946 |
| `data/FactExit.csv` | Exit event | 186 |

## KPIs (from pipeline)
- Employees: 700 · Active headcount: 514 · Average headcount: 463
- Hires (2024–25): 338 · Exits: 186 · Two-year attrition: 40.18%
- Average tenure (active): 2.14 years
- Applications: 3,000 · Recruitment hires: 338 · Time to hire: 43.5 days · Offer acceptance: 60.68%
- Attendance: 90.80% · Payroll cost: $80,749,007 · Output value: $266,315,244 · Output per payroll dollar: 3.30x
- Average cost per hire: $2,152.29 · DQ issues: 0

## 48-step SQL audit
- `sql/01_kpi_and_trends.sql` — steps 1–24: headcount, hires/exits, attrition by month/department/tenure/reason, tenure, recruitment funnel, time to hire, attendance and lateness.
- `sql/02_advanced_analytics.sql` — steps 25–48: leave, productivity, payroll, cost efficiency, salary/gender/age/employment/performance mix, attrition by rating, DQ and controls.

## How to run
```bash
python analysis/generate_data.py
python analysis/hr_pipeline.py
python analysis/build_report.py
python analysis/build_dashboard.py
```

## Deliverables
- `REPORT.html` / `REPORT.pdf` — 48-step Phase 1-structured audit.
- `DASHBOARD.html` / `DASHBOARD.xlsx` — KPI, attrition, recruitment, attendance, payroll and segment views.
- `outputs/results/q01_…q48_*.csv` — step-level evidence.
- `outputs/charts/` — six report charts.
- `outputs/summary.json` — KPI/control summary and step metadata.

## Notes
- Synthetic/practice dataset; no real employee data.
- Applications marked hired equal employee hires recorded in 2024–2025 (338), so recruitment and headcount reconcile.
- Attendance uses weekday working days per month; present + absent + leave reconcile to working days.
- Output value is a synthetic productivity proxy scaled by department and attendance.
- Attrition is measured over the full 2024–2025 window, not annualised.
- PDF generation: this environment's Edge requires the legacy `--headless` flag (the `--headless=new` mode hangs); print with `--print-to-pdf` against a percent-encoded `file:///...` URL.
