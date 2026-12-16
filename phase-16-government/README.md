# Phase 16 — Government & Public Sector Analytics (SQL)

Budget execution, revenue collection, public expenditure, demography and service delivery on a synthetic dataset (practice project).

## Dataset
| Table | Grain | Rows |
|---|---|---|
| `data/DimDate.csv` | Date | 731 |
| `data/DimRegion.csv` | Region | 8 |
| `data/DimDepartment.csv` | Department | 10 |
| `data/DimRevenueSource.csv` | Revenue source | 6 |
| `data/DimService.csv` | Public service | 8 |
| `data/DimDemographic.csv` | Region-year-age-gender | 96 |
| `data/FactBudget.csv` | Department-year-quarter | 80 |
| `data/FactRevenueCollection.csv` | Region-month-source | 1,152 |
| `data/FactExpenditure.csv` | Department-month-region-category | 9,600 |
| `data/FactServiceDelivery.csv` | Service-month-region | 1,536 |

## KPIs (from pipeline)
- Total budget: $10,982,400,000 · Revised: $10,996,530,000 · Released: $10,070,990,000
- Revenue assessed: $11,049,170,000 · Collected: $9,133,346,065 · Collection efficiency: 82.66%
- Expenditure: $9,659,262,008 · Budget utilisation: 95.91%
- Fiscal balance: −$525,915,943 (revenue covers 94.55% of expenditure)
- Population (2025): 65,702,474 · Revenue per capita: $139.01
- Services resolved: 4,226,571 · Average satisfaction: 78.3
- Departments: 10 · Regions: 8 · DQ issues: 0

## 48-step SQL audit
- `sql/01_kpi_and_trends.sql` — steps 1–24: budget allocation/release/utilisation, revenue by source and region, collection efficiency and growth, expenditure by department/category/region, per-capita views and monthly fiscal balance.
- `sql/02_advanced_analytics.sql` — steps 25–48: regional fiscal balance, budget execution, population structure and growth, dependency ratio, service demand/backlog/wait/satisfaction/coverage, cost per output, collection cost, health-education spend, DQ and controls.

## How to run
```bash
python analysis/generate_data.py
python analysis/government_pipeline.py
python analysis/build_report.py
python analysis/build_dashboard.py
```

## Deliverables
- `REPORT.html` / `REPORT.pdf` — 48-step Phase 1-structured audit.
- `DASHBOARD.html` / `DASHBOARD.xlsx` — KPI, budget, revenue, expenditure, fiscal balance, service and population views.
- `outputs/results/q01_…q48_*.csv` — step-level evidence.
- `outputs/charts/` — six report charts.
- `outputs/summary.json` — KPI/control summary and step metadata.

## Notes
- Synthetic/practice dataset; no real government or citizen data.
- Expenditure is normalised per department-year to released budget × utilisation (0.90–1.02), so spending can never materially exceed release.
- Revenue is assessed on a regional base × seasonal × source mix, then collected at a 75–95% rate weighted by source and region.
- Population grows at a flat 2.5% a year, so dependency ratios are uniform by region by design.
- Service demand is scaled by population share; resolution, wait and satisfaction rates are set per service.
- PDF generation: this environment's Edge requires the legacy `--headless` flag (the `--headless=new` mode hangs); print with `--print-to-pdf` against a percent-encoded `file:///...` URL.
