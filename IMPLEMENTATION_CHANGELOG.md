# Implementation Changelog

Execution sequence followed `GapsPrompts/Prompt_Sequence.md`: **Prompt A** (baseline audit, read-only on existing files) -> **Prompt B** -> **Prompt C** -> **Prompt D** -> **Prompt E** -> **Prompt F** (independent final review, separate report). `MasterPrompts.md` was copied verbatim into the repository as `MASTER_IMPLEMENTATION_PROMPT.md`.

**Important worktree note:** Before Prompt A, branch `main` already contained uncommitted user changes across README, `ROADMAP.md/.html/.pdf`, `index.html`, `assets/*`, several phase READMEs and `build_report.py` / `build_dashboard.py` files. Those pre-existing edits were preserved and are **not** claimed as work from this improvement programme. No commits were made.

Status vocabulary (per `MASTER_IMPLEMENTATION_PROMPT.md`):
- **VERIFIED:** implementation inspected and successfully executed/tested here.
- **PARTIALLY VERIFIED:** some evidence verified, but part of execution requires unavailable external software.
- **UNVERIFIED:** not executed or confirmed.
- **NOT IMPLEMENTED:** capability does not exist.

---

## Stage 1 — Baseline technical audit (Prompt A) — VERIFIED

**Created (new files only):**
- `TECHNICAL_AUDIT_REPORT.md` — 16-phase audit across repository, Python, SQL, Excel, Power BI and QA.
- `PROJECT_INVENTORY.csv` — 16-row baseline project inventory.
- `GAP_REGISTER.csv` — findings `F-001` to `F-014` with severity, evidence path, status, correction and acceptance criteria.
- `QA_BASELINE_REPORT.md` — baseline QA facts (pytest collected **0 tests**, no `run_all.py`, no CI, no `.pbix` files, external Phase 1 data path, `dq_issues=0` semantics).
- `REMEDIATION_BACKLOG.md` — P0–P5 prioritised remediation backlog.

**Modified existing files:** none during the audit stage.

---

## Stage 2 — Phase 1 reproducibility (Prompt B) — VERIFIED

- **Provenance / redistribution:** `../RetailPro_Project1_Dataset/README.txt` states all contents are synthetic and fictional. Only the six CSVs required by `retailpro_pipeline.py` were copied (no PDFs or extra workbooks). Source sibling folder left untouched.
- **Dataset resolution order** in `phase-1-sql-retail/analysis/retailpro_pipeline.py`:
  1. `RETAILPRO_DATA_DIR` environment variable (if set)
  2. Packaged `phase-1-sql-retail/data/raw/` (default)
  3. Legacy `../RetailPro_Project1_Dataset/` fallback
- `resolve_source_dir()` validates presence of all 6 required CSVs and verifies SHA-256 hashes against `SHA256SUMS.txt` before loading, raising a clear error if missing or corrupted.
- **Execution evidence:** `python analysis/retailpro_pipeline.py` run from `phase-1-sql-retail/` succeeded (`Done. Results: 48`).
- **Benchmark preservation:** post-run `outputs/summary.json`, `q01_headline_kpis.csv` and `q48_reconciliation.csv` were compared to pre-run backups and matched (`summary.json` equality `True`, no `fc` differences). Later re-run through `run_all.py --phase 1 --run-pipelines --allow-overwrite` also produced **zero** changes to tracked files under `phase-1-sql-retail/outputs` (`git diff --stat` empty).

**Created:**
- `phase-1-sql-retail/data/raw/Branches.csv`
- `phase-1-sql-retail/data/raw/Categories.csv`
- `phase-1-sql-retail/data/raw/Customers_Raw.csv`
- `phase-1-sql-retail/data/raw/OrderDetails_Raw.csv`
- `phase-1-sql-retail/data/raw/Orders_Raw.csv`
- `phase-1-sql-retail/data/raw/Products.csv`
- `phase-1-sql-retail/data/raw/SHA256SUMS.txt`

**Modified:**
- `phase-1-sql-retail/analysis/retailpro_pipeline.py` (data directory resolution + checksum verification)
- `phase-1-sql-retail/README.md` ("Source data & reproducibility" section)
- `README.md` (packaged-data note and Phase 1 reproduce comment; also had its UTF-8 double-encoding from a PowerShell edit fully reversed and verified clean — 30 `₦` symbols, 40 em-dashes, 0 mojibake markers)

---

## Stage 3 — Data-quality assertion framework (Prompt C) — VERIFIED (Python execution); live T-SQL parity PARTIALLY VERIFIED / UNVERIFIED

- Reusable `DQCheck` dataclass + CSV writer with exact columns: `check_id, project_phase, check_name, check_description, expected_result, actual_result, violation_count, status, execution_timestamp` (statuses `PASS`, `FAIL`, `WARN`, `SKIP`).
- **293 real executed checks** across all 16 phases: **288 PASS, 0 FAIL, 5 WARN, 0 SKIP** (`check_id` uniqueness verified, 0 duplicate IDs, 0 null required fields).
- **Lifecycle distinction:** raw-source cleaning (Phases 1, 2, 5) labelled `[RAW SOURCE]` vs `[CLEAN LAYER]`; Phases 6–16 documented as curated warehouse post-ETL CSV exports.
- **Phase 5 SQL audit mapping:** all 16 blocks of `sql/03_post_etl_audit.sql` are inspected and represented by Python equivalents on star-schema CSV exports (`powerbi/data/` etc.), labelled `[SQL-AUDIT CSV EQUIV]` (`P5-SQL-01`..`P5-SQL-16`), plus raw/clean checks and recorded parity CSV check (`P5-PAR-001`).
- **5 WARN items (not hidden, not forced to PASS/FAIL):**
  - `P5-RAW-001` / `P5-RAW-002`: expected planted negative invoices (5) and business-key duplicates (9) in raw input (removed by ETL).
  - `P5-SQL-12`: valid contract NetValue vs invoiced-to-date variance (`27,303,067.00` NGN — SQL Block 12 reports variance, does not assert zero).
  - `P7-DQ-037` / `P7-DQ-038`: Phase 7 AR/AP subledger-vs-GL variances (`ar_recon_diff = -1455656.25`, `ap_recon_diff = -14031102.5`), explained by `dq_issues` scope (`q45` orphans + `q46` negative amounts only).
- **SQL parity script hardening (`check_sql_parity.py`):** `sqlcmd` lookup moved inside `main()` (no import-time crash); default server changed from machine-specific `SOLUTION` to `localhost` (`SQLSERVER` env var override retained; database configurable via `SQLSERVER_DATABASE`). When `sqlcmd` or SQL Server is unavailable, script exits `3`, reports `UNVERIFIED`, writes `outputs/validation/sql_parity_rerun_status.json`, and **does not overwrite** `sql_python_parity.csv`. Tested with nonexistent `SQLCMD` path: exit code `3`, SHA-256 of `sql_python_parity.csv` unchanged.

**Created:**
- `scripts/dq_framework.py`
- `scripts/build_dq_logs.py`
- `phase-1-sql-retail/outputs/dq_audit_log.csv` (and equivalent `phase-2...` through `phase-16.../outputs/dq_audit_log.csv` — 16 files total)
- `outputs/dq_audit_log_consolidated.csv`
- `outputs/DQ_CONSOLIDATED_REPORT.md`
- `phase-1-sql-retail/outputs/validation/sql_parity_rerun_status.json`

**Modified:**
- `phase-1-sql-retail/analysis/check_sql_parity.py`

**UNVERIFIED:** Live SQL Server execution of T-SQL `03_post_etl_audit.sql` and live re-run of Phase 1 `sqlcmd` parity (environment-dependent; recorded CSVs remain historical artifacts).

---

## Stage 4 — SCD Type 2 demonstration (Prompt D) — VERIFIED (Python demo); T-SQL script UNVERIFIED

- Demonstrated on **Phase 5 contract commercial scope** (`scd2_demo`), with business key `ContractID`, surrogate key `ContractSK`, `ValidFrom` (inclusive), `ValidTo` (inclusive end date, `9999-12-31` open), `IsCurrent`, and tracked attributes `ScopeTier`, `MonthlyFeeNgn`, `SLA_Tier`.
- Demonstrates initial records, two change events for `C-SCD2-001` (`2025-06-01` Standard->Premium, `2025-11-01` Premium->Enterprise), closing of old versions (no overlap, inclusive day before next `ValidFrom`), current-state lookup, and historical fact-to-dimension lookup (`INV-DEMO-001` -> Standard, `INV-DEMO-002` -> Premium, `INV-DEMO-003` -> Enterprise).
- **SQL Server script execution UNVERIFIED** (not executed against live SQL Server here); Python demo and 7 pytest tests executed and passed.

**Created:**
- `phase-5-financial-modelling/scd2/scd2.py`
- `phase-5-financial-modelling/scd2/demo_scd2.py`
- `phase-5-financial-modelling/scd2/data/contracts_scd2_source.csv`
- `phase-5-financial-modelling/scd2/data/invoices_for_scd2_lookup.csv`
- `phase-5-financial-modelling/scd2/outputs/dim_contract_scd2.csv`
- `phase-5-financial-modelling/scd2/outputs/current_contract_lookup.csv`
- `phase-5-financial-modelling/scd2/outputs/historical_fact_lookup.csv`
- `phase-5-financial-modelling/scd2/outputs/scd2_validation.json`
- `phase-5-financial-modelling/scd2/README.md` (rationale vs Type 1, Mermaid ER model diagram, Power BI modelling guidance, explicit demo-only scope)
- `phase-5-financial-modelling/sql/06_scd2_contract_terms.sql` (T-SQL demo using isolated `scd2_demo` schema, unique filtered current-row index, current/historical queries, overlap/current audit query)
- `tests/test_scd2.py`

**Modified:**
- `phase-5-financial-modelling/README.md` (short linked SCD2 demo section with explicit scope limitation; non-ASCII preserved)

---

## Stage 5 — Master execution framework, tests & CI (Prompt E + Master Stage 9/7) — VERIFIED locally; GitHub Actions run NOT EXECUTED

- `run_all.py` supports `--list`, `--phase N` (repeatable), `--all`, `--dry-run`, dependency checks (Python modules + required files/dirs), logging to `EXECUTION_LOG.txt`, error capture with timeouts, pytest execution, output validation against `qa/baseline_benchmarks.json` (captured from committed `summary.json` files), DQ log verification, recorded SQL parity CSV checks, `QA_SUMMARY.txt` and `QA_SUMMARY.json`.
- **Overwrite safeguards:** pipelines run only with `--run-pipelines --allow-overwrite`. Default / checks-only mode sets pipeline `SKIPPED` and phase `SUCCESS_CHECKS_ONLY` (separate from `SUCCESS`). Dry-run marks `mode: dry_run` with all 16 phases `SKIPPED`.
- **Exit codes:** `0` when no failed phase checks and tests pass (or tests skipped/dry-run); `1` when any required phase check or pytest fails; `2` for invalid usage; `check_sql_parity.py` returns `3` for unavailable SQL tooling/server (`UNVERIFIED`).
- **Tests:** `tests/` now has 26 passing tests (`pytest` 9.0.3): 7 SCD2 + 12 DQ framework + 7 runner/parity tests covering valid inputs, missing values, duplicates, invalid dates, invalid numerics, empty dataframes, unexpected schema (`SKIP`), reconciliation tolerance mismatch, overwrite safeguard, forced single-project failure (`exit 1`), failing tests (`exit 1`), and missing `sqlcmd` preservation of parity CSV.
- **CI:** `.github/workflows/ci.yml` (GitHub Actions `ubuntu-latest`, Python 3.12, installs `pandas numpy openpyxl matplotlib plotly pytest`, runs pytest, `run_all.py --all --dry-run`, `run_all.py --all`, and SCD2 demo). **Status:** file created and validated as YAML by syntax inspection; **NOT EXECUTED** on GitHub Actions (no workflow run evidence claimed).
- **Docs consistency:** `README.md`, `ROADMAP.md` and `phase-7-finance/README.md` updated to clarify `Tested` vs DQ validation vs unit tests, `dq_issues` scope vs Phase 7 GL reconciliation, currency convention (NGN for 1–5, USD for 6–16, synthetic/simulated), phase vs milestone vs release order, published vs deployed, and production-ready status. `.gitignore` extended with `.pytest_cache/`, `.coverage`, `htmlcov/`, `*.egg-info/`.

**Created:**
- `run_all.py`
- `tests/test_dq_framework.py`
- `tests/test_run_all.py`
- `.github/workflows/ci.yml`
- `qa/baseline_benchmarks.json`
- `qa/baseline_backup_phase1/` (pre-run Phase 1 backup files relocated out of pipeline `outputs/`)
- `QA_SUMMARY.txt`
- `QA_SUMMARY.json`
- `EXECUTION_LOG.txt`
- `MASTER_IMPLEMENTATION_PROMPT.md` (exact copy of `GapsPrompts/MasterPrompts.md`)
- `IMPLEMENTATION_CHANGELOG.md`
- `KNOWN_LIMITATIONS.md`
- `PORTFOLIO_IMPROVEMENT_REPORT.md`

**Modified:**
- `README.md` (terminology, currency/numbering, runner/DQ/SCD2 sections; also encoding restoration noted above)
- `ROADMAP.md` (currency note and `0 DQ issues` scope clarification only)
- `phase-7-finance/README.md` (appended DQ vs GL reconciliation explanation)
- `.gitignore`

---

## Baseline benchmark integrity check

- `qa/baseline_benchmarks.json` records numeric values from `outputs/summary.json` (and `excel/summary.json` for Phase 2, `powerbi/summary.json` for Phase 3) for Phases 1–3 and 5–16 (Phase 4 is a static presentation pack without `summary.json`).
- `run_all.py` compares every recorded numeric KPI against the live summary file (tolerance `1e-6`) on each verification run. All checks pass.

## Not claimed / out of scope

- No `.pbix` files were created or validated in Power BI Desktop; Phases 3 and 5 remain DAX/build-guide/mockup deliverables.
- No production deployment, Power BI Service publication, live SQL Server database deployment, or Docker/cloud infrastructure was implemented or claimed.
- Master Stage 10 (production-readiness deep assessment) and Stage 11 (predictive analytics proposal) are outside Prompts A–F; production readiness and predictive gaps are addressed as assessment/next steps in the independent review, not as built features.
