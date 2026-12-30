# Phase 1 — Retail · SQL Analytics

> **Synthetic data · simulated results.** All organisations, people and datasets in this case study are fictional. All revenue, profit, budget, cost and operational figures are **simulated results** that demonstrate analytics method — they are **not** real client, company, government or market performance.
>
> **Completion status:** Completed · Documented · Tested (48/48 SQL↔Python parity) · Not deployed.
>
> **Demonstration:** [dashboard screenshot](../assets/screenshots/phase-01.png) · [portfolio hub with all 16 screenshots](../index.html#gallery)

**RetailPro Stores Ltd. — Sales & Customer Performance Analysis (2025)**

A 48-step SQL analytics engagement that turns six raw operational files into a reconciled,
decision-ready view of completed sales, product/category/branch performance, customer value,
discounting and profitability.

| | |
|---|---|
| **Industry** | Retail |
| **Core stack** | SQL Server (T-SQL) + Python (pandas, matplotlib, Plotly) |
| **Period** | 1 Jan – 31 Dec 2025 |
| **Currency** | Nigerian Naira (₦) |
| **Revenue basis** | Completed orders only |

---

## Business problem

RetailPro's headline revenue was flattered by cancelled, returned and pending orders; discounting
was applied inconsistently; and branch/customer performance was uneven. Leadership needed one
trustworthy, reconciled view of genuine sales and the levers behind them.

## What the analysis delivers

- A governed **staging → clean → reporting** SQL model with enforced keys.
- A documented **data-quality process** (duplicate resolution, NULL handling, normalisation).
- **48 analyses** covering KPIs, trends, products, branches, RFM/CLV, discounting, profitability,
  time patterns, Pareto and reconciliation.
- A reconciled ledger and quantified business recommendations.

## Headline results (completed orders only)

| Metric | Value |
|---|---|
| Completed orders | **8,415** |
| Completed line items | **19,310** |
| Gross revenue | **₦12.16bn** |
| Discounts given | **₦414.26m** (3.41% of gross) |
| Net revenue | **₦11.75bn** |
| Gross profit | **₦2.78bn** |
| Average order value | **₦1.40m** |
| Active customers | 1,000 |

**Selected findings**

- **Peak / trough:** May is the strongest month, November the weakest.
- **Top products:** GameSphere Console 01 (₦556m), Orbit Mini 04 (₦493m), SoundWave Speaker 02 (₦489m).
- **Top categories:** Personal Care (14.4%), Computers & Accessories (14.2%), Mobile Phones (13.95%).
- **Top branches:** Lagos Unit (₦3.40bn), Abuja Unit (₦2.13bn), Port Harcourt Unit (₦1.87bn).
- **Customers:** Loyal (250) and Champions (161) segments carry the most value; top 10% of customers
  drive a highly concentrated share of revenue.
- **Vital few:** **27 of 50 products** generate 80% of revenue.
- **Risk:** Maiduguri (5.84%) and Kano (5.73%) have the highest cancellation rates.
- **Reconciliation:** net = gross − discounts, **variance ₦0.00**.

## Data-quality decisions (locked, PDF-exact)

| Issue | Decision |
|---|---|
| Duplicate line (IDs 126 / 999999) | Keep 126, drop 999999 |
| Missing discount (ID 501) | Preserve as NULL |
| 3 blank customer cities | Keep; relabel "Unknown City" in reports |
| Gender variants | Normalise to Female / Male |
| Payment casing | Normalise (e.g. Bank Transfer) |
| **Result** | 22,887 → **22,886** OrderDetails; 0 duplicate residual; 0 orphan FKs |

## Source data & reproducibility

**Packaged reproducibility (default):** the six required raw CSVs are packaged in `data/raw/` with `data/raw/SHA256SUMS.txt` (SHA-256 checksums). `analysis/retailpro_pipeline.py` resolves data in this order: `RETAILPRO_DATA_DIR` env var (if set) -> `phase-1-sql-retail/data/raw/` (packaged) -> legacy sibling `../RetailPro_Project1_Dataset/`.

- **To reproduce:** run from the `phase-1-sql-retail/` directory: `python analysis/retailpro_pipeline.py` (uses packaged `data/raw/` by default).
- **Integrity:** when `SHA256SUMS.txt` is present, the pipeline verifies checksums before loading.
- **Provenance:** packaged files are the RetailPro synthetic practice dataset (same schema used by the original project). Originals remain untouched; pipeline writes only to `outputs/`.

## Deliverables

| File | Description |
|---|---|
| `REPORT.html` / `REPORT.pdf` | Comprehensive report: problem, methodology, DQ, audit, all 48 steps (question → SQL → table → chart → insight), conclusions |
| `DASHBOARD.html` | Interactive Plotly dashboard (KPI cards + 10 charts) |
| `DASHBOARD.xlsx` | Excel workbook with native charts + all result sheets + index |
| `sql/00–05` | Schema, staging/validation, ETL, audit, 48 analysis queries |
| `analysis/retailpro_pipeline.py` | Reproducible cleaning + 48 analyses + charts |
| `analysis/build_dashboard.py` | Builds HTML + Excel dashboards |
| `analysis/build_report.py` | Builds the report with per-step SQL |
| `analysis/check_sql_parity.py` | Exports the 48 SQL result sets and compares them with the Python outputs |
| `outputs/` | Cleaned data, 48 result CSVs, SQL parity exports, validation record, 16 charts, summary JSON |

## Reproduce

```bash
python analysis/retailpro_pipeline.py     # clean, analyse, chart
python analysis/build_dashboard.py        # dashboards
python analysis/build_report.py           # report
python analysis/check_sql_parity.py       # SQL parity gate (requires SQL Server)
```

For live SQL execution, run `sql/00`→`05` in SQL Server against the imported staging tables. The heavy queries use `OPTION (MAX_GRANT_PERCENT = 1)` so a low-memory instance waits on small grants instead of stalling on `RESOURCE_SEMAPHORE`; remove the hint on a server with ample memory. The parity gate currently passes **48 of 48** result sets (`outputs/validation/sql_python_parity.csv`).

## Skills demonstrated

SQL joins/aggregation/window functions · data-quality auditing · ETL · KPI design · RFM · CLV ·
Pareto analysis · discount & margin analysis · reconciliation · Python automation · dashboard design.

> RetailPro Stores Ltd. is a fictional company; all data is synthetic.
