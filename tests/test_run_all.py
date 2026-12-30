import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import run_all  # noqa: E402


def test_list_mode_exits_zero(capsys):
    rc = run_all.main(["--list"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "Phase  1" in out and "Phase 16" in out


def test_no_mode_or_invalid_phase_exit_code_2():
    assert run_all.main([]) == 2
    assert run_all.main(["--phase", "99"]) == 2


def test_dry_run_records_skips_separately(capsys):
    rc = run_all.main(["--all", "--dry-run", "--skip-tests"])
    capsys.readouterr()
    assert rc == 0
    data = json.loads((ROOT / "QA_SUMMARY.json").read_text(encoding="utf-8"))
    assert data["dry_run"] is True and data["mode"] == "dry_run"
    assert data["counts"]["passed"] == 0
    assert data["counts"]["skipped"] == 16
    assert all(r["pipeline_status"] == "SKIPPED" for r in data["phases"])
    assert data["tests"]["status"].startswith("SKIPPED")


def test_overwrite_safeguard_blocks_pipeline_without_flag(monkeypatch, capsys):
    calls = []

    def fake_subprocess(cmd, cwd, logger, timeout=600):
        calls.append(cmd)
        return 0, "ok"

    monkeypatch.setattr(run_all, "run_subprocess", fake_subprocess)
    rc = run_all.main(["--phase", "1", "--run-pipelines", "--skip-tests"])
    capsys.readouterr()
    assert rc == 0
    # Only safeguarded pipeline commands must be blocked; no pipeline command ran
    pipeline_calls = [c for c in calls if "retailpro_pipeline.py" in " ".join(c)]
    assert pipeline_calls == []
    data = json.loads((ROOT / "QA_SUMMARY.json").read_text(encoding="utf-8"))
    assert data["phases"][0]["pipeline_status"] == "SKIPPED"
    assert data["phases"][0]["status"] == "SUCCESS_CHECKS_ONLY"
    assert data["all_pipelines_executed_successfully"] is False


def test_single_required_project_failure_makes_overall_fail(monkeypatch, capsys):
    real_validate = run_all.validate_outputs

    def fake_validate(p, baseline):
        if p["phase"] == 6:
            return "FAIL", "injected benchmark regression for test"
        return real_validate(p, baseline)

    monkeypatch.setattr(run_all, "validate_outputs", fake_validate)
    rc = run_all.main(["--phase", "1", "--phase", "6", "--skip-tests"])
    capsys.readouterr()
    assert rc == 1
    data = json.loads((ROOT / "QA_SUMMARY.json").read_text(encoding="utf-8"))
    assert data["overall_success"] is False
    assert data["counts"]["failed"] == 1
    by_phase = {r["phase"]: r["status"] for r in data["phases"]}
    assert by_phase[1] != "FAILED" and by_phase[6] == "FAILED"


def test_failing_tests_fail_run_all(monkeypatch, capsys):
    real_sub = run_all.run_subprocess

    def fake_sub(cmd, cwd, logger, timeout=600):
        if "pytest" in cmd:
            return 1, "1 failed"
        return real_sub(cmd, cwd, logger, timeout)

    monkeypatch.setattr(run_all, "run_subprocess", fake_sub)
    rc = run_all.main(["--phase", "4"])
    capsys.readouterr()
    assert rc == 1
    data = json.loads((ROOT / "QA_SUMMARY.json").read_text(encoding="utf-8"))
    assert data["tests"]["status"] == "FAIL" and data["overall_success"] is False


def test_sql_parity_missing_sqlcmd_skips_and_preserves_csv(tmp_path):
    import hashlib
    import os

    script = ROOT / "phase-1-sql-retail" / "analysis" / "check_sql_parity.py"
    csv_path = ROOT / "phase-1-sql-retail" / "outputs" / "validation" / "sql_python_parity.csv"
    h_before = hashlib.sha256(csv_path.read_bytes()).hexdigest()

    env = os.environ.copy()
    env["SQLCMD"] = str(tmp_path / "nonexistent_sqlcmd.exe")
    res = subprocess.run([sys.executable, str(script)], cwd=str(ROOT), env=env, capture_output=True, text=True)

    h_after = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    assert res.returncode == 3
    assert "UNVERIFIED" in (res.stdout + res.stderr)
    assert h_before == h_after
    status_file = ROOT / "phase-1-sql-retail" / "outputs" / "validation" / "sql_parity_rerun_status.json"
    st = json.loads(status_file.read_text(encoding="utf-8"))
    assert st["status"] == "UNVERIFIED"
