from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import dq_framework as dq  # noqa: E402
import build_dq_logs as bdq  # noqa: E402


def test_make_check_pass_fail_status_from_violations():
    ok = dq.make_check("T-1", "Test", "n", "desc", "0", "0", 0, ts="2026-01-01T00:00:00+00:00")
    bad = dq.make_check("T-2", "Test", "n", "desc", "0", "3", 3, ts="2026-01-01T00:00:00+00:00")
    assert ok["status"] == "PASS" and ok["violation_count"] == 0
    assert bad["status"] == "FAIL" and bad["violation_count"] == 3


def test_write_dq_log_exact_required_columns(tmp_path):
    rows = [dq.make_check("T-1", "Test", "n", "desc", "0", "0", 0)]
    out = tmp_path / "dq.csv"
    dq.write_dq_log(rows, out)
    df = pd.read_csv(out)
    assert list(df.columns) == dq.REQUIRED


def test_summarize_distinguishes_statuses():
    rows = [
        {"status": "PASS"},
        {"status": "FAIL"},
        {"status": "WARN"},
        {"status": "SKIP"},
        {"status": "PASS"},
    ]
    s = dq.summarize(rows)
    assert s["total_checks"] == 5
    assert s["passed"] == 2 and s["failed"] == 1 and s["warn"] == 1 and s["skipped"] == 1


def test_duplicate_primary_keys_detected():
    df = pd.DataFrame({"id": [1, 2, 2], "v": [10, 20, 30]})
    c = bdq.check_unique(df, "id", "Test", "DUP-1", "pk unique")
    assert c["violation_count"] == 1
    assert c["status"] == "FAIL"


def test_orphan_foreign_keys_detected():
    parent = pd.DataFrame({"id": ["A", "B"]})
    child = pd.DataFrame({"cid": ["A", "X", "Y"]})
    c = bdq.check_fk(child, "cid", parent, "id", "Test", "FK-1", "fk", "fk check")
    assert c["violation_count"] == 2
    assert c["status"] == "FAIL"


def test_missing_mandatory_null_values_detected():
    df = pd.DataFrame({"a": [1, None, 3], "b": [1, 2, 3]})
    c = bdq.check_non_null(df, ["a", "b"], "Test", "NN-1", "nn", "required")
    assert c["violation_count"] == 1
    assert c["status"] == "FAIL"


def test_unexpected_schema_missing_column_marked_skip():
    df = pd.DataFrame({"a": [1, 2]})
    c = bdq.check_non_null(df, ["missing_col"], "Test", "SCHEMA-1", "nn", "required")
    assert c["status"] == "SKIP"
    assert c["violation_count"] == 0
    assert "missing" in c["actual_result"]


def test_invalid_dates_detected_mixed_format_aware():
    df = pd.DataFrame({"d": ["2025-01-15", "15/02/2025", "not-a-date", None]})
    c = bdq.check_dates(df, ["d"], "Test", "DT-1", "dt", "dates")
    # only non-empty unparseable strings counted; genuine null ignored here
    assert c["violation_count"] == 1
    assert c["status"] == "FAIL"


def test_negative_numeric_values_detected():
    df = pd.DataFrame({"amt": [10, -5, -2, 0]})
    c = bdq.check_non_negative(df, ["amt"], "Test", "NEG-1", "nn", "nonneg")
    assert c["violation_count"] == 2
    assert c["status"] == "FAIL"


def test_invalid_domain_values_detected():
    df = pd.DataFrame({"st": ["Paid", "Open", "UNKNOWN"]})
    c = bdq.check_domain(df, "st", ["Paid", "Open"], "Test", "DOM-1", "dom", "domain")
    assert c["violation_count"] == 1
    assert c["status"] == "FAIL"


def test_reconciliation_tolerance_mismatch_fails():
    expected, actual, tol = 1000.00, 1000.50, 0.01
    diff = abs(expected - actual)
    c = dq.make_check("REC-1", "Test", "recon", "recon diff", f"<={tol}", f"{diff}", 1 if diff > tol else 0)
    assert c["status"] == "FAIL"


def test_empty_dataframe_does_not_crash():
    df = pd.DataFrame({"id": pd.Series([], dtype=int), "amt": pd.Series([], dtype=float)})
    assert bdq.check_unique(df, "id", "Test", "E-1", "uniq")["status"] == "PASS"
    assert bdq.check_non_negative(df, ["amt"], "Test", "E-2", "nn", "nonneg")["status"] == "PASS"
