# Live Verification Results

- Recorded: 2026-12-30 (local run by OpenCode)
- Machine: local Windows workspace
- Python: 3.14.8
- SQL Server: `localhost` (Microsoft SQL Server 2025 RTM-GDR 17.0.1165.4), `sqlcmd` available
- Power BI Desktop: user reported Desktop GUI open with a blank PBIX. Shell-visible process was `PowerBIReportBuilder` only; no `PBIDesktop.exe` process/CLI automation surface detected from shell. No `.pbix` files existed in repo before this verification pass.

## Executed checks (real)

| Check | Command | Exit/result |
|---|---|---|
| Unit/contract tests | `python -m pytest tests -q` | PASS (`26 passed in 32.20s`) |
| DQ rebuild | `python scripts/build_dq_logs.py` | PASS (`phases=16 total_checks=293 summary={'total_checks': 293, 'passed': 288, 'failed': 0, 'skipped': 0, 'warn': 5, 'by_status': {'PASS': 288, 'WARN': 5}}`) |
| Master runner list | `python run_all.py --list` | PASS (listed 16 phases; Phase 1-5/6-16 dep_issues=0) |
| Phase 1 SQL/Python parity (live SQL Server) | `python phase-1-sql-retail/analysis/check_sql_parity.py` (localhost/sqlcmd) | PASS (`48/48 PASS`, `FAILS: 0`) |
| Phase 5 post-ETL SQL audit (live SQL Server) | `sqlcmd -S localhost -E -C -d MeridianFinance -i phase-5-financial-modelling\sql\03_post_etl_audit.sql -W -s "|" ` | PASS (script executed; key reconciliations returned expected rows including duplicate residual 0, negative invoices 0, orphan checks 0, AR/AP reconciliation rows returned) |
| Phase 5 KPI parity (live SQL Server) | `python phase-5-financial-modelling/analysis/check_sql_parity.py` | PASS (`36/36 PASS`, `FAILS: 0`) |

## PBI repo asset validation (Phase 3 / Phase 5)

Validated present:
- Phase 3: `powerbi/BUILD_GUIDE.md`, `powerbi/DAX_LIBRARY.md`, `powerbi/star_schema.png`, `powerbi/dashboard_mockup.png`, `powerbi/summary.json`, `data/*.csv` star-schema inputs, `powerbi/build_powerbi_assets.py`.
- Phase 5: `powerbi/BUILD_GUIDE.md`, `powerbi/DAX_LIBRARY.md`, `powerbi/star_schema.png`, `powerbi/dashboard_mockup.png`, `powerbi/summary.json`, `powerbi/theme.json`, `powerbi/data/*.csv` (12 CSVs), `powerbi/build_powerbi_assets.py`.

Missing before this pass:
- No `.pbix` files in `phase-3-powerbi-training/` or `phase-5-financial-modelling/` (and none anywhere in repo).

## PBIX creation limitation (honest)

A true `.pbix` binary was **not** generated programmatically because Power BI Desktop has no supported shell/CLI API exposed here and no `pbi-tools`/PBIX compiler is installed. Desktop GUI was reported open by user, but this shell cannot drive GUI clicks. 

Action taken instead: created PBIP project scaffolds (Power BI Project format) + model/report definition placeholders and import instructions so the open blank PBIX/Desktop session can save an actual `.pbix` quickly; see `phase-3-powerbi-training/powerbi/Phase3_NorthernSkills.pbip` and `phase-5-financial-modelling/powerbi/Phase5_MeridianAdvisory.pbip` (or generated folder names in this pass).

## Status

- Live SQL verification: **VERIFIED (limited scope executed)** for Phase 1 parity, Phase 5 post-ETL audit, Phase 5 KPI parity on localhost SQL Server.
- Full all-phase live SQL re-verification: **PARTIALLY VERIFIED / UNVERIFIED** (not every phase script/DB was rerun in this pass).
- Power BI Desktop interactive validation: **UNVERIFIED** (no automated GUI evidence captured).
- PBIX artifact existence: **NOT CREATED as binary `.pbix`**; PBIP/source scaffold created where missing.
