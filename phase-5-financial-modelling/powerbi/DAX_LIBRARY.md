# DAX Library — Meridian Advisory Partners

Copy these measures into Power BI Desktop. Create a dedicated **`_Measures`** table
(Modeling → New table: `_Measures = {BLANK()}`) and keep every measure there so the
field list stays clean.

All expected values in this file reconcile to `../outputs/summary.json` and
`../excel/Financial_Model.xlsx`.

---

## 1. Date table

`DimDate.csv` already covers **2024-01-01 → 2026-12-31** (1,096 rows). After loading:

1. Select `DimDate[Date]` → **Table tools → Mark as date table**.
2. Sort `DimDate[MonthName]` by `DimDate[Month]`.

Optional calculated version if you prefer to generate it in DAX:

```dax
DimDate =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2024, 1, 1 ), DATE ( 2026, 12, 31 ) ),
    "Year",        YEAR ( [Date] ),
    "Quarter",     "Q" & QUARTER ( [Date] ),
    "Month",       MONTH ( [Date] ),
    "MonthName",   FORMAT ( [Date], "MMM" ),
    "YearMonth",   FORMAT ( [Date], "YYYY-MM" ),
    "MonthIndex",  ( YEAR ( [Date] ) - 2024 ) * 12 + MONTH ( [Date] ),
    "IsForecast",  IF ( YEAR ( [Date] ) = 2026, 1, 0 )
)
```

---

## 2. Core P&L measures

```dax
Revenue = SUM ( FactInvoices[Amount] )
```

```dax
Revenue CY2025 = CALCULATE ( [Revenue], DimDate[Year] = 2025 )
```

```dax
Revenue CY2024 = CALCULATE ( [Revenue], DimDate[Year] = 2024 )
```

```dax
Direct Cost = SUM ( FactContractCosts[TotalDirectCost] )
```

```dax
Direct Cost (ex-outliers) =
CALCULATE ( [Direct Cost], FactContractCosts[CostOutlier] = 0 )
```

```dax
Gross Profit = [Revenue] - [Direct Cost (ex-outliers)]
```

```dax
Gross Margin % = DIVIDE ( [Gross Profit], [Revenue] )
```

```dax
OpEx = SUM ( FactOpex[Actual] )
```

```dax
Bad Debt =
CALCULATE ( [Revenue], FactInvoices[Status] = "WrittenOff" )
```

```dax
EBITDA = [Gross Profit] - [OpEx] - [Bad Debt]
```

```dax
EBITDA Margin % = DIVIDE ( [EBITDA], [Revenue] )
```

```dax
Gross Profit CY2025 = CALCULATE ( [Gross Profit], DimDate[Year] = 2025 )
```

```dax
Gross Margin % CY2025 = DIVIDE ( [Gross Profit CY2025], [Revenue CY2025] )
```

```dax
EBITDA CY2025 = CALCULATE ( [EBITDA], DimDate[Year] = 2025 )
```

```dax
EBITDA Margin % CY2025 = DIVIDE ( [EBITDA CY2025], [Revenue CY2025] )
```

> **Model note:** `FactInvoices` and `FactContractCosts` both relate to `DimDate`
> and `DimContracts`. Filtering a page to **2024–2025** reproduces the monthly P&L;
> unfiltered totals include 2026 billings from contracts that run past year-end.

---

## 3. Time intelligence

```dax
Revenue PM = CALCULATE ( [Revenue], DATEADD ( DimDate[Date], -1, MONTH ) )
```

```dax
Revenue MoM % = DIVIDE ( [Revenue] - [Revenue PM], [Revenue PM] )
```

```dax
Revenue YTD = TOTALYTD ( [Revenue], DimDate[Date] )
```

```dax
Revenue TTM =
CALCULATE (
    [Revenue],
    DATESBETWEEN ( DimDate[Date], DATE ( 2025, 1, 1 ), DATE ( 2025, 12, 31 ) )
)
```

---

## 4. Cash & working capital

```dax
Collections = SUM ( FactCashFlow[Collections] )
```

```dax
Net Cash Flow = SUM ( FactCashFlow[NetCashFlow] )
```

```dax
Cash Balance =
CALCULATE (
    SUM ( FactCashFlow[CashBalance] ),
    LASTNONBLANK ( DimDate[Date], SUM ( FactCashFlow[CashBalance] ) )
)
```

```dax
DSO =
AVERAGEX (
    FILTER (
        FactInvoices,
        FactInvoices[IsPaid] = 1 && NOT ISBLANK ( FactInvoices[DaysToPay] )
    ),
    MAX ( FactInvoices[DaysToPay], 0 )
)
```

```dax
AR Outstanding =
VAR cutoff = DATE ( 2025, 12, 31 )
RETURN
    CALCULATE (
        SUM ( FactInvoices[Amount] ),
        REMOVEFILTERS ( DimDate ),
        FactInvoices[InvoiceDate] <= cutoff,
        FactInvoices[Status] <> "WrittenOff",
        OR ( ISBLANK ( FactInvoices[PaidDate] ), FactInvoices[PaidDate] > cutoff )
    )
```

```dax
Overdue AR =
VAR cutoff = DATE ( 2025, 12, 31 )
RETURN
    CALCULATE (
        SUM ( FactInvoices[Amount] ),
        REMOVEFILTERS ( DimDate ),
        FactInvoices[Status] <> "WrittenOff",
        FactInvoices[InvoiceDate] + FactInvoices[PaymentTermsDays] < cutoff,
        OR ( ISBLANK ( FactInvoices[PaidDate] ), FactInvoices[PaidDate] > cutoff )
    )
```

```dax
AR Days = DIVIDE ( [AR Outstanding], DIVIDE ( [Revenue CY2025], 365 ) )
```

```dax
AR Bucket =
VAR cutoff = DATE ( 2025, 12, 31 )
VAR dueDate = FactInvoices[InvoiceDate] + FactInvoices[PaymentTermsDays]
VAR overdueDays = DATEDIFF ( dueDate, cutoff, DAY )
RETURN
    SWITCH (
        TRUE (),
        FactInvoices[Status] = "WrittenOff", "Written off",
        overdueDays <= 0, "Current",
        overdueDays <= 30, "1-30",
        overdueDays <= 60, "31-60",
        overdueDays <= 90, "61-90",
        "90+"
    )
```

> Put `AR Bucket` on the **Rows** of a matrix and an open-invoice amount measure
> (or `SUM ( FactInvoices[Amount] )` filtered to open invoices) on **Values**.

---

## 5. Contract & client profitability

```dax
Valid Contracts =
CALCULATE ( COUNTROWS ( DimContracts ), DimContracts[IsValid] = 1 )
```

```dax
Active Clients = DISTINCTCOUNT ( FactInvoices[ClientID] )
```

```dax
Avg Contract Margin =
AVERAGEX (
    FILTER ( VALUES ( DimContracts[ContractID] ), [Revenue] > 0 ),
    DIVIDE ( [Gross Profit], [Revenue] )
)
```

```dax
Low Margin Contracts =
COUNTROWS (
    FILTER (
        VALUES ( DimContracts[ContractID] ),
        [Revenue] > 0 && DIVIDE ( [Gross Profit], [Revenue] ) < 0.15
    )
)
```

```dax
Loss-Making Contracts =
COUNTROWS (
    FILTER ( VALUES ( DimContracts[ContractID] ), [Gross Profit] < 0 )
)
```

```dax
Revenue per Client = DIVIDE ( [Revenue], [Active Clients] )
```

```dax
Top 20% Client Revenue Share =
VAR clientRev =
    ADDCOLUMNS ( VALUES ( DimClients[ClientID] ), "@rev", [Revenue] )
VAR ranked =
    ADDCOLUMNS ( clientRev, "@rank", RANKX ( clientRev, [@rev], , DESC ) )
VAR n = COUNTROWS ( ranked )
VAR topN = ROUNDUP ( n * 0.2, 0 )
RETURN
    DIVIDE (
        SUMX ( FILTER ( ranked, [@rank] <= topN ), [@rev] ),
        SUMX ( ranked, [@rev] )
    )
```

```dax
Clients Covering 80% =
VAR total = [Revenue]
VAR t =
    FILTER (
        ADDCOLUMNS ( VALUES ( DimClients[ClientID] ), "@rev", [Revenue] ),
        [@rev] > 0
    )
VAR ranked =
    ADDCOLUMNS ( t, "@rank", RANKX ( t, [@rev], , DESC, DENSE ) )
VAR result =
    MINX (
        FILTER (
            ranked,
            SUMX ( FILTER ( ranked, [@rank] <= EARLIER ( [@rank] ) ), [@rev] )
                >= 0.8 * total
        ),
        [@rank]
    )
RETURN
    result
```

> Evaluate the last two measures on an **unfiltered portfolio page** (no date
> slicer). Expected: **40.75%** and **32** clients.

---

## 6. Budget variance

```dax
Budget Revenue = SUM ( FactBudget[BudgetRevenue] )
```

```dax
Revenue Variance = [Revenue] - [Budget Revenue]
```

```dax
Revenue Variance % = DIVIDE ( [Revenue Variance], [Budget Revenue] )
```

```dax
Opex Budget = SUM ( FactOpex[Budget] )
```

```dax
Opex Variance = [OpEx] - [Opex Budget]
```

```dax
Opex Variance % = DIVIDE ( [Opex Variance], [Opex Budget] )
```

```dax
Opex Status = IF ( [Opex Variance] <= 0, "Favourable", "Unfavourable" )
```

> Filter the actuals page to **2024–2025**; the 2026 budget rows do not exist in
> `FactBudget`, so an unfiltered variance would compare 2026 actuals with zero budget.

---

## 7. Forecast & scenarios

```dax
Forecast Revenue (Base) =
CALCULATE ( SUM ( FactForecast[Revenue] ), DimScenario[Scenario] = "Base" )
```

```dax
Forecast EBITDA (Base) =
CALCULATE ( SUM ( FactForecast[EBITDA] ), DimScenario[Scenario] = "Base" )
```

```dax
Forecast Cash Dec 2026 (Base) =
CALCULATE (
    SUM ( FactForecast[CashBalance] ),
    DimScenario[Scenario] = "Base",
    FactForecast[MonthDate] = DATE ( 2026, 12, 1 )
)
```

```dax
Forecast Growth % =
DIVIDE ( [Forecast Revenue (Base)], [Revenue CY2025] ) - 1
```

```dax
Forecast Revenue (Selected) = SUM ( FactForecast[Revenue] )
```

```dax
Forecast EBITDA (Selected) = SUM ( FactForecast[EBITDA] )
```

> Use `DimScenario[Scenario]` as a slicer with **Forecast Revenue (Selected)** and
> **Forecast EBITDA (Selected)** for the interactive scenario page. The `(Base)`
> variants are for fixed KPI cards and validation.

---

## 8. Break-even & investment appraisal

```dax
Fixed Costs CY2025 =
CALCULATE ( [OpEx] + [Bad Debt], DimDate[Year] = 2025 )
```

```dax
Break-Even Revenue =
DIVIDE ( [Fixed Costs CY2025], [Gross Margin % CY2025] )
```

```dax
Margin of Safety =
DIVIDE ( [Revenue CY2025] - [Break-Even Revenue], [Revenue CY2025] )
```

```dax
Investment = 120000000
```

```dax
Incremental Annual GP = 180000000 * 0.42
```

```dax
Payback Months = DIVIDE ( [Investment], [Incremental Annual GP] ) * 12
```

```dax
ROI 3 Year = DIVIDE ( 3 * [Incremental Annual GP] - [Investment], [Investment] )
```

```dax
NPV 18% =
    - [Investment]
    + [Incremental Annual GP] / POWER ( 1.18, 1 )
    + [Incremental Annual GP] / POWER ( 1.18, 2 )
    + [Incremental Annual GP] / POWER ( 1.18, 3 )
```

```dax
IRR =
IRR ( { -120000000, 75600000, 75600000, 75600000 } )
```

> `IRR` returns a decimal — format as **Percentage (2 dp)**. If your Power BI
> version does not expose `IRR`, use `XIRR` with dated cash flows or keep the
> validated value (40.08%) as a static annotation.

---

## 9. Market & competition

```dax
TAM 2025 = SUM ( DimServiceLine[MarketSize2025] )
```

```dax
Our Revenue 2025 = CALCULATE ( [Revenue], DimDate[Year] = 2025 )
```

```dax
Market Share % = DIVIDE ( [Our Revenue 2025], [TAM 2025] )
```

```dax
Weighted Market Growth =
DIVIDE (
    SUMX (
        DimServiceLine,
        DimServiceLine[MarketSize2025] * DimServiceLine[GrowthPct]
    ),
    [TAM 2025]
)
```

```dax
HHI = SUMX ( DimCompetitor, DimCompetitor[MarketSharePct] ^ 2 )
```

---

## 10. Format strings

| Measure type | Format |
|---|---|
| Revenue, cost, profit, cash, AR, TAM | `₦#,##0` |
| Margins, growth, ROI, IRR, MoS | `0.0%` |
| DSO, AR days | `0.0` |
| Payback months | `0.00` |
| HHI | `0.00` |
| Counts | `#,##0` |

---

## 11. Validation checklist

Build the model, add the measures, then check these against `summary.json`.
Use a page filter of **Year = 2024 or 2025** for the actuals measures.

| Measure | Expected |
|---|---|
| Revenue CY2024 | ₦1,467,826,846 |
| Revenue CY2025 | ₦2,663,148,406 |
| Revenue (2024–2025 total) | ₦4,130,975,252 |
| Gross Profit CY2025 | ₦860,318,105 |
| Gross Margin % CY2025 | 32.30% |
| EBITDA CY2025 | ₦385,292,376 |
| EBITDA Margin % CY2025 | 14.47% |
| OpEx CY2025 | ₦416,967,000 |
| Bad Debt CY2025 | ₦58,058,729 |
| Cash Balance (Dec 2025) | ₦349,131,974 |
| DSO | 79.33 days |
| AR Outstanding | ₦682,900,972 |
| Overdue AR | ₦487,062,836 |
| AR Days | 93.60 |
| Valid Contracts | 138 |
| Active Clients | 56 |
| Avg Contract Margin | 34.07% |
| Low Margin Contracts | 17 |
| Top 20% Client Revenue Share | 40.75% |
| Clients Covering 80% | 32 |
| Revenue Variance (2024–25) | −₦140,424,748 |
| Opex Variance | −₦10,491,000 |
| Break-Even Revenue | ₦1,470,460,758 |
| Margin of Safety | 44.78% |
| Payback Months | 19.05 |
| ROI 3 Year | 89.00% |
| NPV 18% | ₦44,375,033 |
| IRR | 40.08% |
| Forecast Revenue (Base) | ₦2,970,658,241 |
| Forecast EBITDA (Base) | ₦280,723,933 |
| Forecast Cash Dec 2026 (Base) | ₦447,123,620 |
| TAM 2025 | ₦44,900,000,000 |
| Market Share % | 5.93% |
| Weighted Market Growth | 12.74% |
| HHI | 288.09 |

If a number is off, check the relationship direction and whether the visual is
filtered to the right year(s). The most common cause is a missing `DimDate` filter
on a lifetime portfolio measure.
