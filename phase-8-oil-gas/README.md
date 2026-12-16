# Phase 8 - Oil, Gas & Energy SQL Analysis (OilGasAnalytics)

## Objective
Analyze production, equipment performance, downtime, maintenance, operating costs, and energy consumption using the local `OilGasAnalytics` SQL Server practice database. Deliver a production performance dashboard, equipment downtime analysis, and maintenance cost analysis.

## Business Questions (48)
1. Monthly oil/gas/BOE trend
2. Monthly gas/water and water cut
3. Monthly operating cost trend
4. Monthly energy cost trend
5. Monthly downtime impact
6. Monthly maintenance cost trend
7. Production by field
8. Top wells by BOE
9. Production by well type
10. Production by lift method
11. Average daily BOE by field
12. Water cut by field
13. Downtime by cause category
14. Downtime by equipment type
15. Downtime by field
16. Top equipment by downtime
17. Monthly downtime trend
18. Top downtime causes/detail
19. Equipment availability proxy
20. Field operating availability proxy
21. Maintenance by type
22. Maintenance by priority
23. Maintenance cost by field
24. Maintenance cost by equipment type
25. Monthly opex per BOE
26. Monthly energy cost per BOE
27. Total cost per BOE by field
28. Opex per BOE by field
29. Energy consumption/cost by field
30. Energy intensity (kWh/BOE) by field
31. Top wells by opex per BOE
32. Bottom wells by BOE
33. Monthly maintenance trend
34. Maintenance type cost share
35. Avg maintenance cost by equipment type
36. Top costly maintenance work orders
37. Repeat-failure equipment
38. Downtime cost by cause
39. Planned vs unplanned downtime
40. Field scorecard
41. Worst downtime months
42. Quarterly production/cost summary
43. Energy totals
44. Maintenance backlog/status
45. Data quality invalid values
46. Data quality orphan keys
47. Audit row counts
48. KPI reconciliation totals

## Key Results (from exported dataset)
- Total BOE: 5,505,544.47 (Oil 5,075,597.00 bbl, Gas 2,579,684.82 Mcf)
- Total Opex: $1,096,174,033.13
- Downtime impact: 14,494.88 hours, $20,214,001.34 cost impact
- Maintenance: $10,703,441.51
- Energy: $6,546,914.17
- Data quality/orphan checks: 0 issues

## Deliverables
- `sql/01_kpi_and_trends.sql` (Steps 1-24)
- `sql/02_advanced_analytics.sql` (Steps 25-48)
- `analysis/oilgas_pipeline.py` (exports results/charts/summary)
- `analysis/build_report.py` (Phase 1-style 48-step HTML report)
- `analysis/build_dashboard.py` (dashboard HTML + Excel)
- `REPORT.html`, `REPORT.pdf`, `DASHBOARD.html`, `DASHBOARD.xlsx`
- `outputs/results/q01_...q48_*.csv`, `outputs/charts/*.png`, `outputs/summary.json`

## Notes
- Synthetic/practice dataset exported from local SQL Server `OilGasAnalytics`.
- BOE uses a practice conversion: `OilBbl + GasMcf/6`.
- Cost per BOE = (Opex + downtime cost impact + maintenance total + energy cost) / BOE.
- Re-run: `python analysis/oilgas_pipeline.py`, then `python analysis/build_report.py`, then `python analysis/build_dashboard.py`.
