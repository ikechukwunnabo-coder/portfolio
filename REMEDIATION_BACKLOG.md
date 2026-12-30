# Prioritised Remediation Backlog (Prompt A)

## Priority 0 - Safety / Baseline (done in audit stage)
| ID | Action | Depends on | Acceptance criteria | Status |
|---|---|---|---|---|
| P0-1 | Baseline inventory + evidence audit (no code changes) | none | Inventory/gap/QA/audit reports created with file-path evidence | VERIFIED (this audit) |
| P0-2 | Preserve dirty worktree; no destructive edits | P0-1 | No user files overwritten/deleted; changes limited to audit/new deliverables | VERIFIED |

## Priority 1 - Reproducibility (Prompt B)
| ID | Action | Depends on | Acceptance criteria |
|---|---|---|---|
| P1-1 | Resolve Phase 1 external dataset dependency (`../RetailPro_Project1_Dataset/`) | P0-1 | Pipeline runs from documented path without external missing folder |
| P1-2 | Package required CSVs in-repo if redistribution permitted; add SHA256SUMS.txt | P1-1, license/provenance check | `phase-1-sql-retail/data/raw/` (or documented dir) contains required 6 CSVs + checksums; loader validates |
| P1-3 | If not redistributable, add documented synthetic generator preserving schema | P1-1 | Generator creates schema-compatible inputs; README states synthetic alternative |
| P1-4 | Update Phase 1 path refs/README and test run | P1-2/3 | Successful run log/output; benchmarks unchanged or diffs explicitly reported |

## Priority 2 - DQ Assertion Framework (Prompt C)
| ID | Action | Depends on | Acceptance criteria |
|---|---|---|---|
| P2-1 | Build reusable DQ assertion utility/output schema (`dq_audit_log.csv`) | P0-1 | Log includes check_id/project/check_name/description/expected/actual/violation_count/status/timestamp |
| P2-2 | Implement/emit real checks for Phases 6-16 (keys, orphans, nulls, dates, numerics, domain) | P2-1 | Each phase has executed checks; no invented pass rows; failures/skips explicit |
| P2-3 | Add Phase 5 post-ETL audit export to same format | P2-1 | Phase 5 audit checks represented in dq_audit_log.csv |
| P2-4 | Explain/resolve Phase 7 recon-diff vs dq_issues=0 ambiguity | P2-2 | Summary/docs consistent; recon checks classified PASS/FAIL/WARN with evidence |
| P2-5 | Consolidated DQ report | P2-2..P2-4 | Consolidated report lists implemented/executed/passed/failed/skipped per phase |

## Priority 3 - SCD Type 2 Demo (Prompt D)
| ID | Action | Depends on | Acceptance criteria |
|---|---|---|---|
| P3-1 | Select dimension (prefer Phase 5 contract scope/rate change) and design SCD2 fields | P0-1 | Business key, surrogate key, ValidFrom, ValidTo, IsCurrent documented |
| P3-2 | Implement SQL demo + reproducible test dataset (initial + change) | P3-1 | Old row closed, new row current; historical/current queries return correct rows |
| P3-3 | Add automated tests (historical retrieval, no overlap, single current) | P3-2 | Tests pass; evidence captured |
| P3-4 | Update docs/model diagram | P3-2 | README/docs clearly label SCD2 as demo scope only |

## Priority 4 - Master Execution Framework (Prompt E)
| ID | Action | Depends on | Acceptance criteria |
|---|---|---|---|
| P4-1 | Create `run_all.py` with list/phase/all/dry-run/logging/dep checks | P1,P2 | CLI modes work; no unsafe overwrite; clear exit codes |
| P4-2 | Emit `QA_SUMMARY.txt/json` and `EXECUTION_LOG.txt` | P4-1 | Files generated; skipped vs failed vs passed distinguished |
| P4-3 | Integrate supported tests/DQ checks | P2,P3,P4-1 | Runner executes available checks and reports per-phase status |

## Priority 5 - Documentation/Consistency/CI (Master + F)
| ID | Action | Depends on | Acceptance criteria |
|---|---|---|---|
| P5-1 | Update README/ROADMAP status terminology (tested vs DQ-validated vs parity-verified) | P2,P4 | No ambiguous/unsupported "tested" claims |
| P5-2 | Add CI workflow for supported Python tests/lint (non-destructive) | P4,P6 tests | Workflow runs in clean env without SQL Server/PBI Desktop |
| P5-3 | Final independent review (Prompt F) with rerun evidence | P1-P5 | Final assessment cites actual commands/results and remaining blockers |

## Recommended Safe Implementation Order
1. P1 (Phase 1 reproducibility) — isolated, unblocks end-to-end run.
2. P2 (DQ framework, phases 6-16 first) — evidence uplift, no KPI changes.
3. P3 (SCD2 demo in Phase 5) — contained schema/demo.
4. P4 (run_all.py + QA summaries) — orchestration after commands/checks known.
5. P5 (docs consistency + CI + Prompt F review) — finalize claims to match evidence.
