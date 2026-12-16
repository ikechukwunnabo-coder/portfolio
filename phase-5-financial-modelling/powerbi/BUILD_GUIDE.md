# Power BI Build Guide — Meridian Advisory Partners

A step-by-step recipe to reproduce the Phase 5 FP&A report in **Power BI Desktop**
from the twelve CSVs in `data/`. Expected build time: ~90–120 minutes.

> **Why a guide and not a `.pbix`?** `.pbix` is a proprietary binary. This pack ships
> the full star schema, every DAX measure, the relationship map, a layout mockup and
> a validation checklist so the report can be authored and verified in Power BI
> Desktop on any machine.

---

## 0. Prerequisites

- Power BI Desktop (Microsoft Store app is fine — confirmed installed on the build machine).
- The twelve CSVs in `phase-5-financial-modelling/powerbi/data/`.
- `DAX_LIBRARY.md` open in a second window for copy/paste.
- `star_schema.png` and `dashboard_mockup.png` open as visual references.

| File | Rows | Grain |
|---|---:|---|
| DimClients.csv | 64 | one row per client |
| DimContracts.csv | 140 | one row per contract (2 zero-value, flagged) |
| DimDate.csv | 1,096 | one row per day, 2024–2026 |
| DimServiceLine.csv | 6 | one row per service line |
| DimCompetitor.csv | 8 | one row per competitor incl. Meridian |
| DimScenario.csv | 3 | Base / Best / Worst forecast scenarios |
| FactInvoices.csv | 980 | one row per cleaned invoice |
| FactContractCosts.csv | 1,533 | one row per contract-month cost record |
| FactOpex.csv | 144 | one row per month × category |
| FactBudget.csv | 24 | one row per month |
| FactCashFlow.csv | 24 | one row per month |
| FactForecast.csv | 36 | scenario × month, 2026 |

---

## 1. Load the data

1. **Home → Get data → Text/CSV** and load each file one at a time, or
   **Get data → Folder** pointed at `powerbi/data/` and **Combine**.
2. In each preview click **Transform Data** (not Load) so cleaning happens in Power Query.
3. Confirm the twelve tables above appear with the expected row counts.

---

## 2. Clean in Power Query

The CSVs are already model-ready, so cleaning is mostly data typing. Apply these steps.

### 2.1 Dimensions
- `DimDate[Date]`, `DimContracts[StartDate]`, `DimContracts[EndDate]` → **Date**.
- `DimContracts[IsValid]`, `DimDate[IsForecast]` → **Whole Number**.
- `DimCompetitor[IsUs]` → **Whole Number**; `MarketSharePct`, `PricingIndex` → **Decimal Number**.
- `DimServiceLine[GrowthPct]` → **Decimal Number** (keep as a decimal, format as % in the model).
- Trim `ClientName`, `Industry`, `Segment`, `Region`, `ServiceLine`, `BillingModel`, `Status`.

### 2.2 Facts
- `FactInvoices[InvoiceDate]`, `FactInvoices[PaidDate]` → **Date**.
- `FactInvoices[Amount]` → **Decimal Number**; `IsPaid`, `PaymentTermsDays`, `DaysToPay` → **Whole Number**.
- `FactContractCosts[MonthDate]` → **Date**; cost columns → **Decimal Number**;
  `CostOutlier` → **Whole Number**.
- `FactOpex[MonthDate]` → **Date**; `Actual`, `Budget` → **Decimal Number**.
- `FactBudget[MonthDate]` → **Date**; `BudgetRevenue` → **Decimal Number**.
- `FactCashFlow[MonthDate]`, `FactForecast[MonthDate]` → **Date**.
- All forecast and cash-flow amounts → **Decimal Number**.

> **Do not** replace blank `PaidDate` values with a date — blanks are how open
> invoices are identified for AR.

Click **Close & Apply**.

---

## 3. Build the model

### 3.1 Relationships

Open **Model view** and create these relationships (all single-direction unless noted):

| From | To | Cardinality | Cross-filter |
|---|---|---|---|
| FactInvoices[ContractID] | DimContracts[ContractID] | Many-to-one | Single |
| FactInvoices[ClientID] | DimClients[ClientID] | Many-to-one | Single |
| FactInvoices[InvoiceDate] | DimDate[Date] | Many-to-one | Single |
| FactInvoices[PaidDate] | DimDate[Date] | Many-to-one | Single (inactive) |
| FactContractCosts[ContractID] | DimContracts[ContractID] | Many-to-one | Single |
| FactContractCosts[MonthDate] | DimDate[Date] | Many-to-one | Single |
| FactOpex[MonthDate] | DimDate[Date] | Many-to-one | Single |
| FactBudget[MonthDate] | DimDate[Date] | Many-to-one | Single |
| FactCashFlow[MonthDate] | DimDate[Date] | Many-to-one | Single |
| FactForecast[MonthDate] | DimDate[Date] | Many-to-one | Single |
| DimContracts[ClientID] | DimClients[ClientID] | Many-to-one | Single |
| DimContracts[ServiceLine] | DimServiceLine[ServiceLine] | Many-to-one | Single |
| FactForecast[Scenario] | DimScenario[Scenario] | Many-to-one | Single |

`DimCompetitor` stays **unrelated** — it powers a standalone market table/visual.

### 3.2 Mark the date table

Select `DimDate` → **Table tools → Mark as date table → Date**.
Sort `DimDate[MonthName]` by `DimDate[Month]`.

### 3.3 Create the measures table

Modeling → **New table**:

```dax
_Measures = { BLANK() }
```

Paste every measure from `DAX_LIBRARY.md` into `_Measures` and set the format strings
listed in §10 of that file.

### 3.4 Hide technical keys

In Model view, right-click and **Hide in report view**: all `*ID` columns in fact
tables, `DimDate[Month]`, `DimDate[MonthIndex]`, and `DimScenario[ScenarioID]`.

---

## 4. Report pages

The mockup (`dashboard_mockup.png`) shows the intended Executive page. Build five pages.

### Page 1 — Executive Overview

Page filter: `DimDate[Year]` is **2024** or **2025**.

| Visual | Fields / measures |
|---|---|
| 4 KPI cards | Revenue CY2025 · Gross Margin % CY2025 · EBITDA CY2025 · Cash Balance |
| Clustered column + line | Axis `DimDate[YearMonth]`; Column `Revenue`; Line `Budget Revenue` |
| Line chart | Axis `DimDate[YearMonth]`; Values `Gross Margin %`, `EBITDA Margin %` |
| Column + line (combo) | Axis `DimDate[YearMonth]`; Column `Net Cash Flow`; Line `Cash Balance` on secondary axis |
| Donut | Legend `DimServiceLine[ServiceLine]`; Values `Revenue` |
| Bar (top 10) | Axis `DimClients[ClientName]` (Top N = 10 by Revenue); Values `Revenue` |

Add a text box: *"2024–2025 actuals. Revenue is invoiced (accrual); cash uses collections."*

### Page 2 — Profitability

No date filter (lifetime portfolio view).

| Visual | Fields / measures |
|---|---|
| Matrix | Rows `DimServiceLine[ServiceLine]`; Values `Revenue`, `Gross Profit`, `Gross Margin %` |
| Bar | Axis `DimClients[Segment]`; Values `Revenue`, `Gross Margin %` |
| Histogram / column | Axis `DimContracts[ContractID]` is too granular — instead build a **calculated column** `Contract Margin Band` (see §5) and use it as the axis with `Valid Contracts` as values |
| Scatter | X `Revenue`, Y `Gross Margin %`, Details `DimContracts[ContractID]`, Size `Revenue` |
| Table | `DimContracts[ContractID]`, `DimClients[ClientName]`, `Revenue`, `Gross Profit`, `Gross Margin %`; filter `Gross Margin % < 0.15`; sort ascending by margin |
| Cards | `Valid Contracts` · `Avg Contract Margin` · `Low Margin Contracts` · `Top 20% Client Revenue Share` |

### Page 3 — Cash & Working Capital

Page filter: `DimDate[Year] = 2025` (for the flow visuals); AR cards are point-in-time.

| Visual | Fields / measures |
|---|---|
| KPI cards | `Cash Balance` · `DSO` · `AR Outstanding` · `Overdue AR` · `AR Days` |
| Line | Axis `DimDate[YearMonth]`; Values `Collections`, `Net Cash Flow` |
| Stacked column | Axis `DimDate[YearMonth]`; Values `Collections`, `Direct Cost`, `OpEx` |
| Matrix | Rows `FactInvoices[AR Bucket]`; Values `AR Outstanding` (or open invoice amount) |
| Table | `DimClients[ClientName]`, `AR Outstanding`, `Overdue AR`, `DSO`; sort by AR descending |

### Page 4 — Forecast & Investment

Page filter: `DimDate[Year] = 2026`.

| Visual | Fields / measures |
|---|---|
| Slicer | `DimScenario[Scenario]` (Base / Best / Worst) |
| Line | Axis `DimDate[YearMonth]`; Values `Forecast Revenue (Selected)` |
| Cards | `Forecast Revenue (Base)` · `Forecast EBITDA (Base)` · `Forecast Cash Dec 2026 (Base)` · `Forecast Growth %` |
| Column | Axis `DimScenario[Scenario]`; Values `Forecast Revenue (Selected)`, `Forecast EBITDA (Selected)` |
| KPI row (cards or table) | `Break-Even Revenue` · `Margin of Safety` · `Payback Months` · `ROI 3 Year` · `NPV 18%` · `IRR` |
| Line + reference line | Axis `DimDate[YearMonth]`; Value `Forecast Revenue (Selected)`; constant line at `Break-Even Revenue / 12` |

### Page 5 — Market & Clients

No date filter for TAM/HHI; `Our Revenue 2025` is fixed to 2025.

| Visual | Fields / measures |
|---|---|
| Cards | `TAM 2025` · `Market Share %` · `Weighted Market Growth` · `HHI` |
| Bar | Axis `DimServiceLine[ServiceLine]`; Values `Market Share %` |
| Table | `DimCompetitor[Competitor]`, `MarketSharePct`, `PricingIndex`, `Positioning`, `Strength`, `Weakness`; sort by share descending |
| Pareto (line + column) | Axis `DimClients[ClientName]`; Column `Revenue`; Line running % (create with a calculated column or use the Top 20% card) |

---

## 5. Helper calculated column (contract margin band)

On `DimContracts`:

```dax
Contract Margin Band =
VAR rev = [Revenue]
VAR gp = [Gross Profit]
VAR m = DIVIDE ( gp, rev )
RETURN
    SWITCH (
        TRUE (),
        rev <= 0, "No revenue",
        m < 0, "< 0%",
        m < 0.10, "0-10%",
        m < 0.15, "10-15%",
        m < 0.25, "15-25%",
        m < 0.35, "25-35%",
        "35%+"
    )
```

Use it as the axis of a column chart with `Valid Contracts` as values to reproduce
the margin-distribution chart from the Excel model.

---

## 6. Theme and formatting

Import `theme.json` (**View → Themes → Browse for themes**) or set colours manually:

| Role | Hex |
|---|---|
| Primary (teal) | `#0D7A6F` |
| Accent (ochre) | `#B26A1F` |
| Ink | `#1D232B` |
| Muted | `#5B6672` |
| Negative / alert | `#B23B3B` |
| Positive | `#2F7D4F` |
| Slate | `#2F4858` |
| Purple | `#7D5BA6` |
| Olive | `#8A9A5B` |

Formatting rules:
- Currency measures → `₦#,##0`; margins → `0.0%`; DSO/AR days → `0.0`.
- Turn off gridlines on KPI cards; keep light horizontal gridlines on charts.
- Add a text box footer on every page: *"Source: Meridian Finance star schema · 2024–2025 actuals, 2026 forecast."*

---

## 7. Validation

Build the measures, then check the table in `DAX_LIBRARY.md` §11 against
`../outputs/summary.json`. The highest-risk items:

| Check | Expected | If wrong |
|---|---|---|
| Revenue CY2025 | ₦2,663,148,406 | Date filter not applied, or invoices include 2026 |
| Gross Margin % CY2025 | 32.30% | Outlier costs not excluded |
| Cash Balance | ₦349,131,974 | `LASTNONBLANK` pattern missing |
| AR Outstanding | ₦682,900,972 | Blank `PaidDate` was replaced with a date |
| Avg Contract Margin | 34.07% | Date slicer active on the portfolio page |
| Forecast Cash Dec 2026 | ₦447,123,620 | Scenario not fixed to Base |
| HHI | 288.09 | Competitor shares stored as decimals instead of percent |

---

## 8. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Revenue double-counts | Both `FactInvoices` and `FactContractCosts` joined directly to `DimClients` | Only `FactInvoices[ClientID]` should relate to `DimClients`; costs reach clients through `DimContracts` |
| Collections wrong | Active relationship uses `InvoiceDate` | Use the inactive `PaidDate` relationship with `USERELATIONSHIP` in a dedicated collections measure, or use `FactCashFlow[Collections]` |
| Budget variance huge | 2026 actuals compared with zero budget | Filter the page to 2024–2025 |
| AR changes with date slicer | Date filter applied to a point-in-time measure | `REMOVEFILTERS ( DimDate )` inside the AR measure |
| `IRR` not recognised | Older Power BI build | Use `XIRR` with dated cash flows, or annotate the validated 40.08% |
| Contract band blank | `Revenue` blank for zero-value contracts | Expected — zero-value contracts are flagged `IsValid = 0` and excluded from margin analysis |

---

## 9. Publishing notes

- **File → Save as** `Meridian_FPA.pbix` inside this folder (do not commit the binary
  unless you intend to ship it).
- **File → Publish** to a workspace, then schedule refresh if the CSVs are replaced
  by a database extract.
- Suggested RLS: `DimClients[AccountManager] = USERPRINCIPALNAME()` for account-manager
  views; directors see all.
- Optional: add a `Last Refresh` card using `MAX ( FactInvoices[InvoiceDate] )`.
