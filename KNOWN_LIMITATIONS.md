# Known Limitations

This document lists remaining technical, environment and evidence limitations after implementing Prompts A–E. Status labels follow `MASTER_IMPLEMENTATION_PROMPT.md`.

## 1. External software dependencies (not available in this verification context)

1. **SQL Server live execution — UNVERIFIED.**
   - Phase 1 `sqlcmd` parity (`check_sql_parity.py`) was **not** re-executed against a running SQL Server instance during this programme (an environment-configured missing `SQLCMD` path test verified graceful `UNVERIFIED` handling, exit code 3, and preservation of the recorded parity CSV).
   - Recorded `sql_python_parity.csv` (48/48 PASS for Phase 1) and `sql_kpi_parity.csv` (36/36 PASS for Phase 5) are **prior recorded artifacts**, not proof of a live re-run today.
   - Phase 5 `sql/03_post_etl_audit.sql` (16 blocks) and Phase 5 `sql/06_scd2_contract_terms.sql` (SCD2 T-SQL demo) were **not** executed on live SQL Server here. Phase 5 DQ log rows `P5-SQL-*` execute Python equivalents on exported CSVs and are explicitly labelled `[SQL-AUDIT CSV EQUIV]`.
   - Phases 6–16 `sql/01_kpi_and_trends.sql` and `sql/02_advanced_analytics.sql` have **no** Python-vs-live-SQL parity script (`parity_status` = `SKIPPED (no SQL/Python parity script for this phase)` in `run_all.py`).
2. **Power BI Desktop / Power BI Service — UNVERIFIED / NOT DEPLOYED.**
   - No `.pbix` files exist in the repository. Phases 3 and 5 ship star-schema CSVs, DAX libraries, build guides, themes, mockups and `DASHBOARD.html` demonstrations.
   - Interactive filter behaviour, Power Query execution in Desktop, DAX evaluation in a published semantic model, and Power BI Service deployment have **not** been validated here. `DASHBOARD.html` pages and PNG mockups are not interactive `.pbix` evidence.
   - SCD Type 2 Power BI modelling guidance is documented but not implemented in a `.pbix` semantic model.

## 2. Data lifecycle & business-metric interpretations

1. **Synthetic data and simulated business results everywhere.** All 16 projects use synthetic/fictional data. Headline KPIs, AR/AP balances and P&L figures are simulated, not real company performance. Disclaimers are retained.
2. **Planted raw defects (Phases 1, 2, 5).** Raw CSVs intentionally include duplicates, negative amounts and malformed dates/labels for ETL cleaning demonstrations. Non-zero `[RAW SOURCE]` anomalies in `dq_audit_log.csv` are intentional (`WARN`), not clean-layer defects.
3. **Phase 7 subledger-vs-GL reconciliation variances.** `dq_issues = 0` covers only Step 45 (orphan journal account IDs) + Step 46 (negative/invalid monetary amounts). Step 47/48 GL reconciliation differences remain non-zero (`ar_recon_diff = -1,455,656.25`, `ap_recon_diff = -14,031,102.50`) on the simulated dataset and are surfaced as `WARN`, not resolved or suppressed.
4. **Phase 5 contract vs invoiced variance.** Valid contract NetValue (`5,054,843,210.00` NGN) exceeds invoiced value (`5,027,540,143.00` NGN) by `27,303,067.00` NGN (`P5-SQL-12` WARN). SQL Block 12 reports this variance without asserting zero.
5. **Dates parsing in DQ checks.** `pd.to_datetime(..., format="mixed", dayfirst=True)` handles the portfolio's mixed ISO and `DD/MM/YYYY` strings, but `dayfirst=True` on ambiguous slash dates (e.g. `05/06/2025` meaning May 6 in US format) would interpret day-first. Project conventions use `DD/MM/YYYY` where non-ISO.

## 3. Master execution framework & testing boundaries

1. **Default `run_all.py` mode is checks-only.** Running `python run_all.py --all` or `python run_all.py --phase N` does **not** re-run Python pipelines unless `--run-pipelines --allow-overwrite` is passed. `overall_success: true` in checks-only mode means **verification checks and pytest passed**, while `all_pipelines_executed_successfully` is `false` and pipeline status fields show `SKIPPED`.
2. **Pipeline registry coverage varies by phase:**
   - Phase 4 is a static presentation pack (no Python pipeline; checks presence of case-study/CV docs).
   - Phase 1 command list runs `analysis/retailpro_pipeline.py` (does not invoke `build_dashboard.py` or `build_report.py` unless configured by user).
   - Phases 6–16 dynamically resolve `analysis/*pipeline.py` and do not automatically chain separate `build_dashboard.py` / `build_report.py` scripts (Phase 7's pipeline is `analysis/finance_pipeline.py` — `build_dashboard.py` is listed in registry notes only).
3. **Benchmark baseline is a snapshot.** `qa/baseline_benchmarks.json` was captured from committed `summary.json` files after Prompt A/B (Phase 1 benchmarks proven unchanged from pre-B execution). It protects against accidental KPI drift, not semantic errors that were already in baseline numbers.
4. **Unit test coverage is partial by design.** 26 pytest tests pass, covering DQ helper logic, SCD2 versioning/queries/validation, and `run_all.py` orchestration/safeguards/parity skip handling. They do **not** provide unit-test or end-to-end coverage of all 16 pipeline scripts, all 48 SQL queries per phase, or Excel formula recalculation (Excel COM recalculation requires Windows Excel). Test coverage percentage is **not measured and not claimed**.
5. **CI not yet run remotely.** `.github/workflows/ci.yml` is committed to the worktree (uncommitted/unpushed) and has not executed on GitHub Actions. CI intentionally avoids SQL Server and Power BI Desktop, so those remain unverified in CI.

## 4. SCD Type 2 scope

- SCD Type 2 exists **only** in the isolated Phase 5 demo (`phase-5-financial-modelling/scd2/` and `sql/06_scd2_contract_terms.sql`, `scd2_demo` schema). The core Meridian `dbo` pipeline, Phase 3 education model, and Phases 1–16 production-shaped star schemas do **not** implement SCD Type 2.
- SCD2 Python loader assumes changes arrive in non-decreasing effective-date order for an existing version (out-of-order changes raise `ValueError`) and uses inclusive end dates (`ValidTo = next_ValidFrom - 1 day`).

## 5. Production readiness & security

- **No production deployment exists (`NOT DEPLOYED`).** No Docker packaging, CI/CD deployment target, production database, FastAPI/Django service, authentication/authorisation, RBAC, secrets vault, audit-log persistence to SIEM, error-monitoring alerting, backup/restore procedure or scheduled refresh orchestration is deployed.
- **Local file paths & trust model:** Pipelines read/write local CSV/Excel files using relative project paths (Phase 1 now supports `RETAILPRO_DATA_DIR` and validates SHA-256 checksums). `sqlcmd` is invoked via `subprocess` with argument lists (no shell=True). No credentials/secrets are committed (`SQLSERVER` and `SQLCMD` are non-secret environment settings; SQL parity uses Windows integrated auth `-E`).

## 6. Repository hygiene

- The worktree contains pre-existing uncommitted user modifications and untracked files (dashboard HTML, PDFs, `index.html`, `assets/`, etc.) from before this programme; no git commit, branch switch or reset was performed.
- `INSTRUCTION.md` and `INSTURCTION.md` (typo duplicate noted in `F-011`) were both left untouched to avoid deleting user files without approval.
- `ROADMAP.html` / `ROADMAP.pdf` and `index.html` were **not** regenerated after the `README.md` / `ROADMAP.md` markdown edits (avoiding bulk rendering changes on top of user's uncommitted HTML/PDF edits). Therefore static HTML/PDF roadmap copies do not yet display the newly added markdown clarifications.
