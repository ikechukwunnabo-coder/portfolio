# Phase 13 — Agriculture & Agribusiness (SQL)

Crop yield, farm expenditure, commodity prices, weather patterns, and distribution/profitability analysis on a synthetic dataset (practice project).

## Dataset
- `data/DimDate.csv` (1,096)
- `data/DimFarm.csv` (30)
- `data/DimCrop.csv` (8)
- `data/DimWeatherMonthly.csv` (288)
- `data/DimCommodityPrice.csv` (288)
- `data/FactProduction.csv` (370)
- `data/FactExpense.csv` (1,653)
- `data/FactSale.csv` (370)

## KPIs (from pipeline)
- Yield: 58,631.27 tonnes
- Revenue: $14,813,021.93
- Expense: $1,612,875.99
- Gross profit: $13,200,145.94
- Avg yield/ha: 8.71
- DQ issues: 0

## 48-step SQL audit
- `sql/01_kpi_and_trends.sql` — steps 1-24
- `sql/02_advanced_analytics.sql` — steps 25-48

## How to run
```bash
python analysis/agriculture_pipeline.py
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
- Synthetic/practice dataset; no real farm data.
- Gross profit proxy = revenue - production expenses.
