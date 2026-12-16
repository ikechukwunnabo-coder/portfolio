# Phase 9 - Healthcare & Pharmaceuticals SQL Analysis (HealthcareAnalytics)

## Objective
Analyse patient admissions, hospital capacity, treatment costs, waiting times, and medicine inventory using the local `HealthcareAnalytics` SQL Server practice database. Deliver a hospital performance dashboard, patient waiting-time analysis, and pharmacy inventory analysis.

## Business Questions (48)
1. Monthly admissions trend
2. Monthly admissions by type
3. Monthly average waiting time and LOS
4. Monthly treatment cost and billing
5. Monthly bed-days used
6. Admissions by department
7. Bed utilization proxy by department/month
8. Waiting time by triage level
9. Waiting time by admission type
10. Top doctors by admissions
11. Outcomes distribution
12. Readmission rate by department
13. Average treatment cost by department
14. Treatment type mix and cost
15. Monthly treatment line cost
16. Length of stay distribution
17. Waiting-time SLA proxy (<=60 min)
18. Admissions by insurance type
19. Average age proxy by department
20. Monthly pharmacy dispensed quantity
21. Top medicines by dispensed quantity
22. Stockout events by medicine
23. Stockout events by department
24. Inventory turnover proxy by category
25. Department capacity vs utilization
26. Peak utilization months
27. Waiting-time percentiles proxy
28. Long-wait admissions by department
29. Wait by type and triage
30. Doctor workload vs wait
31. Cost per admission by department
32. Cost per bed-day by department
33. Top high-cost admissions
34. Margin proxy by insurance type
35. Readmission trend
36. Outcomes by triage level
37. Pharmacy stockout rate trend
38. Medicines below reorder level (latest)
39. Stockout-prone medicines
40. Inventory value at risk proxy
41. Dispensed volume by dept/category
42. Quarterly admissions/cost/wait summary
43. Department/admission-type load
44. Patient city load
45. Data quality invalid values
46. Data quality orphan keys
47. Audit row counts
48. KPI reconciliation totals

## Key Results (from exported dataset)
- Admissions: 3,500
- Treatment cost: $4,825,097.39; Total billed: $6,484,736.61
- Avg wait: 103.98 min; Avg LOS: 4.85 days
- Pharmacy: 884,534 units dispensed; 2,140 stockout events
- Data quality/orphan checks: 0 issues

## Deliverables
- `sql/01_kpi_and_trends.sql` (Steps 1-24)
- `sql/02_advanced_analytics.sql` (Steps 25-48)
- `analysis/healthcare_pipeline.py` (exports results/charts/summary)
- `analysis/build_report.py` (Phase 1-style 48-step HTML report)
- `analysis/build_dashboard.py` (dashboard HTML + Excel)
- `REPORT.html`, `REPORT.pdf`, `DASHBOARD.html`, `DASHBOARD.xlsx`
- `outputs/results/q01_...q48_*.csv`, `outputs/charts/*.png`, `outputs/summary.json`

## Notes
- Synthetic/practice dataset exported from local SQL Server `HealthcareAnalytics`.
- Bed utilization is a proxy: `BedDays / (BedCapacity * days in month) * 100`.
- Re-run: `python analysis/healthcare_pipeline.py`, then `python analysis/build_report.py`, then `python analysis/build_dashboard.py`.
