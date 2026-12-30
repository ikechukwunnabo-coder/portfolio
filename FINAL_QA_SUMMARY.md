# FINAL_QA_SUMMARY.md

**Date:** 2026-12-29  
**Reviewer:** Independent Senior Data Engineering & BI reviewer (Prompt F)  
**Scope:** `portfolio/` (16 phases) at HEAD `737c552c41348dbcc082da74c1c750a24bf9faf5` (`main`, single commit)  
**Worktree:** dirty pre-existing/uncommitted state preserved (99 modified, 41 untracked entries); no commits/checkouts/resets/stash; no user files deleted.

## Execution policy / side effects (reviewer)
- Live SQL parity `main()` calls (Phase 1 `analysis/check_sql_parity.py`, Phase 5 `analysis/check_sql_parity.py`) were executed via `importlib` with monkeypatched output dirs (`SQL_PARITY`/`VALIDATION`/`sql_parity...`) to temp dirs; tracked `phase-1-sql-retail/outputs/validation/sql_python_parity.csv` and `phase-5-financial-modelling/outputs/validation/sql_kpi_parity.csv` were NOT touched (SHA256 unchanged).
- Read-only SQL executed live: Phase 1/5 parity SQL; Phase 5 `sql/03_post_etl_audit.sql` (pure SELECTs) against `MeridianFinance`; Phase 6–9 `01_kpi_and_trends.sql`/`02_advanced_analytics.sql`/`analysis_views.sql` step/batch queries against `RealEstateAnalytics`, `FinanceAnalytics`, `OilGasAnalytics`, `HealthcareAnalytics`; SCD2 T-SQL (`sql/06_scd2_contract_terms.sql`) executed only in isolated temp DBs `PF_Reviewer_SCD2_Temp` / `PF_Reviewer_Idx_Temp` (created then dropped). **No user DB objects/data were modified.**
- Reviewer regenerated DQ artifacts by running `python scripts/build_dq_logs.py` (exit 0): all 16 `phase-*/outputs/dq_audit_log.csv`, `outputs/dq_audit_log_consolidated.csv`, `outputs/DQ_CONSOLIDATED_REPORT.md`.
- Pytest/runner invocations overwrite `QA_SUMMARY.json`, `QA_SUMMARY.txt`, `EXECUTION_LOG.txt`; nested pytest inside `run_all.py` overwrites `QA_SUMMARY.json` mid-run before outer runner rewrites it. The Phase 1 skip-parity test wrote untracked `phase-1-sql-retail/outputs/validation/sql_parity_rerun_status.json` (`status: UNVERIFIED`, missing `sqlcmd` path) while leaving tracked `sql_python_parity.csv` unchanged.
- No git commit was made. Baseline `GAP_REGISTER.csv` not edited.

## Commands executed (evidence)

| Command | Exit | Key observed result |
|---|---:|---|
| `python -m pytest tests -q` | 0 | `26 passed in 3.25s` (also `26 passed` under coverage `2.46s`; nested run `3.91s`) |
| `python -m pytest tests --collect-only -q` | 0 | `26 tests collected in 11.63s` (`test_dq_framework.py` 8, `test_run_all.py` 7, `test_scd2.py` 11 collected cases incl. parametrized) |
| `python run_all.py --list` | 0 | 16 phases listed; commands per phase 1,2,2,0,3,1,1,1,1,1,1,1,1,1,1,1; `dep_issues=0` for all; P6–P16 resolve `analysis/*pipeline.py` dynamically |
| `python run_all.py --all --dry-run` | 0 | Dry-run planning for all 16 phases; tests/pipelines not executed; exit 0 |
| `python run_all.py` (no mode) | 2 | Usage error (expected) |
| `python run_all.py --phase 99` | 2 | `No matching phases for [99]` (expected) |
| `python run_all.py --phase 1 --run-pipelines` (no `--allow-overwrite`) | 0 | `pipeline_status=SKIPPED`, `status=SUCCESS_CHECKS_ONLY`, `mode=checks_only_safeguard`, `overall_success=True`, `all_pipelines_executed_successfully=False`, `counts={'passed':0,'checks_only':1,'failed':0,'skipped':0}`; no `retailpro_pipeline.py` RUN in `EXECUTION_LOG.txt` |
| `python scripts/build_dq_logs.py` | 0 | `293 checks, 288 PASS, 0 FAIL, 5 WARN, 0 SKIP`; all 16 logs + consolidated CSV/MD written |
| Monkeypatch: missing dep for Phase 6 -> `run_all.main(["--phase","6","--skip-tests"])` | 0 | `overall_success=True`, `status=SKIPPED`, `failed=0` (**defect: missing dep skipped but not failed**) |
| Monkeypatch: missing Phase 6 `dq_audit_log.csv` | 0 | `overall_success=True`, `status=SUCCESS_CHECKS_ONLY`, `dq_status=SKIPPED` (**defect: missing DQ log skipped**) |
| Phase 1 parity skip test (`SQLCMD='C:\nonexistent_dir_pf\sqlcmd.exe'`) | 3 | `SKIPPED / UNVERIFIED...`; tracked `sql_python_parity.csv` SHA256 unchanged `D1F14403CBBF646E64BB446C290E5FA2453C30C94B38C9A31A1A10E3B81B6CD3` |
| Phase 1 live parity (temp output dir, monkeypatched) | 0 | **48/48 PASS** (`status: PASS`) matches recorded artifact |
| Phase 5 live KPI parity (temp validation dir, monkeypatched) | 0 | **36/36 PASS**; max abs diff 0.0048736 pp; matches recorded artifact |
| Phase 5 live `sql/03_post_etl_audit.sql` (`sqlcmd -S localhost -E -C -d MeridianFinance -i ... -b`) | 0 | Pure SELECTs; counts/keys/range/variance/DSO/AR matched Python CSV/summary values |
| SCD2 T-SQL default `sqlcmd` (no `-I`) in isolated temp DB | 1 | `Msg 1934 ... QUOTED_IDENTIFIER` on filtered unique index (`06_scd2_contract_terms.sql:42-48`); partial empty tables left |
| SCD2 T-SQL with `sqlcmd -I` in isolated temp DB | 0 | 4 dim rows exact; boundaries/current/overlap checks PASS; duplicate-current insert blocked (`Msg 2601`, exit 1) |
| Phase 6 `sql/analysis_views.sql` whole-file (`sqlcmd -b`) | 0 | Q1–Q6 executed (not Q1–Q10); Q1 matches `q01_listing_status.csv` |
| Phase 6 `sql/01/02` whole-file (`sqlcmd -b`) | 0/0 | Execute, but structural/semantic defects found (see report) |
| Phase 7 `sql/01/02` whole-file (`sqlcmd -b`) | 0/0 | Execute; deterministic/semantic defects found (`GETDATE()`, daily/month join, denominator) |
| Phase 8 `sql/01/02` whole-file (`sqlcmd -b`) | 0/0 | Execute; 42 exact, 4 MonthStart-day-only, 1 rounding 0.01, 1 extra-column only |
| Phase 9 `sql/01/02` whole-file (`sqlcmd -b`) | 1/1 | **FAIL** `Msg 8117` `SUM(bit)` on `StockoutFlag` (6 step locations) |
| `python run_all.py --all` (final, last shell command) | 0 | `Phases selected: 16 | Pipeline SUCCESS: 0 | Checks-only PASS: 16 | FAILED: 0 | SKIPPED: 0`; `Tests: PASS`; `Overall success: True`; `all_pipelines_executed_successfully=False`; DQ 288P/5W/0F per phase checks-only; P1/P5 parity recorded PASS. |

## SQL environment (live, verified)
- Service: `MSSQLSERVER` Running. `sqlcmd` available, `-S localhost -E -C -b` works.
- Online DBs present: `FinanceAnalytics`, `HealthcareAnalytics`, `MeridianFinance`, `OilGasAnalytics`, `RealEstateAnalytics`, `RetailAnalytics`, `RetailProAnalytics`.
- Missing DBs for SQL phases: Phase 10 `LogisticsAnalytics`, Phase 11 `TelecomAnalytics`; Phases 12–16 SQL files have no `USE` statement and only header-comment DB names (`EducationAnalytics`, `AgricultureAnalytics`, `MarketingAnalytics`, `HRAnalytics`, `GovernmentAnalytics`) so those DBs also absent locally.

## Live SQL parity/data identity (Phases 6–9)
- **Data identity (100%):** all 36 tables across `RealEstateAnalytics` (8), `FinanceAnalytics` (12), `OilGasAnalytics` (8), `HealthcareAnalytics` (8) match `phase-*/data/<Table>.csv` on exact row counts and sums of every non-bit numeric column (`mismatches=[]`).
- **Comparison method:** per-step SQL chunks extracted by `/* STEP N */` markers, executed with `SET NOCOUNT ON` via `sqlcmd -W -s "|" -w 65535`; compared to authoritative `outputs/summary.json` `results_index` CSVs (`qNN_name.csv`) by shared-column multiset with 2dp numeric normalization and ISO date normalization. Column-name-only and `MonthStart` day-label-only differences reported separately.
- **Phase 6 (38 compared):** 10 EXACT, 8 COLS_ONLY, 0 MONTHSTART_ONLY, 19 VAL_DIFF, 1 missing-range (Steps 15–24 absent from T-SQL). `01` header claims 1–24 but contains only Steps 1–14; Steps 1–14 misaligned to Python numbering; Steps 25–48 align topically. Step 48 SQL `Variance=0.60` (reconciliation FAIL) due to `decimal(38,2)` per-row rounding vs Python float sum (`0.0`).
- **Phase 7 (48):** 21 EXACT, 6 COLS_ONLY, 2 MONTHSTART_ONLY (Steps 1–2), 18 VAL_DIFF, 1 SQL_NO_ROWS_PARSED (Step 45 step-chunk returned no parsed rows). Key defects: `GETDATE()` aging (10/12/31/32), daily `d.FullDate` joined to monthly budget `PeriodStart` (16/17/18/39), `SharePct` denominator uses all customers not top-10 (40/41), `MIN(d.FullDate)` MonthStart label.
- **Phase 8 (48):** 42 EXACT, 1 COLS_ONLY (Step 48 extra `TotalBOE` only), 4 MONTHSTART_ONLY (5,6,17,33), 1 VAL_DIFF (Step 9 `AvgDailyBOE` rounding 4398192.67 SQL vs 4398192.66 PY).
- **Phase 9 (48):** 31 EXACT, 1 COLS_ONLY (Step 33 `FullDate` vs `AdmissionDate`), 1 MONTHSTART_ONLY (Step 2), 9 VAL_DIFF, 6 SQL_ERROR (`Msg 8117` sum(bit) Steps 20,22,23,37,39,48). Key defects: Step 30 Cartesian self-join `dp.DepartmentID=dp.DepartmentID` (`02:61`), Step 7 `DaysInMonth` uses admission-days not calendar month, Step 19 `AVG(int)` truncation, Step 24 integer division + `NULLIF(ClosingStock,0)` excludes zeros.

## Required QA status categories

| Category | Status | Evidence |
|---|---|---|
| Unit tests | VERIFIED | `pytest tests -q` -> `26 passed` (exit 0); collection 26. |
| Data-quality assertions | PARTIALLY VERIFIED | `build_dq_logs.py` exit 0; 293 checks (288 PASS/0 FAIL/5 WARN/0 SKIP); 16/16 logs + consolidated; schema/PK/duplicate/fail-vs-violation rules pass. Defects: 3 P5 WARN rows hardcoded with `violation_count=0`; `check_domain` counts distinct bad values and silently skips missing columns; P1 hash check existence-only; SQL-audit blocks are CSV/reporting equivalents (no T-SQL THROW assertions). |
| SQL/Python parity (recorded) | VERIFIED (recorded artifacts) | P1 48/48 PASS recorded CSV; P5 36/36 PASS recorded CSV; both SHA256 unchanged after reviewer runs. |
| SQL/Python parity (live re-run) | PARTIALLY VERIFIED | P1 live 48/48 PASS (temp dir); P5 live 36/36 PASS (temp dir); P5 post-ETL audit SQL exit 0 and values match. P6–P9 DB↔CSV identity exact for 36 tables, but step SQL has structural/semantic defects (P6 missing 15–24/misaligned/variance 0.60; P9 6 SQL_ERROR; P7/P8/P9 date/logic defects). P10–P16 live SQL UNVERIFIED (missing DBs / no USE/schema). |
| Excel validation | PARTIALLY VERIFIED | Static openpyxl read: 14 `.xlsx` files opened; 0 error literals (`#REF!/#DIV/0!/#VALUE!/#NAME?/#N/A/#NULL!/#NUM!`); Phase 5 `Financial_Model.xlsx` has 16 sheets and 1497 formula cells; others 0 formula cells (values/static). Live Excel Desktop recalculation/COM not run -> UNVERIFIED. |
| Power BI DAX/interactive validation | UNVERIFIED | No `.pbix/.pbit` in repo. P3/P5 have DAX libraries/build guides/theme/mockup/CSV star-schema assets. Power BI Desktop interactive behavior, DAX execution, and Service publish NOT run (`NOT DEPLOYED`). |
| SCD2 (Python vs T-SQL) | PARTIALLY VERIFIED | Python `scd2.py`/`demo_scd2.py`/pytest pass (boundaries, no overlaps, unique current, closed old row). T-SQL `06_scd2_contract_terms.sql` semantics match in isolated temp DB **only with `sqlcmd -I`** (QUOTED_IDENTIFIER on); default `sqlcmd` fails `Msg 1934` on filtered unique index. Not executed against real `MeridianFinance` (isolated temp DBs only). |
| Master runner | PARTIALLY VERIFIED | `--list/--all --dry-run` exit 0; no-arg/invalid exit 2; overwrite safeguard blocks pipeline (exit 0 checks-only). Defects: missing dependency returns overall_success=True/SKIPPED (not FAILED); missing DQ log returns overall_success=True/SUCCESS_CHECKS_ONLY; dry-run records status as `SKIPPED` (not explicit DRY_RUN label). |
| Benchmark preservation | VERIFIED (observed) | `qa/baseline_benchmarks.json` present. Hash drift check against 647-file pre-run snapshot: changed=0, missing=0. Tracked `summary.json`/parity CSV diffs: none observed for tracked parity/summary files. Phase 1/2/3/5 headline KPIs match recorded values. |
| Synthetic disclaimers | VERIFIED | Root README/ROADMAP/index.html and all 16 phase READMEs contain synthetic/fictional/simulated disclaimer text (19/19 checked). No mojibake tokens (`â€`, `â‚¦`, `Ã¢`, `ï¿½`, U+FFFD) found in those files. |
| CI execution | NOT DEPLOYED | `.github/workflows/ci.yml` exists (ubuntu-latest, Python 3.12, `pytest`, `run_all --all --dry-run`, `run_all --all`, `demo_scd2.py`; permissions read-only) but is **untracked/unpushed** and no remote CI run was observed. Local equivalent commands pass. |
| Production deployment | NOT DEPLOYED | No deployment evidence; no production DB migration/runbook for SCD2 in real `MeridianFinance`; no Power BI Service publish; no secrets/IAM/monitoring/alerting evidence; Phase 6–9 SQL depend on pre-existing local DBs; Phase 10–16 DBs absent. |

## Measured coverage (limited scope)
Command: `coverage run --rcfile=/dev/null --source=scripts,phase-5-financial-modelling/scd2,run_all -m pytest tests -q` (then `coverage report --include=...`)

| File | Stmts | Miss | Cover |
|---|---:|---:|---:|
| `phase-5-financial-modelling/scd2/scd2.py` | 81 | 6 | 93% |
| `run_all.py` | 226 | 48 | 79% |
| `scripts/build_dq_logs.py` | 260 | 220 | 15% |
| `scripts/dq_framework.py` | 39 | 0 | 100% |
| **TOTAL (measured files only)** | **606** | **274** | **55%** |

Limits: `demo_scd2.py` 0% under pytest; `analysis/check_sql_parity.py` runs via subprocess (untraced); no `analysis/*pipeline.py` executed by pytest; many `run_all` tests mock subprocess. `ruff` not installed (`python -m ruff --version` exit 1) -> lint UNVERIFIED.

## External tools/credentials/access required to close UNVERIFIED items
- Power BI Desktop + licensed Power BI Service workspace/tenant to validate `.pbix`/DAX measures, refresh, and publish (currently no `.pbix`).
- SQL Server DBs/schemas + ETL/load for Phases 10–16 (`LogisticsAnalytics`, `TelecomAnalytics`, and the 5 DBs named only in comments) before live SQL parity/execution can be claimed.
- Approved DBA change window to run SCD2 T-SQL in real `MeridianFinance` (and to add `SET QUOTED_IDENTIFIER ON` / deployment wrapper as needed).
- GitHub remote push + Actions run evidence for CI (`.github/workflows/ci.yml` currently untracked).
- Excel Desktop (COM) for recalculation/volatile-formula validation; static openpyxl checks only were run.
- `ruff` (or chosen linter) installed in environment/CI; lint not executed.
- Production secrets/IAM/monitoring/alerting/runbooks for any real deployment claim.

## Final master run
- Final command (last shell command executed in this review): `python run_all.py --all`
- Result: exit `0`; `Phases selected: 16 | Pipeline SUCCESS: 0 | Checks-only PASS: 16 | FAILED: 0 | SKIPPED: 0`; `Tests: PASS`; `Overall success: True`; `all_pipelines_executed_successfully=False`.
