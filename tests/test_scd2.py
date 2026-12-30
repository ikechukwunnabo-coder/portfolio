import sys
from pathlib import Path

import pandas as pd
import pytest

SCD_DIR = Path(__file__).resolve().parents[1] / "phase-5-financial-modelling" / "scd2"
sys.path.insert(0, str(SCD_DIR))

from scd2 import (  # noqa: E402
    apply_change,
    build_from_events,
    current_lookup,
    facts_with_historical_dimension,
    lookup_as_of,
    validate_scd2,
)

SOURCE_CSV = SCD_DIR / "data" / "contracts_scd2_source.csv"
FACTS_CSV = SCD_DIR / "data" / "invoices_for_scd2_lookup.csv"


@pytest.fixture()
def dim():
    return build_from_events(pd.read_csv(SOURCE_CSV))


def test_historical_fact_retrieval_returns_version_at_invoice_date(dim):
    facts = pd.read_csv(FACTS_CSV)
    out = facts_with_historical_dimension(dim, facts)
    mapping = dict(zip(out["FactInvoiceNo"], out["ScopeTier"]))
    assert mapping["INV-DEMO-001"] == "Standard"
    assert mapping["INV-DEMO-002"] == "Premium"
    assert mapping["INV-DEMO-003"] == "Enterprise"
    assert mapping["INV-DEMO-004"] == "Basic"


def test_boundary_dates_select_correct_versions(dim):
    # Change is 2025-06-01; 2025-05-31 must still be Standard and 2025-06-01 Premium
    assert lookup_as_of(dim, "C-SCD2-001", "2025-05-31")["ScopeTier"] == "Standard"
    assert lookup_as_of(dim, "C-SCD2-001", "2025-06-01")["ScopeTier"] == "Premium"
    assert lookup_as_of(dim, "C-SCD2-001", "2025-10-31")["ScopeTier"] == "Premium"
    assert lookup_as_of(dim, "C-SCD2-001", "2025-11-01")["ScopeTier"] == "Enterprise"


def test_no_overlapping_validity_periods_and_unique_current(dim):
    res = validate_scd2(dim)
    assert res["overlap_pairs"] == 0
    assert res["business_keys_with_multiple_current"] == 0
    assert res["business_keys_missing_current"] == 0
    assert res["passed"] is True


def test_old_version_retained_and_closed():
    src = pd.DataFrame([
        {"ContractID": "C1", "EffectiveDate": "2025-01-01", "ScopeTier": "A", "MonthlyFeeNgn": 100, "SLA_Tier": "S", "ChangeReason": "init"}
    ])
    dim = build_from_events(src)
    dim2 = apply_change(dim, {"ContractID": "C1", "EffectiveDate": "2025-03-01", "ScopeTier": "B", "MonthlyFeeNgn": 200, "SLA_Tier": "P", "ChangeReason": "upgrade"})
    assert len(dim2) == 2
    old = dim2[dim2["ScopeTier"] == "A"].iloc[0]
    new = dim2[dim2["ScopeTier"] == "B"].iloc[0]
    assert old["IsCurrent"] == False  # noqa: E712
    assert old["ValidTo"] == pd.Timestamp("2025-02-28")
    assert new["IsCurrent"] == True  # noqa: E712
    assert new["ValidFrom"] == pd.Timestamp("2025-03-01")
    assert new["ValidTo"] == pd.Timestamp("9999-12-31")
    assert len(current_lookup(dim2)) == 1


def test_out_of_order_change_rejected(dim):
    with pytest.raises(ValueError):
        apply_change(dim, {"ContractID": "C-SCD2-001", "EffectiveDate": "2025-05-01", "ScopeTier": "X", "MonthlyFeeNgn": 999, "SLA_Tier": "X"})


def test_overlapping_validity_detected_by_validator(dim):
    bad = dim.copy()
    # Inject overlap: extend first row ValidTo past next row ValidFrom
    mask = (bad["ContractID"] == "C-SCD2-001") & (bad["ScopeTier"] == "Standard")
    bad.loc[mask, "ValidTo"] = pd.Timestamp("2025-06-15")
    res = validate_scd2(bad)
    assert res["overlap_pairs"] >= 1
    assert res["passed"] is False


def test_multiple_current_detected_by_validator(dim):
    bad = dim.copy()
    mask = (bad["ContractID"] == "C-SCD2-001") & (bad["ScopeTier"] == "Standard")
    bad.loc[mask, "IsCurrent"] = True
    bad.loc[mask, "ValidTo"] = pd.Timestamp("2025-12-31")
    res = validate_scd2(bad)
    assert res["business_keys_with_multiple_current"] == 1
    assert res["passed"] is False
