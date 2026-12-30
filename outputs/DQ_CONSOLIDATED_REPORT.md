# Consolidated DQ Audit Report

Generated: 2026-12-30T03:03:11+00:00

> Scope: real executed checks on committed raw and cleaned CSV datasets and pipeline summary artifacts. No synthetic pass results are inserted. WARN/FAIL entries are reported as observed.
> Raw-source cleaning pipelines (Phases 1, 2, 5) intentionally contain source defects removed by ETL; checks explicitly label `[RAW SOURCE]` vs `[CLEAN LAYER]` where applicable. Curated warehouse audits (Phases 6-16) validate exported star-schema snapshots.

| Phase | Total | PASS | FAIL | WARN | SKIP |
|---|---:|---:|---:|---:|---:|
| Phase 1 | 11 | 11 | 0 | 0 | 0 |
| Phase 2 | 6 | 6 | 0 | 0 | 0 |
| Phase 3 | 8 | 8 | 0 | 0 | 0 |
| Phase 4 | 1 | 1 | 0 | 0 | 0 |
| Phase 5 | 24 | 21 | 0 | 3 | 0 |
| Phase 6 | 27 | 27 | 0 | 0 | 0 |
| Phase 7 | 37 | 35 | 0 | 2 | 0 |
| Phase 8 | 22 | 22 | 0 | 0 | 0 |
| Phase 9 | 20 | 20 | 0 | 0 | 0 |
| Phase 10 | 20 | 20 | 0 | 0 | 0 |
| Phase 11 | 19 | 19 | 0 | 0 | 0 |
| Phase 12 | 22 | 22 | 0 | 0 | 0 |
| Phase 13 | 20 | 20 | 0 | 0 | 0 |
| Phase 14 | 13 | 13 | 0 | 0 | 0 |
| Phase 15 | 22 | 22 | 0 | 0 | 0 |
| Phase 16 | 21 | 21 | 0 | 0 | 0 |

**Totals:** 293 checks - PASS 288, FAIL 0, WARN 5, SKIP 0.

## Non-PASS / Non-Fail Attention Items (WARN/FAIL)

- `Phase 5` `P5-RAW-001` (WARN): [RAW SOURCE] Planted negative invoices present in raw input and removed by ETL (expected raw defect, not clean-layer failure) -> raw_negative_invoices=5 (also tracked by pipeline ETL log)
- `Phase 5` `P5-RAW-002` (WARN): [RAW SOURCE] Planted duplicate business-key invoices in raw input and removed by ETL (expected raw defect, not clean-layer failure) -> raw_duplicate_business_keys=9 (expected 15 raw rows removed incl. duplicates)
- `Phase 5` `P5-SQL-12` (WARN): [SQL-AUDIT CSV EQUIV] Block 12 valid contract NetValue vs invoiced value variance (SQL reports variance, does not assert zero) -> contract_net=5054843210.00, invoiced=5027540143.00, variance=27303067.00
- `Phase 7` `P7-DQ-037` (WARN): ar_recon_diff (subledger minus GL; summary dq_issues sums Step 45 orphan journal accounts + Step 46 negative amounts only, NOT Step 47/48 GL reconciliation variance) -> ar_recon_diff=-1455656.25
- `Phase 7` `P7-DQ-038` (WARN): ap_recon_diff (subledger minus GL; summary dq_issues sums Step 45 orphan journal accounts + Step 46 negative amounts only, NOT Step 47/48 GL reconciliation variance) -> ap_recon_diff=-14031102.5

## Existing SQL Audit Inspection vs Python DQ Execution

Inspection of `sql/` scripts found real T-SQL validation logic, separate from Python `dq_audit_log.csv` execution:
- **Phase 1:** `sql/04_kpi_and_trends.sql` and `sql/05_advanced_analytics.sql` define 48 analysis/DQ steps; Python equivalents on packaged raw/cleaned CSVs are checks `P1-DQ-*` (11 executed). Prior `sql_python_parity.csv` (48/48 PASS) is a recorded SQL Server artifact; live SQL Server parity re-run is UNVERIFIED in this environment.
- **Phase 5:** `sql/03_post_etl_audit.sql` contains 16 SQL blocks. Rows `P5-SQL-01` to `P5-SQL-16` execute Python equivalents on committed star-schema exports in `powerbi/data/` (table mapping: Clients->DimClients.csv, Contracts->DimContracts.csv, Invoices->FactInvoices.csv, ContractCosts->FactContractCosts.csv, Opex->FactOpex.csv, BudgetRevenue->FactBudget.csv, Market->outputs/results/market_share.csv, Competitors->DimCompetitor.csv). They are labelled `[SQL-AUDIT CSV EQUIV]` and do NOT claim live SQL Server execution. Prior `sql_kpi_parity.csv` (36/36 PASS) is reported via `P5-PAR-001`.
- **Phases 6-16:** `sql/02_advanced_analytics.sql` places DQ and reconciliation queries near the end of the 48 steps (Step 46 data quality in Phase 6; Steps 45-46 DQ + Steps 47-48 AR/AP GL reconciliation in Phase 7; Steps 45-46 or 46-47 DQ + Steps 47-48 audit row-count/KPI reconciliation in Phases 8-9; Steps 46-47 DQ + Step 48 KPI control totals in Phases 10-15; Steps 44-45 DQ + Step 46 revenue/expenditure reconciliation in Phase 16).
- **`dq_issues=0` scope (Phases 6-16):** `summary.json` `dq_issues` sums only the narrow defect queries mapped in each pipeline (for Phase 7, `finance_pipeline.py` line 184 sets `dq_issues = q45 + q46`, i.e. orphan journal account rows + negative/invalid amounts). It does NOT include Step 47/48 subledger-vs-GL variances. That is why Phase 7 can truthfully report `dq_issues=0` while `ar_recon_diff=-1455656.25` (AR subledger 1,984,593.75 vs GL 3,440,250.00) and `ap_recon_diff=-14031102.5` (AP subledger 2,976,937.50 vs GL 17,008,040.00) are non-zero. These variances are surfaced as WARN checks `P7-DQ-*` rather than silently hidden or reclassified as PASS.

## Data Lifecycle Position (Raw Cleaning vs Curated Warehouse)

- **Raw-source cleaning pipelines (Phases 1, 2, 5):** committed raw CSVs intentionally contain planted defects (duplicates, negative amounts, mixed case labels, mixed date formats). Non-zero raw anomalies are documented and labelled `[RAW SOURCE]`; clean-layer checks (`[CLEAN LAYER]`) verify post-ETL outputs have 0 residual duplicates/negatives/orphans. WARN on raw layers is expected design evidence, not a failed clean dataset.
- **Curated warehouse post-ETL snapshots (Phases 6-16):** CSVs under `data/Dim*.csv` and `data/Fact*.csv` are exported star-schema tables representing post-ETL warehouse output. Zero-violation assertions here apply to exported snapshot integrity (PK uniqueness, FK referential integrity, non-null, non-negative, date parseability, domain values), not to interactive SQL Server runtime state.
