# Phase 5 — Professional Services · Financial Modelling

> **Synthetic data · simulated results.** All organisations, people and datasets in this case study are fictional. All revenue, profit, budget, cost and operational figures are **simulated results** that demonstrate analytics method — they are **not** real client, company, government or market performance.
>
> **Completion status:** Completed · Documented · Tested (36/36 KPI parity, 0 Excel error cells) · Requires Power BI Desktop (no .pbix shipped) · Not deployed.
> **Reproducibility:** the dataset, DAX measures, schema and step-by-step build guide are committed; authoring the interactive `.pbix` requires **Power BI Desktop**. No `.pbix` binary is shipped.
>
> **Demonstration:** [dashboard screenshot](../assets/screenshots/phase-05.png) · [portfolio hub with all 16 screenshots](../index.html#gallery)

**Meridian Advisory Partners — FP&A Model, Budget Control & 2026 Forecast (2024–2026)**

An end-to-end FP&A project: a cleaned financial data mart, a 16-sheet Excel model, a
five-page Power BI pack, a market/competitor study and a board-ready recommendations
memo — all reconciled to the same source pipeline and KPI set.

| | |
|---|---|
| **Industry** | Professional services / management consulting |
| **Core stack** | SQL (T-SQL) · Excel · Power BI · Python/pandas |
| **Period** | Jan 2024 – Dec 2025 actuals; 2026 forecast |
| **Currency** | Nigerian Naira (₦) |
| **Grain** | invoice, contract-month cost, month × opex category |
| **Data** | synthetic but internally consistent — 980 clean invoices, 138 valid contracts, 56 active clients |

---

## Business problem

Meridian grew revenue 81% in 2025 but could not answer, on one reconciled view:

- What are true revenue, gross margin and EBITDA by month, client, contract and service line?
- Where is the budget being missed, and which operating costs are running hot?
- How much cash is trapped in receivables, and how old is it?
- Which contracts and clients create — or destroy — margin?
- What does 2026 look like under Base, Recovery and Downside scenarios?
- Is the proposed ₦120m analytics investment worth funding?

The answer is a layered model: **clean in SQL → model in Excel → scale in Power BI → decide in
writing.** Every headline figure is reproduced by `analysis/finance_pipeline.py`, so the SQL,
workbook, dashboard and reports agree to the naira.

## Architecture

```
raw CSVs ──► staging + validation ──► ETL (dedupe, outlier, zero-value flags)
                                              │
                                              ▼
                         financial marts (SQL 04–05)
                 P&L · cash · contract/client P&L · budget · opex
                 forecast · break-even · NPV/IRR · market
                                              │
              ┌───────────────────────────────┼───────────────────────────────┐
              ▼                               ▼                               ▼
     Excel Financial_Model.xlsx        Power BI star schema           Reports (MD/HTML/PDF)
     16 sheets · 9 charts              12 tables · DAX library        executive + market
```

## Data and cleaning

| Table | Raw rows | Treatment | Clean |
|---|---:|---|---:|
| Clients | 64 | trim, segment/region normalisation | 64 (56 active) |
| Contracts | 140 | flag zero-value contracts | 138 valid |
| Invoices | 995 | 10 duplicates + 5 negatives removed | **980** |
| Contract costs | 1,533 | 3 outliers flagged, not deleted | 1,533 |
| Opex | 144 | 6 categories × 24 months | 144 |
| Budget | 24 | monthly revenue budget | 24 |
| Market / competitors | 6 / 7 | service-line and firm-level | 6 / 7 |

Full rules: `data/DATA_DICTIONARY.md`, `sql/02_etl_clean_and_load.sql`,
`sql/03_post_etl_audit.sql` (16 audit checks).

## Headline results

| Metric | Value |
|---|---:|
| Revenue 2024 → 2025 | ₦1,467.8m → **₦2,663.1m** (+81.4%) |
| Gross profit (TTM) | **₦860.3m** |
| Gross margin | **32.3%** |
| EBITDA (TTM) | **₦385.3m** (14.5%) |
| Closing cash (Dec 2025) | **₦349.1m** |
| Receivables / overdue | ₦682.9m / **₦487.1m** (71%) |
| DSO / AR days | 79.3 / 93.6 days |
| Low-margin contracts | **17 of 138** (<15%) |
| Top-20% client revenue share | **40.75%** |
| Revenue vs budget (cumulative) | **−₦140.4m** |
| Break-even revenue | ₦1,470.5m; margin of safety 44.8% |
| 2026 base forecast | ₦2,970.7m revenue · ₦280.7m EBITDA · ₦447.1m cash |
| Investment case | ₦120m · payback 19.1 months · NPV +₦44.4m · IRR 40.1% |

## Key findings

1. **Growth is real; earnings are volatile.** Monthly EBITDA was negative in 7 of 24 months
   and gross margin ranged from −34% to +65%. Lumpy billing and delivery overruns, not demand,
   drive the swings.
2. **The 2026 plan assumes a margin recovery it has not earned.** The base forecast uses the
   recent 74.6% direct-cost ratio, cutting EBITDA 27% despite 11.5% revenue growth. Restoring
   gross margin to the 2025 average adds **~₦205m of EBITDA**.
3. **Cash is trapped.** 52.8% of AR is over 90 days (₦360.7m). Collecting 40% releases
   **~₦144m** — more than a third of closing cash.
4. **A contract tail destroys margin.** 17 contracts carry ₦602.9m of revenue for ₦31.1m of
   gross profit (5.2%); a 15% floor adds **₦59.3m**.
5. **Mix is inverted.** Data & Analytics is the highest-margin line (35.8%) and fastest-growing
   market (18%) but only 16.2% of revenue; Strategy is the lowest-margin line (30.5%) in the
   slowest market (9%).

## Deliverables

| File | Description |
|---|---|
| `sql/00_create_database_and_schema.sql` | Database, schemas, raw tables |
| `sql/01_staging_setup_and_validation.sql` | BULK INSERT + profiling |
| `sql/02_etl_clean_and_load.sql` | Cleaning, dedupe, outlier and zero-value rules |
| `sql/03_post_etl_audit.sql` | 16 reconciliation/audit checks |
| `sql/04_financial_model.sql` | P&L, cash, contract/client, budget, opex, KPIs |
| `sql/05_forecast_roi_breakeven.sql` | Scenarios, break-even, NPV/IRR, market |
| `analysis/finance_pipeline.py` | Reproducible Python pipeline (source of truth) |
| `analysis/check_sql_parity.py` | Runs SQL 04–05 and compares 36 headline KPIs with `summary.json` |
| `excel/Financial_Model.xlsx` | 16 sheets, 9 native charts, 0 error cells |
| `excel/build_financial_model_excel.py` | Workbook builder |
| `powerbi/data/*.csv` | 12-table star schema |
| `powerbi/DAX_LIBRARY.md` | 25+ measures, relationships, validation checklist |
| `powerbi/BUILD_GUIDE.md` | Step-by-step Power BI Desktop build (5 pages) |
| `powerbi/star_schema.png` / `dashboard_mockup.png` | Model and layout diagrams |
| `powerbi/theme.json` | Report colour theme |
| `reports/EXECUTIVE_RECOMMENDATIONS.md/.html/.pdf` | Board memo: findings, 7 decisions, 90-day plan |
| `reports/MARKET_COMPETITOR_RESEARCH.md/.html/.pdf` | TAM, growth, shares, competitor profiles |
| `outputs/results/*.csv` | 15 analysis tables |
| `outputs/validation/sql_kpi_parity.csv` | SQL/Python KPI parity record |
| `outputs/charts/*.png` | 10 static charts |
| `outputs/summary.json` | Machine-readable KPI/log/driver summary |

## Workbook structure

`Dashboard · Assumptions · PnL · Cash_Flow · Budget_vs_Actual · Opex_Variance · Forecast ·
Scenarios · Contract_Profitability · Client_Profitability · Service_Lines · Segments ·
Regions · BreakEven_ROI · Market · Documentation`

The Dashboard has 9 native charts (revenue vs budget, margin trends, cash, service mix,
top clients). All formulas are live Excel — no hard-coded results. Inputs live in **Assumptions**
(opening cash, investment, growth, collection rates, seasonality, thresholds) and drive the
model through named references.

## Power BI pages

1. **Executive Overview** — KPI cards, revenue vs budget, margins, cash, service mix, top clients.
2. **Profitability** — service-line matrix, segment margin, contract margin bands, low-margin table.
3. **Cash & Working Capital** — DSO, AR, overdue, AR ageing matrix, collections vs outflows.
4. **Forecast & Investment** — scenario slicer, 2026 revenue/EBITDA/cash, break-even, NPV/IRR.
5. **Market & Clients** — TAM, share, growth, HHI, competitor table, Pareto.

Field-by-field instructions: `powerbi/BUILD_GUIDE.md`; measures: `powerbi/DAX_LIBRARY.md`.

## Reproduce

```bash
# 1. Optional: regenerate the synthetic source data (seed 2026)
python data/generate_finance_data.py

# 2. Rebuild every figure, chart and summary (the source of truth)
python analysis/finance_pipeline.py

# 2b. Check SQL/Python KPI parity (requires SQL Server)
python analysis/check_sql_parity.py

# 3. Rebuild the Excel model
python excel/build_financial_model_excel.py

# 4. Rebuild the Power BI star schema, diagrams and KPI JSON
python powerbi/build_powerbi_assets.py

# 5. Render the reports
python ../assets/build_docs.py reports/EXECUTIVE_RECOMMENDATIONS.md reports/EXECUTIVE_RECOMMENDATIONS.html "Meridian — Executive Recommendations"
```

Then follow `powerbi/BUILD_GUIDE.md` to author the `.pbix` in Power BI Desktop.

## Validation

- **SQL:** 16 post-ETL audit checks pass; staged vs loaded counts reconcile.
- **SQL parity:** `analysis/check_sql_parity.py` compares 36 headline KPIs in SQL 04–05 with
  `summary.json`; all pass within 0.01 (`outputs/validation/sql_kpi_parity.csv`). Heavy queries
  use `OPTION (MAX_GRANT_PERCENT = 1)` so a low-memory instance waits on small grants instead of
  stalling on `RESOURCE_SEMAPHORE`.
- **Excel:** COM recalculation reports **0 error cells**; P&L, budget, cash, forecast, NPV and
  IRR match `excel/summary.json`.
- **Power BI:** `DAX_LIBRARY.md` §11 lists 36 expected values; `BUILD_GUIDE.md` §7 flags the
  high-risk checks (revenue, GM, cash, AR, contract margin, forecast cash, HHI).
- **Reports:** every figure is traceable to `outputs/summary.json`.

**Scope note:** P&L, cash, budget and variance cover **Jan 2024–Dec 2025**. Contract, client,
service-line, segment and region tables cover the **full contract life** (billings run into
2026), so lifetime revenue (₦5.03bn) is larger than the two-year P&L total (₦4.13bn). Tables
are labelled "Revenue (life)" and this is documented in the workbook.

## Skills demonstrated

Financial modelling (P&L, cash-flow roll-forward, driver-based forecast) · budgeting and variance analysis ·
contract and client profitability · working-capital and AR ageing · scenario forecasting ·
break-even, NPV, IRR and payback · market sizing and competitor benchmarking · star-schema
modelling · DAX · Excel dashboarding · board-level business writing.

> Meridian Advisory Partners is a fictional business; all data is synthetic.

---

## SCD Type 2 Demonstration (isolated demo)

A genuine Slowly Changing Dimension Type 2 demonstration for the **contract commercial-scope dimension** is provided in [`scd2/`](scd2/README.md) with T-SQL script `sql/06_scd2_contract_terms.sql`, reproducible dataset, current/historical lookups and automated tests (`tests/test_scd2.py`). **Scope:** this SCD Type 2 support is claimed for the demo only, not for the core Meridian pipeline or other phases.
