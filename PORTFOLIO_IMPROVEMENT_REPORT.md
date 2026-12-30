# Portfolio Improvement Report

This report summarises the implementation work performed under `GapsPrompts` (Prompts A–E) on the 16-project portfolio, with evidence and verification status. For the independent final review, see `FINAL_TECHNICAL_AUDIT_REPORT.md` (Prompt F).

## What was already present (baseline, Prompt A)

- 16 completed, documented projects spanning SQL, Python/pandas, Excel, Power BI build assets, FP&A and cross-industry 48-step audits. All synthetic/simulated disclaimers were already in place.
- Recorded validation evidence: Phase 1 `sql_python_parity.csv` (48/48 PASS), Phase 5 `sql_kpi_parity.csv` (36/36 PASS) plus `03_post_etl_audit.sql` (16 SQL blocks), Phase 5 `DAX_LIBRARY.md` (36 expected values) and `0 Excel error cells` claim, Phases 6–16 `dq_issues=0` in `summary.json`.
- Strong pre-existing uncommitted user edits in the worktree (16-project README/ROADMAP/hub updates), preserved without commit or reset.

## Key weaknesses found in baseline

1. **Phase 1 external data dependency:** hardcoded read from `../RetailPro_Project1_Dataset/` outside the repo (`F-001`, `F-010`).
2. **Zero automated unit tests:** `pytest` collected 0 tests; no `tests/` folder (`F-006`).
3. **No master runner or CI:** no `run_all.py`, no `.github/workflows` (`F-005`).
4. **Fragmented DQ evidence:** `dq_issues` fields had no unified per-check log with expected/actual/violations/status/timestamp; Phase 7 `dq_issues=0` sat next to non-zero AR/AP GL reconciliation variances without explanation (`F-003`, `F-004`, `F-009`).
5. **Machine-specific SQL parity assumptions:** `check_sql_parity.py` resolved `sqlcmd` at import time (crashing on import if missing) and defaulted server to `SOLUTION` (`F-002`, `F-014`).
6. **No SCD Type 2 implementation:** no surrogate keys, `ValidFrom`/`ValidTo`/`IsCurrent` anywhere (`F-013`).
7. **Ambiguous `Tested` labels:** mixed parity, DQ and test concepts (`F-009`).
8. **Power BI boundary already documented (not a regression):** Phases 3 and 5 have DAX libraries, build guides, themes, star-schema CSVs and mockups/HTML demos, but no `.pbix` (`F-007`, `F-008` — kept honestly documented).

## What was corrected or added (with verification evidence)

| Area | Change | Evidence & status |
|---|---|---|
| Phase 1 reproducibility | Packaged the 6 permitted synthetic CSVs in `phase-1-sql-retail/data/raw/` + `SHA256SUMS.txt`; `retailpro_pipeline.py` resolves `RETAILPRO_DATA_DIR` -> packaged `data/raw` -> legacy fallback and verifies SHA-256 before loading | `VERIFIED`: ran from `phase-1-sql-retail/` (`Done. Results: 48`); `summary.json` and KPI CSVs identical to pre-run baseline; `git diff` on tracked Phase 1 outputs empty. |
| DQ assertion framework | `scripts/dq_framework.py` + `scripts/build_dq_logs.py` produce per-phase `dq_audit_log.csv` (all 16 phases) + consolidated CSV and report (`outputs/`) | `VERIFIED` for Python execution: **293 checks** (288 PASS, 0 FAIL, 5 WARN, 0 SKIP), 0 duplicate check IDs. Live T-SQL parity `UNVERIFIED`. |
| SQL audit mapping & lifecycle | All 16 Phase 5 `03_post_etl_audit.sql` blocks represented as Python checks on star-schema CSVs (`[SQL-AUDIT CSV EQUIV]`); raw-source vs curated-warehouse distinction documented; Phase 7 `dq_issues` scope and AR/AP variances explained and reported as `WARN` | `VERIFIED` documentation and CSV execution. |
| SQL parity runner safety | `check_sql_parity.py` lazy `sqlcmd` lookup, `localhost` default (`SQLSERVER`/`SQLCMD`/`SQLSERVER_DATABASE` env configurable), exit `3` with `UNVERIFIED` status on unavailable tooling/server without overwriting `sql_python_parity.csv` | `VERIFIED` for missing-executable path (exit 3, SHA-256 unchanged). Live server path `UNVERIFIED`. |
| SCD Type 2 demo | Isolated Phase 5 contract scope SCD2 demo (`scd2/`, `sql/06_scd2_contract_terms.sql`) with `ContractID`/`ContractSK`/`ValidFrom`/`ValidTo`/`IsCurrent`, reproducible data, current & historical queries, Mermaid diagram, Power BI guidance | Python demo `VERIFIED` (`scd2_validation.json` all zero overlaps/multiple-currents, 7 pytest tests pass). T-SQL script `UNVERIFIED` (SQL Server not run). |
| Master runner | `run_all.py` (`--list`, `--phase`, `--all`, `--dry-run`, dependency checks, benchmark snapshot comparison via `qa/baseline_benchmarks.json`, DQ + parity CSV checks, pytest, JSON/TXT summary, execution log) | `VERIFIED` locally: `--list`, `--all --dry-run`, `--phase 6`, and real pipeline run `--phase 1 --run-pipelines --allow-overwrite` all executed with expected exit codes. |
| Automated tests | 26 pytest tests in `tests/` (DQ edge cases, SCD2 rules, runner safeguards/exit codes, SQL parity non-overwrite protection) | `VERIFIED`: `26 passed`. Coverage % not measured/claimed. |
| CI | `.github/workflows/ci.yml` running pytest, runner dry-run/checks-only, and SCD2 demo without commercial tools | Workflow configured (`PARTIALLY VERIFIED` — local commands it runs were verified, but **not executed on GitHub Actions**). |
| Documentation | Root `README.md`, `ROADMAP.md`, `phase-7-finance/README.md` clarify Tested vs DQ vs unit tests, `dq_issues` scope vs GL recon variances, NGN/USD convention, phase vs milestone vs release order, published vs deployed, and runner usage; master spec saved as `MASTER_IMPLEMENTATION_PROMPT.md` | `VERIFIED` by file inspection; non-ASCII encoding verified clean (`README.md` mojibake from an earlier shell edit fully repaired). |

## What remains unverified or not implemented

- Live SQL Server execution / re-parity across SQL scripts (`UNVERIFIED`).
- Power BI Desktop `.pbix` authoring, DAX validation and Power BI Service deployment (`NOT DEPLOYED` / `UNVERIFIED` interactive behaviour).
- Remote GitHub Actions workflow execution (`NOT EXECUTED`).
- Production deployment, authentication, API layer, containerisation and monitoring (`NOT IMPLEMENTED` / `NOT DEPLOYED`).
- Predictive machine-learning models (`NOT IMPLEMENTED` — portfolio is descriptive/diagnostic and FP&A forecast oriented; see independent review recommendations).

See `KNOWN_LIMITATIONS.md` and `IMPLEMENTATION_CHANGELOG.md` for the complete file-by-file record.
