from __future__ import annotations

import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PHASE = ROOT / "phase-1-sql-retail"
RESULTS = PHASE / "outputs" / "results"
SQL_PARITY = PHASE / "outputs" / "sql_parity"
VALIDATION = PHASE / "outputs" / "validation"
SERVER = os.environ.get("SQLSERVER", "localhost")
DATABASE = os.environ.get("SQLSERVER_DATABASE", "RetailProAnalytics")
TOLERANCE = 0.0100001


def find_sqlcmd() -> str:
    env = os.environ.get("SQLCMD")
    if env:
        return env
    found = shutil.which("sqlcmd")
    if found:
        return found
    candidate = Path(
        r"C:\Program Files\Microsoft SQL Server\Client SDK\ODBC\180\Tools\Binn\SQLCMD.EXE"
    )
    if candidate.exists():
        return str(candidate)
    raise FileNotFoundError("sqlcmd not found; set the SQLCMD environment variable")


SQLCMD = ""


def split_batches(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"(?im)^\s*GO\s*$", text)
    return [part.strip() for part in parts if part.strip()]


def collect_steps() -> dict[int, str]:
    steps: dict[int, str] = {}
    for name in ("04_kpi_and_trends.sql", "05_advanced_analytics.sql"):
        for batch in split_batches(PHASE / "sql" / name):
            match = re.search(r"STEP\s+(\d+)([a-zA-Z]?)", batch, re.I)
            if not match or match.group(2):
                continue
            steps.setdefault(int(match.group(1)), batch)
    return steps


def run_batch(batch: str) -> tuple[list[str], list[dict[str, str]]] | str:
    with tempfile.TemporaryDirectory() as temp_dir:
        query_file = Path(temp_dir) / "query.sql"
        output_file = Path(temp_dir) / "output.txt"
        query_file.write_text(batch, encoding="utf-8")
        result = subprocess.run(
            [
                SQLCMD,
                "-S",
                SERVER,
                "-E",
                "-C",
                "-d",
                DATABASE,
                "-i",
                str(query_file),
                "-o",
                str(output_file),
                "-s",
                "|",
                "-W",
                "-h",
                "1",
                "-f",
                "65001",
                "-w",
                "65535",
                "-b",
                "-t",
                "120",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode != 0:
            return ((result.stdout or "") + (result.stderr or "")).strip()
        lines = output_file.read_text(encoding="utf-8", errors="replace").splitlines()

    lines = [
        line
        for line in lines
        if line.strip() and not re.match(r"^\(\d+ rows? affected\)$", line.strip())
    ]
    if len(lines) < 2:
        return "no result set"

    header_line = lines[0].lstrip("\ufeff").strip()
    header = [column.strip() for column in header_line.split("|")]
    data_lines = []
    for line in lines[1:]:
        if line.lstrip("\ufeff").strip() == header_line:
            continue
        if set(line.replace("|", "").strip()) <= {"-"}:
            continue
        data_lines.append(line)

    rows = []
    for line in data_lines:
        values = [value.strip() for value in line.split("|")]
        if len(values) < len(header):
            values += [""] * (len(header) - len(values))
        rows.append(dict(zip(header, values[: len(header)])))
    return header, rows


def as_number(value: object) -> float | None:
    text = str(value).strip().replace(",", "")
    if text in ("", "NULL", "None", "nan", "NaN"):
        return None
    try:
        return float(text)
    except ValueError:
        return None


def as_text(value: object) -> str:
    text = str(value).strip()
    if text in ("NULL", "None", "nan", "NaN"):
        return ""
    return text


def compare(
    python_rows: list[dict[str, str]],
    sql_rows: list[dict[str, str]],
    columns: list[str],
    header: list[str],
    key: str,
) -> list[str]:
    detail: list[str] = []
    if len(python_rows) != len(sql_rows):
        detail.append(f"rows {len(sql_rows)} vs {len(python_rows)}")
    python_sorted = sorted(python_rows, key=lambda row: as_text(row.get(key, "")))
    sql_sorted = sorted(sql_rows, key=lambda row: as_text(row.get(key, "")))
    for python_row, sql_row in zip(python_sorted, sql_sorted):
        for column in columns:
            if column not in header:
                if len(detail) < 8:
                    detail.append(f"missing column {column}")
                continue
            expected = python_row.get(column, "")
            actual = sql_row.get(column, "")
            expected_number = as_number(expected)
            actual_number = as_number(actual)
            if expected_number is not None and actual_number is not None:
                if abs(expected_number - actual_number) > TOLERANCE:
                    if len(detail) < 8:
                        detail.append(
                            f"{as_text(python_row.get(key))}:{column} {expected} vs {actual}"
                        )
            elif as_text(expected) != as_text(actual):
                if len(detail) < 8:
                    detail.append(
                        f"{as_text(python_row.get(key))}:{column} {expected!r} vs {actual!r}"
                    )
    return detail


def write_rerun_status(status: str, reason: str) -> None:
    VALIDATION.mkdir(parents=True, exist_ok=True)
    payload = {
        "status": status,
        "server": SERVER,
        "database": DATABASE,
        "reason": reason,
        "note": "Existing outputs/validation/sql_python_parity.csv was not overwritten.",
    }
    import json
    (VALIDATION / "sql_parity_rerun_status.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )


def main() -> int:
    global SQLCMD
    SQL_PARITY.mkdir(parents=True, exist_ok=True)
    VALIDATION.mkdir(parents=True, exist_ok=True)
    try:
        SQLCMD = find_sqlcmd()
    except FileNotFoundError as exc:
        write_rerun_status("UNVERIFIED", str(exc))
        print(f"SKIPPED / UNVERIFIED: {exc}. Install SQL Server client tools or set SQLCMD.")
        return 3
    if not Path(SQLCMD).is_file():
        reason = f"sqlcmd executable not found at {SQLCMD}; set SQLCMD or ensure sqlcmd is on PATH"
        write_rerun_status("UNVERIFIED", reason)
        print(f"SKIPPED / UNVERIFIED: {reason}")
        return 3

    steps = collect_steps()
    records: list[list[object]] = []
    python_files = {path.stem.split("_")[0]: path for path in RESULTS.glob("q*.csv")}
    sql_ok_count = 0

    for step in sorted(steps):
        key = f"q{step:02d}"
        python_file = python_files.get(key)
        if python_file is None:
            records.append([step, "", 0, 0, "MISSING_PYTHON", ""])
            continue

        with python_file.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            python_rows = list(reader)
            columns = list(reader.fieldnames or [])

        try:
            parsed = run_batch(steps[step])
        except FileNotFoundError as exc:
            write_rerun_status("UNVERIFIED", f"sqlcmd could not be launched: {exc}")
            print(f"SKIPPED / UNVERIFIED: sqlcmd could not be launched ({exc})")
            return 3
        if isinstance(parsed, str):
            records.append([step, python_file.stem, len(python_rows), 0, "SQL_ERROR", parsed[:300]])
            continue

        sql_ok_count += 1
        header, sql_rows = parsed
        with (SQL_PARITY / f"{python_file.stem}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            for row in sql_rows:
                writer.writerow({column: row.get(column, "") for column in columns})

        detail = compare(python_rows, sql_rows, columns, header, columns[0])
        status = "PASS" if len(python_rows) == len(sql_rows) and not detail else "FAIL"
        records.append(
            [step, python_file.stem, len(python_rows), len(sql_rows), status, "; ".join(detail)]
        )

    if steps and sql_ok_count == 0:
        sample_err = next((r[5] for r in records if r[4] == "SQL_ERROR"), "SQL Server unavailable")
        write_rerun_status(
            "UNVERIFIED",
            f"SQL Server batches could not execute on server='{SERVER}' db='{DATABASE}': {sample_err}",
        )
        print(f"SKIPPED / UNVERIFIED: SQL Server unavailable ({sample_err}). Existing parity CSV preserved.")
        return 3

    with (VALIDATION / "sql_python_parity.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(["Step", "Result", "PythonRows", "SQLRows", "Status", "Detail"])
        writer.writerows(records)

    for record in records:
        print(record)
    failures = sum(1 for record in records if record[4] != "PASS")
    write_rerun_status("PASS" if failures == 0 else "FAIL", f"Executed {sql_ok_count} SQL batches; failures={failures}")
    print(f"FAILS: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
