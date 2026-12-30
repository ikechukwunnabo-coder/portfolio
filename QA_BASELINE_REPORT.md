# QA Baseline Report (Prompt A)

## Automated Test Baseline
- Pytest: `python -m pytest -q` (2026-12-29, Python 3.14.8) => **no tests ran in 3.35s** (0 collected). Status: **NOT IMPLEMENTED**.
- CI: no `.github/workflows` present. Status: **NOT IMPLEMENTED**.
- Master runner: `run_all.py` / `run_all.ps1` absent. Status: **NOT IMPLEMENTED**.

## Existing Validation Evidence (artifact-based)
| Phase | Evidence | Result | Status |
|---|---|---|---|
| 1 | `phase-1-sql-retail/outputs/validation/sql_python_parity.csv` (48 rows) + SQL parity exports (48 CSVs) | 48/48 PASS recorded | PARTIALLY VERIFIED (artifact present; not re-executed in this audit) |
| 2 | `phase-2-excel-hospitality/excel/summary.json`, workbook/report outputs | Build summary present; Excel "0 errors" claim not live-validated | PARTIALLY VERIFIED |
| 3 | `phase-3-powerbi-training/powerbi/summary.json`, DAX/build assets | Assets present; no PBIX/interactive validation | PARTIALLY VERIFIED |
| 4 | static docs/case studies | deliverables present | VERIFIED (static) |
| 5 | `outputs/validation/sql_kpi_parity.csv` (36 PASS), `outputs/summary.json`, Excel model | KPI parity artifact present | PARTIALLY VERIFIED |
| 6 | `outputs/summary.json` (`dq_issues:0`), 58 result CSVs, charts | DQ count reported, no assertion log | PARTIALLY VERIFIED |
| 7 | `outputs/summary.json` (`dq_issues:0` but recon diffs present), 48 result CSVs incl DQ/recon | inconsistent signals; needs DQ framework | REQUIRES CORRECTION (ambiguity) |
| 8-16 | `outputs/summary.json` (`dq_issues:0`), 48 result CSVs, charts | DQ count reported, no assertion log | PARTIALLY VERIFIED |

## Reproducibility Baseline
- Phase 1 blocked by external dependency: `../RetailPro_Project1_Dataset/` (raw CSVs exist in sibling workspace folder; not packaged in repo). 
- SQL execution parity for Phase 1 depends on local SQL Server + sqlcmd + machine-specific default server name.
- No checksums for raw source datasets.

## Baseline Risk Summary
- Highest QA gap: no executable automated tests/CI and no standardized DQ assertion logs.
- Highest reproducibility gap: Phase 1 external dataset dependency.
- Highest evidence ambiguity: "DQ 0" vs recon diffs (Phase 7) and "Tested" wording.
