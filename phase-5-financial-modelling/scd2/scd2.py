from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd

HIGH_DATE = pd.Timestamp("9999-12-31")
TRACKED_ATTRS = ["ScopeTier", "MonthlyFeeNgn", "SLA_Tier"]


def _to_date(v) -> pd.Timestamp:
    return pd.to_datetime(v).normalize()


def initial_load(source: pd.DataFrame, initial_date) -> pd.DataFrame:
    d = _to_date(initial_date)
    src = source.copy()
    src["EffectiveDate"] = src["EffectiveDate"].apply(_to_date)
    first = (
        src[src["EffectiveDate"] <= d]
        .sort_values(["ContractID", "EffectiveDate"])
        .drop_duplicates("ContractID", keep="last")
        .reset_index(drop=True)
    )
    dim = pd.DataFrame(
        {
            "ContractSK": range(1, len(first) + 1),
            "ContractID": first["ContractID"],
            "ScopeTier": first["ScopeTier"],
            "MonthlyFeeNgn": first["MonthlyFeeNgn"],
            "SLA_Tier": first["SLA_Tier"],
            "ValidFrom": first["EffectiveDate"],
            "ValidTo": HIGH_DATE,
            "IsCurrent": True,
            "ChangeReason": first["ChangeReason"],
        }
    )
    return dim


def apply_change(dim: pd.DataFrame, change: dict) -> pd.DataFrame:
    change_date = _to_date(change["EffectiveDate"])
    cid = change["ContractID"]
    dim = dim.copy()
    current_mask = (dim["ContractID"] == cid) & (dim["IsCurrent"])
    if not current_mask.any():
        new_sk = int(dim["ContractSK"].max() + 1)
        new_row = {
            "ContractSK": new_sk,
            "ContractID": cid,
            "ScopeTier": change["ScopeTier"],
            "MonthlyFeeNgn": change["MonthlyFeeNgn"],
            "SLA_Tier": change["SLA_Tier"],
            "ValidFrom": change_date,
            "ValidTo": HIGH_DATE,
            "IsCurrent": True,
            "ChangeReason": change.get("ChangeReason", "New member"),
        }
        return pd.concat([dim, pd.DataFrame([new_row])], ignore_index=True)

    cur = dim.loc[current_mask].iloc[0]
    same_attrs = all(cur[a] == change[a] for a in TRACKED_ATTRS)
    if same_attrs:
        return dim.reset_index(drop=True)

    if change_date <= pd.Timestamp(cur["ValidFrom"]).normalize():
        raise ValueError(
            f"Out-of-order change for {cid}: {change_date.date()} <= current ValidFrom {cur['ValidFrom']}"
        )

    # Close current record: validity ends the day before the new version starts (inclusive end)
    close_date = change_date - pd.Timedelta(days=1)
    dim.loc[current_mask, "ValidTo"] = close_date
    dim.loc[current_mask, "IsCurrent"] = False

    new_sk = int(dim["ContractSK"].max() + 1)
    new_row = {
        "ContractSK": new_sk,
        "ContractID": cid,
        "ScopeTier": change["ScopeTier"],
        "MonthlyFeeNgn": change["MonthlyFeeNgn"],
        "SLA_Tier": change["SLA_Tier"],
        "ValidFrom": change_date,
        "ValidTo": HIGH_DATE,
        "IsCurrent": True,
        "ChangeReason": change.get("ChangeReason", "Change"),
    }
    return pd.concat([dim, pd.DataFrame([new_row])], ignore_index=True).reset_index(drop=True)


def build_from_events(source: pd.DataFrame) -> pd.DataFrame:
    src = source.copy()
    src["EffectiveDate"] = src["EffectiveDate"].apply(_to_date)
    src = src.sort_values(["EffectiveDate", "ContractID"]).reset_index(drop=True)
    initial_date = src["EffectiveDate"].min()
    dim = initial_load(src, initial_date)
    for _, row in src[src["EffectiveDate"] > initial_date].iterrows():
        dim = apply_change(dim, row.to_dict())
    return dim


def lookup_as_of(dim: pd.DataFrame, business_key: str, on_date) -> dict | None:
    d = _to_date(on_date)
    m = (dim["ContractID"] == business_key) & (dim["ValidFrom"] <= d) & (dim["ValidTo"] >= d)
    matches = dim.loc[m]
    if len(matches) == 0:
        return None
    if len(matches) > 1:
        raise ValueError(f"Ambiguous SCD2 lookup for {business_key} on {d.date()}: {len(matches)} rows")
    r = matches.iloc[0]
    return {
        "ContractSK": int(r["ContractSK"]),
        "ContractID": r["ContractID"],
        "ScopeTier": r["ScopeTier"],
        "MonthlyFeeNgn": float(r["MonthlyFeeNgn"]),
        "SLA_Tier": r["SLA_Tier"],
        "ValidFrom": r["ValidFrom"].strftime("%Y-%m-%d"),
        "ValidTo": r["ValidTo"].strftime("%Y-%m-%d"),
    }


def current_lookup(dim: pd.DataFrame) -> pd.DataFrame:
    return dim[dim["IsCurrent"]].sort_values("ContractID").reset_index(drop=True)


def facts_with_historical_dimension(dim: pd.DataFrame, facts: pd.DataFrame) -> pd.DataFrame:
    out = []
    for _, f in facts.iterrows():
        hit = lookup_as_of(dim, f["ContractID"], f["InvoiceDate"])
        row = f.to_dict()
        row["ContractSK"] = hit["ContractSK"] if hit else None
        row["ScopeTier"] = hit["ScopeTier"] if hit else None
        row["SLA_Tier"] = hit["SLA_Tier"] if hit else None
        out.append(row)
    return pd.DataFrame(out)


def validate_scd2(dim: pd.DataFrame) -> dict:
    # 1. Current record uniqueness
    current_counts = dim[dim["IsCurrent"]].groupby("ContractID").size()
    bad_current = int((current_counts > 1).sum())
    # business keys that have rows must have exactly one current row (unless expired all, not used here)
    total_keys = dim["ContractID"].nunique()
    missing_current = int(total_keys - len(current_counts))
    # 2. Overlapping validity periods
    overlaps = 0
    for cid, g in dim.groupby("ContractID"):
        g = g.sort_values("ValidFrom").reset_index(drop=True)
        for i in range(len(g) - 1):
            if g.loc[i, "ValidTo"] >= g.loc[i + 1, "ValidFrom"]:
                overlaps += 1
    # 3. Surrogate key uniqueness
    sk_dup = int(dim["ContractSK"].duplicated().sum())
    return {
        "overlap_pairs": overlaps,
        "duplicate_surrogate_keys": sk_dup,
        "business_keys_with_multiple_current": bad_current,
        "business_keys_missing_current": missing_current,
        "passed": overlaps == 0 and sk_dup == 0 and bad_current == 0 and missing_current == 0,
    }
