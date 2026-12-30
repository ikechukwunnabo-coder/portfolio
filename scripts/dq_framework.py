from __future__ import annotations
import csv, json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

@dataclass
class DQCheck:
    check_id: str
    project_phase: str
    check_name: str
    check_description: str
    expected_result: str
    actual_result: str
    violation_count: int
    status: str  # PASS/FAIL/SKIP/WARN
    execution_timestamp: str

REQUIRED = ["check_id","project_phase","check_name","check_description","expected_result","actual_result","violation_count","status","execution_timestamp"]

def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def make_check(check_id: str, project_phase: str, check_name: str, check_description: str, expected_result: str, actual_result: Any, violation_count: int, status: str | None = None, ts: str | None = None) -> dict:
    vc = int(violation_count)
    st = status or ("PASS" if vc == 0 else "FAIL")
    return asdict(DQCheck(check_id, project_phase, check_name, check_description, expected_result, str(actual_result), vc, st, ts or utc_now()))

def write_dq_log(rows: list[dict], out_path: Path) -> Path:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=REQUIRED)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in REQUIRED})
    return out_path

def summarize(rows: list[dict]) -> dict:
    total = len(rows)
    by_status = {}
    for r in rows:
        by_status[r["status"]] = by_status.get(r["status"], 0) + 1
    return {"total_checks": total, "passed": by_status.get("PASS",0), "failed": by_status.get("FAIL",0), "skipped": by_status.get("SKIP",0), "warn": by_status.get("WARN",0), "by_status": by_status}
