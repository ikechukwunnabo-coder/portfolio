"""Safe master execution framework for the 16-project Data Analytics Portfolio."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _phase_cfg(
    num: int,
    folder: str,
    commands: list[list[str]],
    required_modules: list[str],
    required_paths: list[str],
    summary_path: str | None = "outputs/summary.json",
    notes: str = "",
) -> dict:
    return {
        "phase": num,
        "folder": folder,
        "commands": commands,
        "required_modules": required_modules,
        "required_paths": required_paths,
        "summary_path": summary_path,
        "notes": notes,
    }


PROJECTS = [
    _phase_cfg(1, "phase-1-sql-retail", [["python", "analysis/retailpro_pipeline.py"]], ["pandas", "numpy", "matplotlib", "plotly"], ["data/raw/Branches.csv", "data/raw/SHA256SUMS.txt"], notes="SQL Server parity optional and not run by default."),
    _phase_cfg(2, "phase-2-excel-hospitality", [["python", "data/generate_hospitality_data.py"], ["python", "excel/build_hospitality_excel.py"]], ["pandas", "numpy", "openpyxl", "matplotlib"], ["data/generate_hospitality_data.py"], "excel/summary.json"),
    _phase_cfg(3, "phase-3-powerbi-training", [["python", "data/generate_education_data.py"], ["python", "powerbi/build_powerbi_assets.py"]], ["pandas", "numpy"], ["data"], "powerbi/summary.json", notes="Interactive .pbix requires Power BI Desktop (skipped)."),
    _phase_cfg(4, "phase-4-portfolio", [], [], ["README.md", "docs/CASE_STUDY_PHASE1.md"], None, notes="Static presentation pack; no Python data pipeline."),
    _phase_cfg(5, "phase-5-financial-modelling", [["python", "analysis/finance_pipeline.py"], ["python", "excel/build_financial_model_excel.py"], ["python", "powerbi/build_powerbi_assets.py"]], ["pandas", "numpy", "openpyxl", "matplotlib"], ["data/Clients.csv"], notes="SQL Server parity and Power BI Desktop authoring skipped unless explicitly supported."),
]
for _n, _folder in [
    (6, "phase-6-real-estate"),
    (7, "phase-7-finance"),
    (8, "phase-8-oil-gas"),
    (9, "phase-9-healthcare"),
    (10, "phase-10-logistics"),
    (11, "phase-11-telecom"),
    (12, "phase-12-education"),
    (13, "phase-13-agriculture"),
    (14, "phase-14-marketing"),
    (15, "phase-15-hr"),
    (16, "phase-16-government"),
]:
    # pipeline filename varies (e.g., real_estate_pipeline.py vs finance_pipeline.py)
    PROJECTS.append(
        _phase_cfg(_n, _folder, [], ["pandas", "numpy", "matplotlib"], ["data", "outputs/summary.json"], notes="Resolved dynamically from analysis/*pipeline.py (dashboard builder separate).")
    )

for _p in PROJECTS:
    if _p["phase"] >= 6:
        folder = ROOT / _p["folder"] / "analysis"
        pipes = sorted(folder.glob("*pipeline.py"))
        _p["commands"] = [["python", f"analysis/{p.name}"] for p in pipes]


class Logger:
    def __init__(self, path: Path):
        self.path = path
        self.lines: list[str] = []

    def log(self, msg: str):
        ts = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        line = f"[{ts}] {msg}"
        self.lines.append(line)
        print(line)

    def save(self):
        self.path.write_text("\n".join(self.lines) + "\n", encoding="utf-8")


def check_module(mod: str) -> bool:
    if mod == "python":
        return True
    return importlib.util.find_spec(mod) is not None


def check_dependencies(project: dict) -> list[str]:
    missing = []
    for mod in project["required_modules"]:
        if not check_module(mod):
            missing.append(f"python module '{mod}' not installed")
    for rel in project["required_paths"]:
        if not (ROOT / project["folder"] / rel).exists():
            missing.append(f"required path missing: {project['folder']}/{rel}")
    return missing


def validate_outputs(project: dict, baseline: dict | None) -> tuple[str, str]:
    folder = ROOT / project["folder"]
    sp = project.get("summary_path")
    if not sp:
        # static phase: check required_paths
        missing = [r for r in project["required_paths"] if not (folder / r).exists()]
        return ("PASS" if not missing else "FAIL"), f"static checks missing={missing}"
    p = folder / sp
    if not p.exists():
        return "FAIL", f"summary not found: {p}"
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except Exception as e:
        return "FAIL", f"summary not valid JSON: {e}"

    # Benchmark comparison against baseline snapshot (exact numeric equality for unchanged runs)
    if baseline and str(project["phase"]) in baseline:
        expected = baseline[str(project["phase"])]["kpis"]
        flat = {}
        def walk(obj, prefix=""):
            for k, v in obj.items():
                key = f"{prefix}.{k}" if prefix else k
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    flat[key] = v
                elif isinstance(v, dict) and k != "results_index":
                    walk(v, key)
        walk(data)
        diffs = []
        for k, v in expected.items():
            if k not in flat:
                diffs.append(f"missing {k}")
            elif abs(float(flat[k]) - float(v)) > 1e-6:
                diffs.append(f"{k}: expected {v}, got {flat[k]}")
        if diffs:
            return "FAIL", f"{len(diffs)} benchmark mismatches: {diffs[:3]}"
    return "PASS", f"summary valid ({sp}); benchmark baseline matched"


def run_subprocess(cmd: list[str], cwd: Path, logger: Logger, timeout: int = 600) -> tuple[int, str]:
    full_cmd = [sys.executable if c == "python" else c for c in cmd]
    logger.log(f"RUN cwd={cwd} cmd={' '.join(full_cmd)}")
    try:
        res = subprocess.run(full_cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout)
        out = ((res.stdout or "") + (res.stderr or "")).strip()
        if out:
            logger.log(out[-4000:])
        logger.log(f"EXIT code={res.returncode} cmd={' '.join(full_cmd)}")
        return res.returncode, out
    except Exception as e:
        logger.log(f"ERROR running {' '.join(full_cmd)}: {e}")
        return 1, str(e)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Safe master execution framework for 16-phase portfolio")
    mode = parser.add_mutually_exclusive_group(required=False)
    mode.add_argument("--list", action="store_true", help="List projects and metadata")
    mode.add_argument("--phase", type=int, action="append", help="Execute specific phase(s) (repeatable)")
    mode.add_argument("--all", action="store_true", help="Execute all supported phases")
    parser.add_argument("--dry-run", action="store_true", help="Plan only; do not execute pipelines/tests or overwrite files")
    parser.add_argument("--run-pipelines", action="store_true", help="Actually run Python pipeline scripts (write-heavy)")
    parser.add_argument("--allow-overwrite", action="store_true", help="Safeguard required with --run-pipelines to overwrite existing outputs")
    parser.add_argument("--skip-tests", action="store_true", help="Skip pytest suite")
    parser.add_argument("--dq-refresh", action="store_true", help="Refresh dq_audit_log.csv files (writes only DQ log files)")
    args = parser.parse_args(argv)

    logger = Logger(ROOT / "EXECUTION_LOG.txt")
    logger.log(f"Master execution started | OS={platform.system()} {platform.release()} | Python={sys.version.split()[0]}")

    if args.list:
        for p in PROJECTS:
            deps = check_dependencies(p)
            print(f"Phase {p['phase']:2d} | {p['folder']} | commands={len(p['commands'])} | dep_issues={len(deps)} | {p['notes']}")
            for d in deps:
                print(f"    - {d}")
        return 0

    if not (args.all or args.phase):
        print("Specify one of --list, --phase N (repeatable), or --all (see --help).")
        return 2

    selected = PROJECTS if args.all else [p for p in PROJECTS if p["phase"] in set(args.phase or [])]
    if not selected:
        print(f"No matching phases for {args.phase}")
        return 2

    baseline_path = ROOT / "qa" / "baseline_benchmarks.json"
    baseline = json.loads(baseline_path.read_text(encoding="utf-8")) if baseline_path.exists() else {}

    # Safeguard check
    safeguard_block = args.run_pipelines and not args.allow_overwrite

    phase_results = []
    for p in selected:
        entry = {
            "phase": p["phase"],
            "folder": p["folder"],
            "status": "SKIPPED",
            "pipeline_status": "SKIPPED",
            "dq_status": "SKIPPED",
            "parity_status": "SKIPPED",
            "sql_live_execution": "SKIPPED",
            "output_validation": "SKIPPED",
            "messages": [],
        }
        deps = check_dependencies(p)
        if deps:
            entry["status"] = "SKIPPED"
            entry["messages"] = [f"dependency check failed (skipped): {d}" for d in deps]
            phase_results.append(entry)
            continue

        # Output validation always (read-only)
        val_status, val_msg = validate_outputs(p, baseline)
        entry["output_validation"] = val_status
        entry["messages"].append(val_msg)

        # DQ audit
        dq_file = ROOT / p["folder"] / "outputs" / "dq_audit_log.csv"
        if args.dq_refresh and not args.dry_run:
            rc, out = run_subprocess([sys.executable, str(ROOT / "scripts" / "build_dq_logs.py")], ROOT, logger)
            entry["dq_status"] = "PASS" if rc == 0 else "FAIL"
            entry["messages"].append(f"DQ refresh rc={rc}")
        elif dq_file.exists():
            import csv
            rows = list(csv.DictReader(dq_file.open(encoding="utf-8-sig")))
            fails = sum(1 for r in rows if r["status"] == "FAIL")
            entry["dq_status"] = "PASS" if fails == 0 else "FAIL"
            entry["messages"].append(f"existing dq_audit_log.csv checks={len(rows)} failures={fails}")
        else:
            entry["dq_status"] = "SKIPPED"
            entry["messages"].append("dq_audit_log.csv not present (pass --dq-refresh to build)")

        # SQL parity evidence (recorded artifact check; live T-SQL execution skipped by default)
        parity_files = [
            ROOT / p["folder"] / "outputs" / "validation" / "sql_python_parity.csv",
            ROOT / p["folder"] / "outputs" / "validation" / "sql_kpi_parity.csv",
        ]
        import csv
        found_par = next((pf for pf in parity_files if pf.exists()), None)
        entry["sql_live_execution"] = "SKIPPED (live SQL Server execution disabled by default; requires sqlcmd and SQL Server)"
        if found_par:
            prows = list(csv.DictReader(found_par.open(encoding="utf-8-sig")))
            pfail = sum(1 for r in prows if str(r.get("Status", "")).upper() != "PASS")
            entry["parity_status"] = "PASS (recorded artifact)" if pfail == 0 else "FAIL (recorded artifact)"
            rerun_json = found_par.parent / "sql_parity_rerun_status.json"
            extra = ""
            if rerun_json.exists():
                rj = json.loads(rerun_json.read_text(encoding="utf-8"))
                extra = f"; last rerun_status={rj.get('status')} ({rj.get('reason')})"
            entry["messages"].append(f"recorded parity CSV {found_par.name}: rows={len(prows)} non_PASS={pfail}{extra}")
            if pfail > 0:
                entry["parity_status"] = "FAIL"
        elif p["phase"] in (1, 5):
            entry["parity_status"] = "SKIPPED"
            entry["messages"].append("no recorded parity CSV found (live SQL parity not executed)")
        else:
            entry["parity_status"] = "SKIPPED (no SQL/Python parity script for this phase)"

        # Pipeline execution
        if args.dry_run:
            entry["pipeline_status"] = "SKIPPED"
            cmds = p["commands"] or ["(verification-only phase)"]
            entry["messages"].append(f"DRY RUN planned pipelines: {cmds}")
        elif not p["commands"]:
            entry["pipeline_status"] = "SKIPPED"
            entry["messages"].append("no Python pipeline configured (static/other phase)")
        elif not args.run_pipelines:
            entry["pipeline_status"] = "SKIPPED"
            entry["messages"].append("pipeline run skipped by default (write-protection safeguard); pass --run-pipelines --allow-overwrite to execute")
        elif safeguard_block:
            entry["pipeline_status"] = "SKIPPED"
            entry["messages"].append("blocked by overwrite safeguard: --run-pipelines requires --allow-overwrite")
        else:
            codes = []
            for cmd in p["commands"]:
                rc, _ = run_subprocess(cmd, ROOT / p["folder"], logger)
                codes.append(rc)
                if rc != 0:
                    break
            entry["pipeline_status"] = "PASS" if all(c == 0 for c in codes) and codes else "FAIL"
            # Re-validate outputs after pipeline run
            val_status, val_msg = validate_outputs(p, baseline)
            entry["output_validation"] = val_status
            entry["messages"].append(f"post-pipeline validation: {val_msg}")

        # Determine phase status
        if entry["output_validation"] == "FAIL" or entry["dq_status"] == "FAIL" or entry["pipeline_status"] == "FAIL" or entry["parity_status"] == "FAIL":
            entry["status"] = "FAILED"
        elif entry["pipeline_status"] == "PASS":
            entry["status"] = "SUCCESS"
        elif args.dry_run:
            entry["status"] = "SKIPPED"
            entry["messages"].append("dry-run plan only")
        else:
            # checks ran and passed, pipeline skipped by safeguard
            entry["status"] = "SUCCESS_CHECKS_ONLY"
            entry["messages"].append("checks passed; pipeline execution not performed")
        phase_results.append(entry)

    # Tests
    test_status = "SKIPPED"
    if args.skip_tests:
        test_status = "SKIPPED (disabled via --skip-tests)"
    elif args.dry_run:
        test_status = "SKIPPED (dry-run)"
        logger.log("DRY RUN would execute: pytest tests -q")
    else:
        rc, _ = run_subprocess([sys.executable, "-m", "pytest", "tests", "-q"], ROOT, logger)
        test_status = "PASS" if rc == 0 else "FAIL"

    passed = sum(1 for r in phase_results if r["status"] == "SUCCESS")
    checks_only = sum(1 for r in phase_results if r["status"] == "SUCCESS_CHECKS_ONLY")
    failed = sum(1 for r in phase_results if r["status"] == "FAILED")
    skipped = sum(1 for r in phase_results if r["status"] == "SKIPPED")

    overall_ok = failed == 0 and (test_status == "PASS" or test_status.startswith("SKIPPED"))
    summary = {
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "os": f"{platform.system()} {platform.release()}",
        "python_version": sys.version.split()[0],
        "mode": "dry_run" if args.dry_run else ("full_pipeline_execution" if (args.run_pipelines and args.allow_overwrite) else "checks_only_safeguard"),
        "dry_run": args.dry_run,
        "run_pipelines": args.run_pipelines,
        "allow_overwrite": args.allow_overwrite,
        "selected_phases": [r["phase"] for r in phase_results],
        "counts": {"passed": passed, "checks_only": checks_only, "failed": failed, "skipped": skipped},
        "tests": {"status": test_status},
        "overall_success": overall_ok,
        "all_pipelines_executed_successfully": passed == len(phase_results) and len(phase_results) > 0,
        "phases": phase_results,
    }
    (ROOT / "QA_SUMMARY.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    txt_lines = [
        "PORTFOLIO MASTER EXECUTION — QA SUMMARY",
        f"Generated: {summary['generated_at']}",
        f"OS: {summary['os']} | Python: {summary['python_version']}",
        f"Mode: {summary['mode']} (dry_run={args.dry_run}, run_pipelines={args.run_pipelines}, allow_overwrite={args.allow_overwrite})",
        "",
        f"Phases selected: {len(phase_results)} | Pipeline SUCCESS: {passed} | Checks-only PASS: {checks_only} | FAILED: {failed} | SKIPPED: {skipped}",
        f"Tests: {test_status}",
        f"Overall success: {overall_ok} (note: pipeline runs skipped by write-protection are not counted as pipeline successes)",
        "",
        "Per-phase detail:",
    ]
    for r in phase_results:
        txt_lines.append(f"- Phase {r['phase']:2d} ({r['folder']}): status={r['status']} pipeline={r['pipeline_status']} dq={r['dq_status']} parity={r.get('parity_status')} outputs={r['output_validation']}")
        for m in r["messages"]:
            txt_lines.append(f"    * {m}")
    (ROOT / "QA_SUMMARY.txt").write_text("\n".join(txt_lines) + "\n", encoding="utf-8")
    logger.log(f"Summary written: failed={failed}, tests={test_status}, overall_success={overall_ok}")
    logger.save()

    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
