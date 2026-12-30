# SCD Type 2 Demonstration (Phase 5 — Contract Scope Dimension)

> **Scope limitation:** This SCD Type 2 implementation is demonstrated **only** for the contract commercial-scope dimension in Phase 5 (`scd2_demo`). It is not claimed as an SCD Type 2 feature of any other phase or of the core Meridian pipeline.

## Why SCD Type 2 here?
In consulting/FP&A, contracts change **scope, monthly fee and SLA tier** over time. With **Type 1** (overwrite), re-pricing or scope upgrades overwrite the old attributes, so historical invoices suddenly appear to belong to the *new* scope tier. With **Type 2**, each change creates a new dimension version while preserving old versions with explicit validity dates, so historical invoices map to the scope in effect on the invoice date.

## Schema
- **Business key:** `ContractID`
- **Surrogate key:** `ContractSK` (new integer per version)
- **Tracked attributes:** `ScopeTier`, `MonthlyFeeNgn`, `SLA_Tier`
- **Versioning metadata:** `ValidFrom` (inclusive), `ValidTo` (inclusive end date; `'9999-12-31'` for open current row), `IsCurrent` (`1` for current version, `0` otherwise)

## Model diagram
```mermaid
erDiagram
    DIM_CONTRACT_TERMS ||--o{ FACT_INVOICE_DEMO : "historical lookup by ContractID + ValidFrom..ValidTo"
    DIM_CONTRACT_TERMS {
        int ContractSK PK "surrogate key"
        string ContractID "business key"
        string ScopeTier
        decimal MonthlyFeeNgn
        string SLA_Tier
        date ValidFrom
        date ValidTo
        bit IsCurrent
        string ChangeReason
    }
    FACT_INVOICE_DEMO {
        string FactInvoiceNo PK
        string ContractID FK "business key"
        date InvoiceDate "determines dimension version"
        decimal InvoiceAmountNgn
    }
```

## Reproducible demonstration
Test dataset: `scd2/data/contracts_scd2_source.csv` (4 events for C-SCD2-001 across 2025 plus C-SCD2-002 unchanged) and `scd2/data/invoices_for_scd2_lookup.csv` (invoices dated Feb, Aug, Dec 2025).

| Step | Command / File |
|---|---|
| Python demo (no DB needed) | `python phase-5-financial-modelling/scd2/demo_scd2.py` (run from `scd2/` or add folder to `PYTHONPATH`) |
| T-SQL script (SQL Server) | `phase-5-financial-modelling/sql/06_scd2_contract_terms.sql` (creates `scd2_demo` schema only) |
| Outputs | `scd2/outputs/dim_contract_scd2.csv`, `current_contract_lookup.csv`, `historical_fact_lookup.csv`, `scd2_validation.json` |

Expected historical mapping:
- `INV-DEMO-001` (2025-02-15) -> **Standard** (initial version)
- `INV-DEMO-002` (2025-08-15) -> **Premium** (first change version)
- `INV-DEMO-003` (2025-12-15) -> **Enterprise** (second change version, current)

## Power BI modelling guidance
- Load `DimContractTerms` (SCD2 version) as a dimension and relate **facts to dimension on surrogate `ContractSK`** (look up `ContractSK` by invoice date in Power Query/ETL) **or** join by business key and use a DAX/relationship filter on `ValidFrom <= InvoiceDate <= ValidTo` via inactive/as-of measures.
- Keep a single fact relationship per active context; do not create an active many-to-many between `ContractID` business keys and SCD2 versions without a version bridge.
