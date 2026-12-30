# Phase 7 — Finance Analytics (FinanceAnalytics)

> **Synthetic data · simulated results.** All organisations, people and datasets in this case study are fictional. All revenue, profit, budget, cost and operational figures are **simulated results** that demonstrate analytics method — they are **not** real client, company, government or market performance.
>
> **Completion status:** Completed · Documented · Tested (DQ checks: 0 issues) · Not deployed.
>
> **Demonstration:** [dashboard screenshot](../assets/screenshots/phase-07.png) · [portfolio hub with all 16 screenshots](../index.html#gallery)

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


---

## DQ issues vs GL reconciliation variances

`summary.json` reports `dq_issues = 0` alongside non-zero `ar_recon_diff` and `ap_recon_diff`. Both statements are true because they measure different things:

- **`dq_issues`** (`analysis/finance_pipeline.py`) is the sum of **Step 45** (orphan `FactJournalEntry.AccountID` rows) and **Step 46** (negative/invalid amounts on AR invoices, AP vendor invoices, payments and vendor payments). Both equal 0 on the curated warehouse export.
- **AR subledger vs GL reconciliation (`q47` / Step 47):** AR subledger outstanding **$1,984,593.75** vs GL `Accounts Receivable` balance (debit − credit) **$3,440,250.00** -> **`ar_recon_diff = -1,455,656.25`**.
- **AP subledger vs GL reconciliation (`q48` / Step 48):** AP subledger outstanding **$2,976,937.50** vs GL `Accounts Payable` balance (credit − debit) **$17,008,040.00** -> **`ap_recon_diff = -14,031,102.50`**.

These GL variances are **not** overwritten or forced to zero (figures are synthetic/simulated, preserved as generated). They are surfaced as explicit **`WARN`** rows in `outputs/dq_audit_log.csv` (`P7-DQ-037`, `P7-DQ-038`) and explained in the root `outputs/DQ_CONSOLIDATED_REPORT.md`.
