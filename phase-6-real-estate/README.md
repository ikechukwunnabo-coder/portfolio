# Phase 6 — Real Estate Sales & Profitability Analysis

**RealEstateAnalytics (SQL Server) — exported, analyzed, and dashboarded (Python/pandas)**

| | |
|---|---|
| **Industry** | Real estate / property sales |
| **Core stack** | SQL Server (source) + Python (pandas, matplotlib, Plotly, openpyxl) |
| **Period** | Listing/sale activity in `RealEstateAnalytics` (synthetic practice dataset) |
| **Currency** | USD |
| **Grain** | listing / sale / transaction-cost line |

## Business problem
The real-estate team needed one trustworthy view of listing outcomes, pricing, agent performance, and true sale profitability (after transaction and allocated property costs), with data-quality checks before reporting.

## Data (from SQL Server)
| Table | Rows |
|---|---:|
| DimDate | 731 |
| DimLocation | 12 |
| DimAgent | 20 |
| DimProperty | 250 |
| FactListing | 600 |
| FactSale | 360 |
| FactExpense | 750 |
| FactTransactionCost | 1,440 |

## Headline results (reconciled to `outputs/summary.json`)
| Metric | Value |
|---|---:|
| Listings / Sold / Active / Withdrawn | 600 / 360 / 120 / 120 |
| Sale close rate | 60.0% |
| Total revenue (closed sales) | $182,119,439.40 |
| Avg sale price | $505,887.33 |
| Avg sale-to-list | 99.50% |
| Avg days on market | 66.5 |
| Transaction costs | $17,301,346.91 |
| Allocated property expense | $502,275.00 |
| Gross profit | $164,315,817.49 |
| Profit margin | 90.22% |
| Data-quality issues | 0 (8 checks) |

## Deliverables
- `analysis/real_estate_pipeline.py` — exports logic reproduced from SQL, cleans/enriches, 10 analyses, charts, summary.
- `analysis/build_dashboard.py` — builds `DASHBOARD.html` + `DASHBOARD.xlsx`.
- `sql/analysis_views.sql` — core analysis queries (source-of-truth SQL).
- `outputs/results/q01-q10` CSVs, `outputs/charts/*.png`, `outputs/summary.json`.
- `DASHBOARD.html`, `DASHBOARD.xlsx`.

## Reproduce
```powershell
python analysis/real_estate_pipeline.py
python analysis/build_dashboard.py
```

## Notes
- Synthetic/practice dataset (from the `RealEstateAnalytics` SQL project in `ChatLog2.md`); not real market data.
- Profit = SalePrice - TransactionCosts - AllocatedPropertyExpense (property expense allocated across property sales). A fuller production model would separate operating/capital costs and taxes by policy.
- Source DB remains on local SQL Server (`RealEstateAnalytics`); CSV exports are the reproducible snapshot used by the pipeline.
