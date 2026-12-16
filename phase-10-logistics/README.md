# Phase 10 — Logistics, Transportation & Supply Chain (SQL + Python)

## Overview
48-step logistics analytics project (synthetic/practice) analyzing delivery performance, fuel/operating costs, fleet utilisation, warehouse operations, and route efficiency. Built with the same Phase 1 report UI/UX structure.

## KPIs (from pipeline)
- Deliveries: 12,000 (Delivered: 11,807)
- On-time rate: 55.42%
- Revenue: $132,135,940.40
- Operating cost (fuel+maint+tolls): $3,779,602.20
- Fuel cost: $2,635,559.33
- Avg delay: 1.63 hrs
- DQ issues: 0

## Deliverables
- `REPORT.html` / `REPORT.pdf` — 48-step Phase 1-style report
- `DASHBOARD.html` / `DASHBOARD.xlsx` — dashboard outputs
- `sql/01_kpi_and_trends.sql`, `sql/02_advanced_analytics.sql` — 48 SQL steps
- `analysis/logistics_pipeline.py` — generates 48 CSV results + charts + summary
- `analysis/build_report.py`, `analysis/build_dashboard.py` — report/dashboard builders
- `outputs/results/` — q01-q48 CSV evidence
- `outputs/charts/` — chart images

## Reproduce
```powershell
python phase-10-logistics/analysis/logistics_pipeline.py
python phase-10-logistics/analysis/build_report.py
python phase-10-logistics/analysis/build_dashboard.py
```

## Notes
- Synthetic/practice dataset; no real company data.
- Report UI/UX follows `INSTRUCTION.md` (Phase 1 exact structure).
