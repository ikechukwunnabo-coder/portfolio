# FINAL_TECHNICAL_AUDIT_REPORT.md

**Date:** 2026-12-29  
**Reviewer:** Independent Senior Data Engineering & BI reviewer (Prompt F)  
**Repository:** `portfolio/` (HEAD `737c552c41348dbcc082da74c1c750a24bf9faf5`, branch `main`, single commit `Add 16-phase data analytics portfolio (phases 1-5 + 6-16)`)  
**Worktree state:** dirty/uncommitted pre-existing changes preserved; **99 modified**, **41 untracked** entries (`git status --short`). No commits, no checkout/reset/stash/revert, no user files deleted, `GAP_REGISTER.csv` not edited.

## Scope and evidence boundary
- Reviewed Prompt A–F, `MasterPrompts.md` / `MASTER_IMPLEMENTATION_PROMPT.md` (SHA256 identical), baseline docs (`GAP_REGISTER.csv`, `REMEDIATION_BACKLOG.md`, `TECHNICAL_AUDIT_REPORT.md`, `QA_BASELINE_REPORT.md`, `IMPLEMENTATION_CHANGELOG.md`, `KNOWN_LIMITATIONS.md`, `PORTFOLIO_IMPROVEMENT_REPORT.md`, `PROJECT_INVENTORY.csv`), code/tests/SQL/CI/README/summary/DQ outputs.
- Executed local checks/tests/runner; regenerated DQ logs; executed live SQL Server read-only parity/audit/step comparisons for Phases 1,5,6–9; executed SCD2 SQL only in isolated temp DBs (created/dropped).
- Did **not** run: Power BI Desktop/Service, Excel Desktop COM recalculation, remote GitHub CI, Phase 10–16 live DB SQL (DBs absent), SCD2 against real `MeridianFinance`, any destructive SQL/DDL against user DBs.

## Baseline comparison summary
- Baseline audit (`TECHNICAL_AUDIT_REPORT.md`) reported 26 pytest pass but only 45% coverage, major gaps in Phase 1 reproducibility, DQ formalization, SCD2 demo, CI, and master runner safety.
- Current state confirms real implementation artifacts exist for runner/tests/DQ/SCD2/CI/Phase 1 packaging+parity, but several claims are only partially evidenced or contain reproducibility/SQL correctness defects (see F-001..F-014 and defects).
- Benchmarks preserved on observed runs: 647-file pre-run hash snapshot showed `changed=0, missing=0` after review-side allowed runs; tracked parity/summary files unchanged; Phase 1/2/3/5 headline KPIs match recorded summary values.

## F-001..F-014 verification

| ID | Baseline priority | Final status | Evidence |
|---|---|---|---|
| F-001 | P1 | PARTIALLY VERIFIED / REQUIRES CORRECTION | `phase-1-sql-retail/data/raw/` contains 6 CSVs + `SHA256SUMS.txt` and hashes match; packaged files are byte-identical to external `../RetailPro_Project1_Dataset`. But `analysis/retailpro_pipeline.py:31-35` sets `PACKAGED_SRC = ROOT / "data" / "raw"` (resolves to portfolio-root `data/raw`, wrong) while README states packaged default is `phase-1-sql-retail/data/raw/`. Cleanroom (no sibling, no env) fails `FileNotFoundError` (exit 9). With `RETAILPRO_DATA_DIR=<packaged data/raw>` cleanroom passes (exit 0) and outputs are byte-identical to repo (48/48 CSVs, summary dict-equal). `resolve_source_dir()` only checks hashes when `SHA256SUMS.txt` exists (`:108-127`). |
| F-002 | P1 | VERIFIED (recorded + live) | `analysis/check_sql_parity.py` hardened (`find_sqlcmd()` lazy, `SQLCMD` env, `SQLSERVER` default `localhost`, `SQLSERVER_DATABASE` default `RetailProAnalytics`, missing-sqlcmd skip path). Skip test with missing SQLCMD returned exit 3 and preserved tracked `sql_python_parity.csv` (SHA256 unchanged). Live rerun in temp output dir: exit 0, **48/48 PASS**. |
| F-003 | P1 | PARTIALLY VERIFIED | `scripts/dq_framework.py` + `scripts/build_dq_logs.py` + per-phase `outputs/dq_audit_log.csv` + consolidated CSV/MD exist; 293 checks (288 PASS/0 FAIL/5 WARN/0 SKIP), 16/16 files, exact schema, 0 duplicate check_ids, 0 empty fields, 0 PASS-with-violation / 0 FAIL-with-zero. But 3 P5 WARNs are hardcoded `status='WARN', violation_count=0` (`build_dq_logs.py:70-72,143`), `check_domain` counts distinct bad values and silently skips missing columns (`:51-55`), P1 hash check is existence-only, and SQL blocks are CSV/reporting equivalents not T-SQL assertions. |
| F-004 | P1 | PARTIALLY VERIFIED | `run_all.py` exists with `--list/--phase/--all/--dry-run`, dep checks, logging, summary JSON/TXT, tests, output validation. Verified exits: list 0, dry-run 0, no-mode 2, invalid phase 2, overwrite safeguard blocks (exit 0 checks-only). Defects: missing dependency -> `status=SKIPPED` but `overall_success=True`/exit 0 (`run_all.py:206-211,317-318,355`); missing `dq_audit_log.csv` -> `dq_status=SKIPPED` but can still be `SUCCESS_CHECKS_ONLY` (`:230-233,296-299`); `overall_success` can be true with checks-only/no pipeline execution (`:317,329-330`). |
| F-005 | P1 | PARTIALLY VERIFIED | Python SCD2 demo verified (`scd2/scd2.py`, `scd2/demo_scd2.py`, `sql/06_scd2_contract_terms.sql`, README). Pytests pass for historical retrieval, boundaries, no-overlap/unique-current, close-old-row, out-of-order reject. Live T-SQL in isolated temp DB: default sqlcmd fails `Msg 1934` QUOTED_IDENTIFIER on filtered index (`06_scd2_contract_terms.sql:42-48`); with `sqlcmd -I` passes and enforces uniqueness (`Msg 2601` on duplicate current). SQL header comment says `dbo_scd2_demo` but actual schema is `scd2_demo` (`:4`). Demo is isolated (not core MeridianFinance DWH). |
| F-006 | P1 | VERIFIED (local) / NOT DEPLOYED (remote) | `pytest tests -q` -> 26 passed, exit 0. Coverage measured for selected modules only (TOTAL 55%: `scd2.py` 93%, `run_all.py` 79%, `build_dq_logs.py` 15%, `dq_framework.py` 100%). `ruff` not installed (exit 1) so lint unverified. |
| F-007 | P1 | PARTIALLY VERIFIED | `.github/workflows/ci.yml` exists (ubuntu-latest, Python 3.12, pip install unpinned deps, `pytest -q`, `run_all.py --all --dry-run`, `run_all.py --all`, `demo_scd2.py`; `permissions: contents: read`). Local equivalent commands pass. Workflow/file set is untracked and no remote GitHub Actions run observed -> **NOT DEPLOYED**. CI does not install from `requirements.txt` and has no ruff/coverage/SQL Server job. |
| F-008 | P2 | PARTIALLY VERIFIED / REQUIRES CORRECTION | Phase 5 Python KPI parity script exists and live-ran 36/36 PASS in temp dir; recorded `sql_kpi_parity.csv` unchanged. But `phase-5-financial-modelling/analysis/check_sql_parity.py` is not hardened (`SERVER` default `SOLUTION`, DB hardcoded, `find_sqlcmd()` called at import, unhandled `RuntimeError`; not called by `run_all.py`). Tolerance `0.0100001` is applied to fractional margin ratios (1 percentage point) vs prompt’s 0.01 pp margin wording. `sql/03_post_etl_audit.sql` is pure reporting SELECTs (exit 0, values match) with no THROW/RAISERROR assertions. |
| F-009 | P2 | PARTIALLY VERIFIED | Phase 3 has star-schema CSVs, DAX library, build guide, theme, mockup PNG, dashboard assets. Phase 5 has star-schema CSVs, DAX library, build guide, theme, mockup PNG, Excel model with 1497 formula cells. No `.pbix/.pbit` present; interactive visual/DAX/filter behavior and Power BI Service not evidenced (`UNVERIFIED/NOT DEPLOYED`). |
| F-010 | P2 | VERIFIED (static) | Openpyxl static validation opened 14 workbooks, 0 error-literal cells found; Phase 5 model contains 1497 formula cells. No Excel Desktop/COM recalculation run (`UNVERIFIED` for live recalc). |
| F-011 | P2 | PARTIALLY VERIFIED | Phases 1–3/5/6–16 have `docs/data_dictionary.md` (and related model docs). Quality is uneven and some SQL/data-model artifacts drift from Python outputs (notably Phases 6/7/9 SQL defects; Phase 6 orphan CSVs/dashboard refs). |
| F-012 | P3 | PARTIALLY VERIFIED | Tests exist (26) and pass. Coverage/tooling is narrow (55% on selected 4 files; no pipeline coverage; ruff missing). DQ framework covers common checks but has WARN/violation semantics and silent-skip/domain-count caveats. |
| F-013 | P3 | PARTIALLY VERIFIED | `README.md`/`ROADMAP.md` contain “Simulated / Demonstration” status language and QA commands. However stale artifacts remain (`ROADMAP.html`/`ROADMAP.pdf` older than `ROADMAP.md`; root README contains non-ASCII arrow/bullet glyphs and minor encoding/display artifacts in places) and some claims overstate readiness where live SQL/Power BI/production are not evidenced. |
| F-014 | P3 | VERIFIED (docs) / NOT DEPLOYED | `KNOWN_LIMITATIONS.md` and `IMPLEMENTATION_CHANGELOG.md` exist. KNOWN_LIMITATIONS is now partially stale versus this reviewer’s live SQL runs (SQL Server was reachable and Phase 1/5/6–9 live checks were executed). |

## 1. Verified strengths
- Local Python toolchain runs: `pytest tests -q` = **26 passed** (exit 0); `run_all.py --list/--all --dry-run` exit 0; invalid invocations exit 2.
- DQ framework is real and reproducible: `build_dq_logs.py` exit 0 produced 293 checks (288 PASS / 0 FAIL / 5 WARN / 0 SKIP), 16 per-phase logs + consolidated CSV/MD, schema/PK/empty-field/duplicate-check-id rules all satisfied.
- Phase 1 packaged raw data exists and matches checksums; cleanroom run succeeds when `RETAILPRO_DATA_DIR` points to `phase-1-sql-retail/data/raw` (48/48 result CSVs byte-identical, summary dict-equal).
- Live SQL Server is available on this machine and used for evidence: P1 parity 48/48 PASS, P5 parity 36/36 PASS, P5 post-ETL audit SQL exit 0 with matching counts/variance/DSO/AR.
- Phase 6–9 local DB data identity is exact vs CSVs (36/36 tables row-count + non-bit numeric-column sums match).
- Phase 8 SQL is the strongest of P6–9: 42 exact step matches, 4 month-start label-only diffs, 1 minor rounding diff (0.01), 1 extra-column-only diff.
- SCD2 Python logic is correct for the demonstrated scenario (historical retrieval, boundaries, no-overlap, unique current, old row closed) and pytest covers it.
- No tracked KPI/summary/parity drift detected against pre-run 647-file hash snapshot (`changed=0`). Root/ROADMAP/index + 16 phase READMEs contain synthetic/fictional/simulated disclaimers (19/19).

## 2. Remaining technical gaps
- **Phase 1 reproducibility bug (blocking):** `retailpro_pipeline.py:31-35` resolves packaged data to portfolio-root `data/raw` (wrong) not `phase-1-sql-retail/data/raw`; cleanroom fails without env var/sibling. README `:77-79` claims packaged default works.
- **Runner safety defects:** missing dependency is SKIPPED but overall exit 0 / `overall_success=True` (`run_all.py:206-211,317-318`); missing DQ log is SKIPPED and can still yield `SUCCESS_CHECKS_ONLY` overall success (`:230-233,296-299`).
- **SCD2 T-SQL deployment defect:** `06_scd2_contract_terms.sql:42-48` filtered unique index requires `QUOTED_IDENTIFIER ON`; default `sqlcmd` run fails `Msg 1934` and leaves partial empty tables. Header comment (`:4`) names `dbo_scd2_demo` but actual schema is `scd2_demo`.
- **Phase 6 SQL:** missing Steps 15–24 in T-SQL though `01_kpi_and_trends.sql` header claims 1–24; Steps 1–14 misnumbered/misaligned to Python `results_index`; `analysis_views.sql` is Q1–Q6 only but overlaps/stale with 10 orphan `q*.csv` files; `build_dashboard.py` hardcodes 9 orphan CSVs (all absent from current `results_index`); Step 48 has reconciliation `Variance=0.60` due to `decimal(38,2)` per-row rounding (`AllocPropertyExpense` decimal(38,6) rounded per row before SUM).
- **Phase 7 SQL:** `GETDATE()` aging (10/12/31/32) makes results non-deterministic vs Python fixed as-of dates; daily `d.FullDate` joined to monthly budget `PeriodStart` (16/17/18/39) undercounts actuals; `SharePct` denominator mismatch (40/41); MonthStart labels use `MIN(d.FullDate)` from fact rows.
- **Phase 8 SQL:** mostly aligned; residual `MIN(d.FullDate)` month-start label drift (5/6/17/33) and Step 9 `AvgDailyBOE` 0.01 rounding difference.
- **Phase 9 SQL:** 6 steps fail `Msg 8117` (`SUM(bit)` on `StockoutFlag`) in 01/02; Step 30 Cartesian join `ON dp.DepartmentID=dp.DepartmentID` (`02:61`); Step 7 uses admission-day count as `DaysInMonth` (overstates utilization); Step 19 `AVG(int)` truncation; Step 24 integer division + `NULLIF(ClosingStock,0)` excludes zeros.
- **Phases 10–16 live SQL unverified:** P10/P11 referenced DBs missing; P12–P16 SQL files have no `USE` statement and only header DB names. No `CREATE TABLE` DDL in P6–9 SQL; local execution depends on pre-existing externally loaded DBs.
- **DQ semantics:** P5 RAW/SQL-12 WARN rows hardcoded with `violation_count=0` (`build_dq_logs.py:70-72,143`); `check_domain` counts distinct values and skips missing columns silently; P5 parity description still claims live rerun UNVERIFIED.
- **Phase 5 parity script not hardened/not in runner:** `phase-5-financial-modelling/analysis/check_sql_parity.py` has import-time SQLCMD resolution, hardcoded `SOLUTION`/`MeridianFinance`, unhandled RuntimeError, and 1 pp tolerance on fractional margins.

## 3. Testing evidence
- Pytest: `26 passed in 3.25s` (exit 0). Collected 26 tests: `test_dq_framework.py` (8), `test_run_all.py` (7), `test_scd2.py` (7 cases incl. parametrized).
- Coverage (selected modules only): `scd2.py` 93% (81/6), `run_all.py` 79% (226/48), `build_dq_logs.py` 15% (260/220), `dq_framework.py` 100% (39/0), TOTAL 55% (606/274). Not covered: pipeline `analysis/*pipeline.py`, `demo_scd2.py` under pytest, SQL parity scripts in-process.
- `ruff` unavailable (`python -m ruff --version` exit 1) — lint UNVERIFIED.
- Runner behavior tests observed: dry-run, no-mode/invalid-phase exit 2, overwrite safeguard, dependency skip, SQL parity missing-sqlcmd skip; also manual defect probes showed missing dep / missing DQ log do not fail overall.

## 4. Reproducibility
- Phase 1 packaged raw inputs + SHA256 checksums exist and match; however default resolver path is wrong (`retailpro_pipeline.py:31-35`) so cleanroom reproducibility requires `RETAILPRO_DATA_DIR` workaround. This contradicts README (`:77-79`).
- `run_all.py --all` (final) completed exit 0 with 26 tests passed; selected 16 phases, 0 pipeline runs executed (safeguard mode), DQ/parity/output checks reported.
- DQ logs were regenerated deterministically (293 checks). Pre-run hash snapshot: no KPI/summary/parity drift (`changed=0, missing=0`).
- SQL reproducibility is partial: P1/P5 parity rerunnable locally (SQL Server present). P6–P9 depend on pre-existing local DBs with exact CSV-loaded data; P10–P16 cannot be reproduced live in this environment (DBs absent / no USE).

## 5. Data modelling
- Star-schema/dimensional outputs exist across phases (summary/results/DQ logs; P3/P5 star-schema CSVs). Phase 5 SCD2 demo models `ContractSK/ContractID/ValidFrom/ValidTo/IsCurrent` and closes old rows; scope is demo schema only (`scd2_demo`), not core DWH.
- Data identity for P6–P9 SQL DB tables matches CSVs exactly (36/36 tables). Semantic model/query alignment is imperfect: P6/P7/P9 SQL contain numbering/logic/type defects; P6 orphan CSVs and stale dashboard builder references indicate model/output drift.
- `06_scd2_contract_terms.sql` enforces current-row uniqueness only when QUOTED_IDENTIFIER is ON; default execution fails.

## 6. Power BI evidence
- **No `.pbix/.pbit` files** in repository (`UNVERIFIED` for interactive model).
- P3 assets: `powerbi/build_powerbi_assets.py`, `BUILD_GUIDE.md`, `DAX_LIBRARY.md`, `dashboard_mockup.png`, star-schema CSVs/summary. P5 assets: same plus `theme.json`, Excel model (`Financial_Model.xlsx`, 1497 formula cells).
- DAX/visual/filter behavior and Power BI Service deployment not executed (`NOT DEPLOYED`).

## 7. Automation
- `run_all.py` provides list/phase/all/dry-run/dependency checks/logging/test execution/output validation/QA summary. Exit codes correct for no-mode/invalid-phase (2) and normal completion (0/1 by `overall_ok`).
- Defects: missing required dependency does not fail run (`overall_success=True`, exit 0); missing DQ log is only SKIPPED; checks-only mode can report overall success without pipeline execution (`all_pipelines_executed_successfully=False` but `overall_success=True`).
- CI workflow exists (`.github/workflows/ci.yml`) with pytest + dry-run + run_all + SCD2 demo, but is untracked/unpushed and not observed in remote CI; dependency install is unpinned and not `requirements.txt`-based.

## 8. Security
- No secrets/API keys/password tokens found by targeted scan in `run_all.py`, `scripts/build_dq_logs.py`, `scripts/dq_framework.py`, `.github/workflows/ci.yml`. No hardcoded absolute user-data paths in those scripts (SQL parity scripts contain default server names/paths by design).
- `.gitignore` is minimal (`__pycache__/`, `*.pyc`) and does not ignore common secret/env artifacts; acceptable for this synthetic portfolio but weak as a control.
- SQL scripts are read-only (`01/02/analysis_views` have no DDL/DML writes outside comments); SCD2 DDL/DML was run only in isolated temp DBs by reviewer.

## 9. Production readiness
- **NOT production-ready.** Evidence supports a local/demo analytics portfolio with reproducible checks, not production deployment.
- Blocking/major gaps: Phase 1 packaged-path bug; runner false-green on missing deps/DQ; SCD2 SQL QUOTED_IDENTIFIER failure on default execution; P6/P7/P9 SQL correctness defects; P10–P16 no local DB/USE/schema reproducibility; no `.pbix`/Service deployment; no CI remote evidence; no monitoring/IAM/secret management/runbooks; lint/tooling incomplete.
- Stage 10/11 repo artifacts named production-readiness/predictive-analytics proposal were **not found** by filename scan (`stage_candidates=[]`).

## 10. Recommended next steps
- Fix `phase-1-sql-retail/analysis/retailpro_pipeline.py:31-35` to point `PACKAGED_SRC` to `PROJECT / 'data' / 'raw'` (or equivalent) and add/keep checksum enforcement when manifest exists; update README to match.
- Fix `run_all.py` so missing required dependencies and missing required DQ artifacts fail the affected phase/overall run (or emit explicit FAILED) unless intentionally waived by flag; keep dry-run label distinct from SKIPPED.
- Patch `06_scd2_contract_terms.sql` to include `SET QUOTED_IDENTIFIER ON; SET ANSI_NULLS ON;` before filtered index creation and correct header/schema comment; add deployment guardrails.
- Correct P6–P9 SQL defects (SUM(bit) casts, Step 30 join key, calendar-month denominators, deterministic aging as-of parameter, monthly budget join key, SharePct denominator, MonthStart labeling, P6 step numbering/missing 15–24/orphan outputs/dashboard refs, P6 decimal rounding reconciliation).
- Add Phase 10–16 reproducible SQL setup (USE/DDL/load) or clearly mark SQL as non-runnable without provided DB packages; do not claim live parity.
- Harden P5 parity script (lazy sqlcmd, env-configurable server/db, proper exit/skip codes), align tolerance to documented 0.01 pp rule for margin ratios, and integrate into runner/CI where environment supports it.
- Add real CI remote run evidence, pin/install from `requirements.txt`, add ruff/coverage gates, and publish/attach Power BI evidence only when Desktop/Service validation is actually performed.

## Defect register (evidence)
- `phase-1-sql-retail/analysis/retailpro_pipeline.py:31-35` wrong `PACKAGED_SRC` (`ROOT/'data'/'raw'`) causes cleanroom FileNotFoundError; contradicts `phase-1-sql-retail/README.md:77-79`.
- `run_all.py:206-211` missing-dependency path marks SKIPPED then `continue` (no failure); `:230-233` missing DQ log -> SKIPPED; `:287-299,317-330,355` can return overall_success True/exit 0 with checks-only/missing dep.
- `phase-5-financial-modelling/sql/06_scd2_contract_terms.sql:4` comment says `dbo_scd2_demo`; actual schema `scd2_demo`. `:42-48` filtered unique index fails default sqlcmd with `Msg 1934 QUOTED_IDENTIFIER` (exit 1, partial objects). With `-I` DDL passes and duplicate current insert gives `Msg 2601`.
- `scripts/build_dq_logs.py:70-72,143` hardcode P5-RAW-001/002/P5-SQL-12 as WARN with `violation_count=0` despite non-zero reported actuals (5 neg, 9 dups, variance 27,303,067.00). `:51-55` `check_domain` counts distinct unexpected values and skips missing columns silently.
- `phase-5-financial-modelling/analysis/check_sql_parity.py:19-21,24,39,90` hardcoded `SOLUTION`/`MeridianFinance`, import-time `find_sqlcmd()`, unhandled `RuntimeError`; tolerance `0.0100001` on fractional ratios = 1 pp.
- Phase 6: `sql/01_kpi_and_trends.sql:4` claims Steps 1–24 but file has Steps 1–14 only; Steps 15–24 missing in T-SQL; 1–14 misaligned to Python `results_index`; `sql/analysis_views.sql` Q1–Q6 only. 10 tracked orphan `q*.csv` in `outputs/results` not in `results_index`; `analysis/build_dashboard.py` references 9 of those orphans. Step 48 SQL variance 0.60 (`Decimal(38,2)` row-rounding) vs Python 0.0.
- Phase 7: `sql/01_kpi_and_trends.sql:4,14` MonthStart uses `MIN(d.FullDate)`; `:99-113,125-139` and 02:59-86 use `GETDATE()` aging; `:177,194,209` join `d.FullDate` to monthly budget `PeriodStart`; `02:156-158` SharePct denominator is all-customer total.
- Phase 9: `sql/01_kpi_and_trends.sql:42` DaysInMonth counts admission days; `:131` AVG(int) truncation; `:138,150,156` and `sql/02_advanced_analytics.sql:116,134,139,213` `SUM(i.StockoutFlag)` on bit -> `Msg 8117`; `:165` integer division + NULLIF excludes zeros; `02:61` self-join `dp.DepartmentID=dp.DepartmentID`; `02:101` MonthStart uses MIN(FullDate).
- Phase 8: residual MonthStart label drift (Steps 5/6/17/33) and Step 9 AvgDailyBOE rounding 0.01.
- Phases 10–16: missing local target DBs; P12–P16 SQL no `USE` statement. No P6–P16 SQL parity scripts. Stage 10/11 named proposal docs absent.

## Readiness by role (evidence-based)

| Role | Rating | Evidence | Blockers |
|---|---|---|---|
| Data Analyst | Demo-ready (entry/junior portfolio) | Reproducible KPI summaries, documented synthetic datasets, DQ logs, SQL/Python artifacts, dashboards/reports. | P1 cleanroom bug; some SQL result drift/defects; limited automated validation depth. |
| BI Analyst | Partially ready | Star schemas, DAX libraries, build guides, mockups, Excel/PBI-oriented assets. | No `.pbix`, no DAX execution evidence, no Power BI Service publish/refresh proof. |
| Reporting Analyst | Demo-ready | Consistent phase summaries/results, QA summary, report artifacts, disclaimers. | Stale `ROADMAP.html/pdf` vs `ROADMAP.md`; some narrative claims exceed verified runtime evidence. |
| FP&A Analyst | Partially ready | Phase 5 financial model has 1497 formula cells, KPI parity 36/36, audit SQL values match. | Parity script not hardened; margin tolerance loose (1 pp on ratios); no live Excel recalc; production controls absent. |
| Analytics Engineer | Not ready | Useful tests/runner/DQ/CI scaffolding and some SQL parity. | Runner false-green defects, SQL semantic bugs, missing DB reproducibility for P10–P16, no real CI run, low pipeline coverage, no deployment/IAM/monitoring. |

## Final verdict
**Conditionally demo-ready as a synthetic analytics portfolio; NOT production-ready and NOT fully audit-green.** The repository contains real, runnable local evidence (26 passing tests, 293 DQ checks, live P1/P5 SQL parity, P6–P9 data identity) but also confirmed reproducibility/runner/SQL correctness defects that must be fixed before claiming production-grade engineering maturity.

