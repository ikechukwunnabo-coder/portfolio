# Phase 7 — Finance Analytics (FinanceAnalytics)

A comprehensive SQL analytics project on a SQL Server finance dataset (exported to CSV). It answers 48 business questions with reproducible SQL/Python analysis, charts, dashboard, and a Phase 1-style decision-ready report.

## Dataset
- Source DB: `FinanceAnalytics` (SQL Server, local export)
- Tables: DimDate, DimAccount, DimDepartment, DimVendor, DimCustomer, FactJournalEntry, FactInvoice, FactPayment, FactVendorInvoice, FactVendorPayment, FactBankTransaction, FactBudget
- Rows: 15,423 total (10,960 journal lines)

## Business questions (48)
See `sql/01_kpi_and_trends.sql` and `sql/02_advanced_analytics.sql` for the full 48-step SQL analysis covering P&L, cash movement, AR/AP aging, budget variance, DQ, and reconciliations.

## Reproduce
```powershell
cd phase-7-finance
python analysis/finance_pipeline.py
python analysis/build_dashboard.py
python analysis/build_report.py
```

## Deliverables
- `REPORT.html` / `REPORT.pdf` — 48-step Phase 1-style report
- `DASHBOARD.html` / `DASHBOARD.xlsx` — dashboard
- `outputs/results/q01_...q48_*.csv` — 48 result sets
- `outputs/charts/` — chart images
- `sql/` — 48 SQL analysis steps
