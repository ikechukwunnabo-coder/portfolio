# Meridian Advisory Partners — Data Dictionary

Synthetic FP&A dataset for the Phase 5 financial-modelling project.
Period: Jan 2024 – Dec 2025 (some contracts extend into 2026). Currency: NGN.

## Tables

| File | Grain | Rows | Key fields |
|---|---|---:|---|
| Clients.csv | one row per client | 64 | ClientID, ClientName, Industry, Segment, Region, CreditTermsDays, AccountManager |
| Contracts.csv | one row per contract | 140 | ContractID, ClientID, ServiceLine, BillingModel, StartDate, EndDate, ContractValue, DiscountPct, Status |
| Invoices.csv | one row per invoice | 995 raw / 980 clean | InvoiceID, ContractID, ClientID, InvoiceDate, Amount, Status, PaidDate, PaymentTermsDays |
| ContractCosts.csv | contract × month | 1,533 | ContractID, Month, DirectLabor, Subcontractor, Expenses, TotalDirectCost |
| Opex.csv | month × category | 144 | Month, Category, Actual, Budget |
| BudgetRevenue.csv | one row per month | 24 | Month, BudgetRevenue |
| Market.csv | one row per service line | 6 | ServiceLine, MarketSize2025, GrowthPct, OurRevenue2025, SharePct |
| Competitors.csv | one row per competitor | 7 | Competitor, MarketSharePct, PricingIndex, Positioning, Strength, Weakness |

## Definitions

- **Revenue (billings)** = sum of invoice amounts by invoice date (accrual).
- **Collections** = invoices with status Paid, by PaidDate.
- **Direct cost** = DirectLabor + Subcontractor + Expenses per contract-month.
- **Gross profit** = Revenue − Direct cost. **Gross margin** = Gross profit ÷ Revenue.
- **EBITDA** = Gross profit − OPEX − Bad debt (written-off invoices).
- **DSO** = average days between InvoiceDate and PaidDate for paid invoices.
- **Break-even revenue** = annual fixed costs ÷ gross margin %.
- **Budget variance** = Actual − Budget; favourable when revenue is above budget or cost below.

## Planted data-quality issues

1. 10 duplicate invoices (new InvoiceID, identical amounts/dates).
2. 5 negative invoice amounts (credit-note errors).
3. 6 client industry labels in upper case.
4. 2 contracts with zero value.
5. 3 extreme outlier cost rows (generator multiplies normal cost by 9).
6. Mixed invoice/paid date formats (`YYYY-MM-DD` and `DD/MM/YYYY`).
7. Missing `PaidDate` for outstanding and written-off invoices.

## Cleaning rules

- Parse dates with mixed formats (`format="mixed", dayfirst=True`).
- Drop duplicate invoices on (ContractID, InvoiceDate, Amount, Status).
- Exclude negative amounts (log as credit-note errors).
- Normalise industry labels to title case.
- Exclude zero-value contracts from profitability.
- Flag costs where `TotalDirectCost > 4 × ExpectedMonthly`, with `ExpectedMonthly = NetValue × 60% ÷ DurationMonths`; keep the 3 flagged rows in the audit, but exclude them from margin calculations.
- Treat blank `PaidDate` as uncollected; derive Overdue from terms and invoice date.
