# Technical Audit Report (Prompt A / Stage 1 Baseline)

**Scope:** Read-only technical audit of 16-project Data Analytics Portfolio (no files modified except this audit report set).  
**Date:** 2026-12-29 (local) | **Repo:** `portfolio` (branch `main`, dirty worktree pre-existing) | **Auditor mode:** evidence-based inspection

## 1) Complete Project Inventory
See `PROJECT_INVENTORY.csv` (16 rows). Key facts:
- 16 phase folders present (`phase-1`..`phase-16`) + shared `assets/`, hub `index.html`, `README.md`, `ROADMAP.md/html/pdf`.
- Python pipelines: Phase 1,5,6-16 have `analysis/*pipeline.py`; Phase 2/3 have generator/build scripts; Phase 4 is static presentation pack.
- SQL: Phase 1 (6 scripts), Phase 5 (6 scripts), Phase 6 (3 scripts), Phases 7-16 (2 scripts each). SQL dialect documented as T-SQL (Phase 1/5 scripts use `GO`/BULK INSERT patterns).
- Power BI: Phase 3 and 5 ship DAX/build guides/mockups/theme; **no `.pbix` files found** (consistent with README). No PBIX for other phases.
- Outputs: all pipeline phases have `outputs/summary.json` except Phase 2 (has `excel/summary.json`) and Phases 3-4 (no outputs summary by design). Phases 6-16 each have 48 result CSVs; Phase 6 has 58.
- Automated test files (`*test*.py`): **0**. `pytest -q` collected 0 tests. No CI workflow (`.github/` absent). No `run_all.py/.ps1`.

## 2) Technical Architecture Assessment
- **Pattern (strong, consistent):** per-phase self-contained folder with data/SQL/analysis/outputs/report/dashboard/README; shared hub assets. Phases 6-16 follow a repeatable 48-step SQL-audit template (good maintainability).
- **Source-of-truth:** Python pipelines generate CSV/JSON/chart outputs; SQL scripts exist as reporting/parity layer. Phase 5 has SQL-vs-Python KPI parity artifact (`outputs/validation/sql_kpi_parity.csv`, 36/36 PASS). Phase 1 has SQL parity exports + `outputs/validation/sql_python_parity.csv` (48/48 PASS recorded).
- **Reproducibility gaps:** Phase 1 pipeline hardcodes external raw-data path `../RetailPro_Project1_Dataset/` (`phase-1-sql-retail/analysis/retailpro_pipeline.py:31,85-90`); data exists in sibling workspace folder but not packaged in repo and not checksummed. No master runner; per-phase commands only.
- **Orchestration/CI:** none. Dependency pinning exists (`requirements.txt`) but no lock/freeze, no environment bootstrap script, no CI.
- **Data lifecycle clarity:** mixed. READMEs claim “synthetic/practice dataset” but Phase 6-16 also claim “DQ 0 issues” without an executable audit log proving which checks ran against which dataset state.

## 3) Python Audit
- **Syntax/imports:** static inspection shows clean, straightforward pandas/matplotlib/plotly scripts; no obvious syntax errors seen. (Not executed end-to-end here to avoid mutating validated outputs.)
- **Reproducibility controls:** scripts use deterministic file reads and fixed relative paths; no random seeds needed for most (Phase 2/3/5 include generators). Phase 1 depends on external path (blocking). Some pipelines write outputs/charts directly with no `--dry-run`/no-overwrite guard.
- **Error handling/logging:** minimal (basic file IO, no structured logging/exit-code conventions). `check_sql_parity.py` depends on local `sqlcmd` and env/server default `SOLUTION` (`phase-1-sql-retail/analysis/check_sql_parity.py:14-38`) — not portable.
- **Packaging:** no `pyproject`/package; scripts run as files. `__pycache__` dirs exist on disk but are gitignored (`.gitignore` includes `__pycache__/`); no tracked pyc found.
- **Risk:** medium (runs locally) but low production-hardening.

## 4) SQL Audit
- **Coverage:** real SQL analysis scripts present for 13 phases (1,5,6-16). Phase 5 includes full chain (`00` schema/staging/ETL/post-ETL audit/model/forecast). Phase 1 includes schema/staging/ETL/audit/analyses.
- **Quality patterns:** uses CTEs, window functions, NULLIF/ISNULL guards, reconciliation/audit steps (e.g., Phase 1 `03_post_etl_audit.sql`; Phase 5 `03_post_etl_audit.sql` 16 checks; Phase 6/7 include DQ/reconciliation steps in SQL). 
- **Gaps:** No machine-readable DQ assertion outputs. No automated SQL test harness. SQL execution not verified in this audit (SQL Server/sqlcmd not invoked). Phases 6-16 “48-step audit” claims are supported by script/result-file presence, but execution evidence is indirect (summary/result CSVs), not a captured test run.
- **Portability:** T-SQL specific (`GO`, SQL Server functions) — expected but limits CI portability.

## 5) Data-Quality Audit
- **Evidence present:** Phase 1 README + audit SQL + parity CSV; Phase 5 post-ETL audit SQL (16 checks) + KPI parity; Phases 6-9/10-16 `summary.json` reports `dq_issues: 0`; Phase 7 has DQ/reconciliation result CSVs (`q45_dq_orphan_accounts.csv`, `q46_dq_invalid_amounts.csv`, `q47_ar_reconciliation.csv`, `q48_ap_reconciliation.csv`) and `ar/ap recon diff` fields in summary.
- **Critical gap:** No `dq_audit_log.csv` / unified assertion framework; “0 issues” is not traceable to named checks with expected/actual/violation_count/timestamp per run. Some checks are embedded as SQL/result rows but not standardized.
- **Data-risk note:** Phase 7 summary shows `dq_issues: 0` but also `ar_recon_diff: -1455656.25` and `ap_recon_diff: -14031102.5` (evidence: `phase-7-finance/outputs/summary.json`) — this is a consistency/documentation red flag requiring investigation (may be definitional, but currently unexplained vs “0 DQ issues”).

## 6) Excel Audit
- Phase 2: `excel/EcoAdventure_Report.xlsx` + builder + `excel/summary.json` present (README claims 0 formula errors). Not opened in Excel COM here.
- Phase 5: `excel/Financial_Model.xlsx` + builder present; README claims 36/36 KPI parity and 0 Excel error cells. Reconciliation artifact supports KPI parity; formula-error claim not re-validated live.
- Phases 6-16: dashboards/reports exist; Excel workbooks present in some phases (not exhaustively re-validated).

## 7) Power BI Evidence Audit
- Phase 3: `powerbi/` contains DAX library, build guide, star schema image, dashboard mockup, summary, build script. **No PBIX**. Claim “Requires Power BI Desktop / no .pbix shipped” is accurate.
- Phase 5: `powerbi/` contains DAX library, build guide, mockup, star schema, theme, summary, build script. **No PBIX**. Accurate.
- No screenshots claimed as interactive PBIX; hub uses dashboard screenshots (`assets/screenshots/phase-*.png`) — static evidence exists.
- **Limitation:** cannot validate DAX measures/model relationships interactively without Power BI Desktop/PBIX.

## 8) Reproducibility Assessment
- **Can reproduce (with Python deps):** Phases 2,3,5,6-16 appear runnable from source/scripts (not executed). 
- **Blocked/fragile:** Phase 1 requires external `../RetailPro_Project1_Dataset/` (exists in workspace sibling but not in-repo). Phase 1 SQL parity requires SQL Server + sqlcmd + local server name.
- **Missing:** `run_all` orchestrator, environment checks, dry-run, execution log/QA summary generator, checksums for raw inputs.

## 9) Testing and Automation Assessment
- No unit/integration tests, no pytest config, no coverage, no CI. `pytest -q` => no tests collected.
- Validation is artifact-based (parity CSVs, summary.json DQ counts) rather than executable automated test suite.
- No pre-commit/lint config observed; requirements include tools but no enforced gate.

## 10) Documentation Consistency Assessment
- Strengths: prominent synthetic-data/simulated-results disclaimers; clear status labels in README/ROADMAP; Phase 1 notes external dependency.
- Issues: “Tested” used broadly for Phases 6-16 but means “DQ 0 in summary/outputs”, not automated tests (ambiguous). Phase 7 DQ=0 conflicts with non-zero recon diffs in summary (needs explanation). ROADMAP has minor encoding/character artifacts in text (mojibake like `A�`, `�-?`) in places; content still readable. Duplicate `INSTRUCTION.md`/`INSTURCTION.md` (identical size). Root contains `__pycache__/` dir on disk (gitignored) and `ChatLog2.md` (large internal log).

## 11) Security and Production-Readiness Assessment
- No secrets/credentials committed observed. `.gitignore` minimal. Local SQL parity script defaults to machine/server name `SOLUTION` (environment-specific, not a secret but a portability leak).
- No production deployment artifacts (Docker, env templates, API, auth, monitoring) — consistent with “Not deployed”.
- No PII risk apparent (synthetic data). Large binaries/pdfs committed (acceptable for portfolio, but increases repo size).

## 12) Dependency / Risk Map (for remediation)
- **B (reproducibility)** depends on A findings; safe first (isolated to Phase 1 + docs).
- **C (DQ framework)** depends on inventory of real checks (A) and should reuse existing summary/result patterns; can be added without changing KPIs.
- **D (SCD2 demo)** independent but should target Phase 5 (has SQL+model) to minimize schema ripple.
- **E (run_all)** depends on knowing per-phase commands (A) and should not regenerate validated outputs by default; must surface skips/failures.
- **F (final review)** depends on B-E evidence.
