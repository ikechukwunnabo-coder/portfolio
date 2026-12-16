from __future__ import annotations

import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PHASE = ROOT / "phase-5-financial-modelling"
SQL_DIR = PHASE / "sql"
SUMMARY = PHASE / "outputs" / "summary.json"
VALIDATION = PHASE / "outputs" / "validation"
SERVER = os.environ.get("SQLSERVER", "SOLUTION")
DATABASE = "MeridianFinance"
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


SQLCMD = find_sqlcmd()


def split_batches(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"(?im)^\s*GO\s*$", text)
    return [part.strip() for part in parts if part.strip()]


def is_dash_line(line: str) -> bool:
    stripped = line.strip()
    return bool(stripped) and "-" in stripped and set(stripped) <= {"-", "|", " "}


def run_batch(batch: str) -> list[dict[str, object]]:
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
                "100000",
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
            raise RuntimeError(((result.stdout or "") + (result.stderr or "")).strip())
        lines = output_file.read_text(encoding="utf-8", errors="replace").splitlines()

    blocks: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    index = 0
    while index < len(lines):
        line = lines[index].lstrip("\ufeff").strip()
        next_line = lines[index + 1] if index + 1 < len(lines) else ""
        if line and is_dash_line(next_line):
            header = [column.strip() for column in line.split("|")]
            current = {"header": header, "rows": []}
            blocks.append(current)
            index += 2
            continue
        if re.match(r"^\(\d+ rows? affected\)$", line):
            current = None
            index += 1
            continue
        if not line:
            index += 1
            continue
        if current is not None:
            header = current["header"]
            if line == "|".join(header) or is_dash_line(line):
                index += 1
                continue
            values = [value.strip() for value in line.split("|")]
            if len(values) < len(header):
                values += [""] * (len(header) - len(values))
            current["rows"].append(dict(zip(header, values[: len(header)])))
        index += 1
    return [block for block in blocks if block["rows"]]


def collect_blocks() -> list[dict[str, object]]:
    blocks: list[dict[str, object]] = []
    for name in ("04_financial_model.sql", "05_forecast_roi_breakeven.sql"):
        for batch in split_batches(SQL_DIR / name):
            blocks.extend(run_batch(batch))
    return blocks


def find_rows(
    blocks: list[dict[str, object]], required: tuple[str, ...]
) -> list[dict[str, str]]:
    for block in blocks:
        header = block["header"]
        if all(column in header for column in required):
            return block["rows"]
    raise KeyError(f"no result block with columns {required}")


def first_value(
    blocks: list[dict[str, object]], required: tuple[str, ...], column: str
) -> str:
    return find_rows(blocks, required)[0][column]


def as_float(value: object) -> float:
    return float(str(value).strip().replace(",", ""))


def main() -> int:
    VALIDATION.mkdir(parents=True, exist_ok=True)
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))["kpis"]
    blocks = collect_blocks()

    step4 = find_rows(blocks, ("RevenueTTM", "GrossProfitTTM", "EBITDATTM"))
    step5 = find_rows(blocks, ("MonthDate", "CashBalance"))
    step6 = find_rows(blocks, ("PaidInvoices", "DSO"))
    step7 = find_rows(blocks, ("Bucket", "Amount"))
    step10 = find_rows(blocks, ("LowMarginContracts", "AvgMargin"))
    step10b = find_rows(blocks, ("ContractsWithRevenue", "AvgContractMargin"))
    step12 = find_rows(blocks, ("Clients", "ClientsTo80Pct", "Top20PctRevenueShare"))
    step16 = find_rows(blocks, ("MonthDate", "RevenueVariance"))
    step17 = find_rows(blocks, ("Category", "Variance"))
    step18 = find_rows(blocks, ("Revenue2024", "Revenue2025", "EBITDA2025"))
    step23 = find_rows(blocks, ("Scenario", "MonthDate", "CashBalance"))
    step26 = find_rows(blocks, ("Scenario", "Revenue2026", "EBITDA2026"))
    step27 = find_rows(blocks, ("BreakEvenRevenueAnnual", "MarginOfSafety"))
    step28 = find_rows(blocks, ("PaybackMonths", "ROI3Year"))
    step29 = find_rows(blocks, ("NPV18", "NPV10"))
    step30 = find_rows(blocks, ("IRR",))
    step32 = find_rows(
        blocks, ("TAM", "OverallSharePct", "HHI", "WeightedMarketGrowth")
    )

    cash_dec_2025 = next(
        row["CashBalance"] for row in step5 if row["MonthDate"].startswith("2025-12")
    )
    cash_dec_2026_base = next(
        row["CashBalance"]
        for row in step23
        if row["Scenario"] == "Base" and row["MonthDate"].startswith("2026-12")
    )
    forecast_base = next(row for row in step26 if row["Scenario"] == "Base")
    ar_total = sum(as_float(row["Amount"]) for row in step7)
    overdue_total = sum(
        as_float(row["Amount"]) for row in step7 if row["Bucket"] != "Current"
    )
    revenue_budget_variance = sum(as_float(row["RevenueVariance"]) for row in step16)
    opex_budget_variance = sum(as_float(row["Variance"]) for row in step17)

    sql_values = {
        "Revenue2024": step18[0]["Revenue2024"],
        "Revenue2025": step18[0]["Revenue2025"],
        "RevenueTTM": step4[0]["RevenueTTM"],
        "GrossProfitTTM": step4[0]["GrossProfitTTM"],
        "GrossMarginTTM": step4[0]["GrossMarginTTM"],
        "EBITDATTM": step4[0]["EBITDATTM"],
        "EBITDAMarginTTM": step4[0]["EBITDAMarginTTM"],
        "OpExTTM": step4[0]["OpExTTM"],
        "BadDebtTTM": step4[0]["BadDebtTTM"],
        "CashBalanceDec2025": cash_dec_2025,
        "DSO": step6[0]["DSO"],
        "ARTOTAL": ar_total,
        "ARDays": first_value(blocks, ("ARDays",), "ARDays"),
        "OverdueTotal": overdue_total,
        "Contracts": step10b[0]["ContractsWithRevenue"],
        "Clients": step12[0]["Clients"],
        "AvgContractMargin": step10b[0]["AvgContractMargin"],
        "LowMarginContracts": step10[0]["LowMarginContracts"],
        "Top20PctClientRevenueShare": step12[0]["Top20PctRevenueShare"],
        "ClientCount80Pct": step12[0]["ClientsTo80Pct"],
        "RevenueBudgetVariance": revenue_budget_variance,
        "OpExBudgetVariance": opex_budget_variance,
        "BreakEvenAnnual": step27[0]["BreakEvenRevenueAnnual"],
        "MarginOfSafety": step27[0]["MarginOfSafety"],
        "InvestmentPaybackMonths": step28[0]["PaybackMonths"],
        "InvestmentROI3yr": step28[0]["ROI3Year"],
        "InvestmentNPV": step29[0]["NPV18"],
        "InvestmentIRR": step30[0]["IRR"],
        "Forecast2026RevenueBase": forecast_base["Revenue2026"],
        "Forecast2026EBITDABase": forecast_base["EBITDA2026"],
        "Forecast2026CashBase": cash_dec_2026_base,
        "TAM": step32[0]["TAM"],
        "OurRevenue2025": step32[0]["OurRevenue2025"],
        "OverallMarketShare": step32[0]["OverallSharePct"],
        "WeightedMarketGrowth": step32[0]["WeightedMarketGrowth"],
        "HHI": step32[0]["HHI"],
    }

    records: list[list[object]] = []
    failures = 0
    for key, python_value in summary.items():
        if key not in sql_values:
            continue
        sql_value = as_float(sql_values[key])
        python_number = float(python_value)
        difference = abs(python_number - sql_value)
        status = "PASS" if difference <= TOLERANCE else "FAIL"
        if status == "FAIL":
            failures += 1
        records.append([key, python_value, sql_values[key], difference, TOLERANCE, status])

    with (VALIDATION / "sql_kpi_parity.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(["KPI", "Python", "SQL", "AbsDiff", "Tolerance", "Status"])
        writer.writerows(records)

    for record in records:
        print(record)
    print(f"FAILS: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
