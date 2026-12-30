from __future__ import annotations
import json
import sys
from pathlib import Path
import pandas as pd
from scd2 import build_from_events, current_lookup, facts_with_historical_dimension, validate_scd2

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def main():
    src = pd.read_csv(HERE / "data" / "contracts_scd2_source.csv")
    facts = pd.read_csv(HERE / "data" / "invoices_for_scd2_lookup.csv")
    dim = build_from_events(src)
    checks = validate_scd2(dim)

    out = HERE / "outputs"
    out.mkdir(parents=True, exist_ok=True)
    dim_out = dim.copy()
    dim_out["ValidFrom"] = pd.to_datetime(dim_out["ValidFrom"]).dt.strftime("%Y-%m-%d")
    dim_out["ValidTo"] = pd.to_datetime(dim_out["ValidTo"]).dt.strftime("%Y-%m-%d")
    dim_out.to_csv(out / "dim_contract_scd2.csv", index=False)

    cur = current_lookup(dim)
    cur_out = cur.copy()
    cur_out["ValidFrom"] = pd.to_datetime(cur_out["ValidFrom"]).dt.strftime("%Y-%m-%d")
    cur_out["ValidTo"] = pd.to_datetime(cur_out["ValidTo"]).dt.strftime("%Y-%m-%d")
    cur_out.to_csv(out / "current_contract_lookup.csv", index=False)

    hist = facts_with_historical_dimension(dim, facts)
    hist.to_csv(out / "historical_fact_lookup.csv", index=False)
    (out / "scd2_validation.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    print(json.dumps(checks))
    print(hist[["FactInvoiceNo", "ContractID", "InvoiceDate", "ContractSK", "ScopeTier"]].to_string(index=False))


if __name__ == "__main__":
    main()
