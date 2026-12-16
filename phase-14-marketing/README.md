# Phase 14 — Marketing & Customer Intelligence (SQL)

Advertising spend, campaign performance, customer acquisition, retention, cohort behaviour and lifetime value on a synthetic dataset (practice project).

## Dataset
| Table | Grain | Rows |
|---|---|---|
| `data/DimDate.csv` | Date | 731 |
| `data/DimChannel.csv` | Channel | 7 |
| `data/DimCampaign.csv` | Campaign | 14 |
| `data/DimCustomer.csv` | Customer | 1,200 |
| `data/FactAdSpend.csv` | Campaign-day | 8,615 |
| `data/FactLead.csv` | Lead | 10,094 |
| `data/FactSale.csv` | Order | 2,006 |
| `data/FactCustomerMonthly.csv` | Customer-month | 9,877 |

## KPIs (from pipeline)
- Customers: 1,200 · Campaigns: 14 · Orders: 2,006 · Leads: 10,094
- Ad spend: $344,902 · Revenue: $1,081,762 · Blended ROAS: 3.14
- Average order value: $539.26 · CPA: $171.94 · Lead conversion: 19.87%
- Average monthly retention: 92.88% · Repeat purchase rate: 50.17%
- Average CLV proxy: $901.47 · DQ issues: 0

## 48-step SQL audit
- `sql/01_kpi_and_trends.sql` — steps 1–24: spend efficiency, channel ROAS, leads/conversion, revenue, acquisition, retention, CLV.
- `sql/02_advanced_analytics.sql` — steps 25–48: concentration, cohorts, funnels, unit economics, budget utilisation, segments, DQ and controls.

## How to run
```bash
python analysis/generate_data.py
python analysis/marketing_pipeline.py
python analysis/build_report.py
python analysis/build_dashboard.py
```

## Deliverables
- `REPORT.html` / `REPORT.pdf` — 48-step Phase 1-structured audit (executive summary, methodology, DQ, reconciliation, analysis, dashboards, conclusions, reproducibility).
- `DASHBOARD.html` / `DASHBOARD.xlsx` — KPI, channel economics, campaign and segment views.
- `outputs/results/q01_…q48_*.csv` — step-level evidence.
- `outputs/charts/` — six report charts.
- `outputs/summary.json` — KPI/control summary and step metadata.

## Notes
- Synthetic/practice dataset; no real customer or advertising data.
- Converted leads are generated to equal orders per channel so the funnel reconciles to sales.
- Customer-month revenue allocates each customer's order revenue exactly, so totals reconcile.
- PDF generation note: this environment's Edge requires the legacy `--headless` flag (the `--headless=new` mode hangs); print with `--print-to-pdf` against `file:///...` after starting a local render.
