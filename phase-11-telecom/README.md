# Phase 11 — Telecommunications & Technology (SQL)

Subscriber, revenue/ARPU, usage, network-quality, and churn-risk analysis on a synthetic telecom dataset (practice project).

## Dataset
- `data/DimDate.csv` (731 rows)
- `data/DimRegion.csv` (8)
- `data/DimPlan.csv` (5)
- `data/DimSubscriber.csv` (2,500)
- `data/FactSubscriberMonthly.csv` (42,037)
- `data/FactNetworkDaily.csv` (5,848)

Grain: `FactSubscriberMonthly` = one row per subscriber-month; `FactNetworkDaily` = one row per region-day.

## KPIs (from pipeline)
- Subscribers: 2,500
- Subscriber-months: 42,037
- Revenue: $4.35m
- ARPU: $103.57
- Churn rate: 3.43%
- Avg data usage: 21.59 GB
- Avg network availability: 99.66%
- DQ issues: 0

## 48-step SQL audit
- `sql/01_kpi_and_trends.sql` — steps 1-24 (subscribers, revenue/ARPU, usage, plan/region, network quality)
- `sql/02_advanced_analytics.sql` — steps 25-48 (churn/support signals, risk proxy, segmentation, DQ controls)

Each step includes the business question as a SQL comment and is documented in `REPORT.html`.

## How to run
```bash
python analysis/telecom_pipeline.py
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
- Synthetic/practice dataset; no real customer data.
- Churn is modeled as a subscriber-month flag (`ChurnFlag`) for transparent rate calculations.
- Report structure/UI follows the Phase 1 canonical standard in `INSTRUCTION.md`.
