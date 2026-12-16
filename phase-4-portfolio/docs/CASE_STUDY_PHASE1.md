# Case Study — RetailPro Sales & Profitability Analysis

**Industry:** Retail · **Stack:** T-SQL, Python/pandas, Plotly, Excel
**Scope:** 33,951 raw order lines → 48 analyses across 50 products, 5 branches, 1,000 customers

---

## The problem

RetailPro had four years of order data spread across staging tables and no single source of
truth. Leadership could not answer basic commercial questions — which products and categories
drive profit, which branches underperform, who the high-value customers are, and where
discounting and returns erode margin — because the raw data contained test records, duplicate
lines, inconsistent labels and a mix of valid and invalid nulls.

## The approach

1. **Audit & stage.** Loaded six raw files into a staging schema, profiled row counts, key
   uniqueness and null patterns, and reconciled against the source documentation.
2. **Clean with explicit rules.** Dropped test `OrderDetailID 999999`, kept genuine discount
   nulls as null (never zero-filled), standardised gender (`F/female → Female`) and payment
   labels (`bank transfer → Bank Transfer`), and preserved three genuinely blank cities
   (relabelled "Unknown City" at report time).
3. **Model.** Built a reporting view (`rpt.vw_SalesLines`) joining orders, lines, products,
   customers and branches, with **Completed** orders as the revenue basis and Pending/Cancelled/
   Returned reported separately as exposure.
4. **Analyse.** Ran 48 business questions in four blocks: KPIs & trends, product/category/branch,
   customer RFM & cohorts, and returns/discounts/Pareto — each with a SQL query and a chart.
5. **Reconcile.** Matched every headline figure to the benchmark totals before publishing.

## Results

| Metric | Value |
|---|---|
| Raw order lines staged | 33,951 |
| Trusted sales lines | 19,310 |
| Completed orders | 8,415 |
| Gross revenue | ₦12,161,029,417.52 |
| Discounts | ₦414,262,166.24 |
| **Net revenue** | **₦11,746,767,251.28** |
| Gross profit | ₦2,784,574,550.09 |
| Average order value | ₦1,395,931.94 |
| Duplicate residual after load | 0 |

**Findings**

- **27 of 50 products generate 80% of revenue** — a classic Pareto concentration worth protecting.
- **Top products:** GameSphere Console 01 (₦555.7m), Orbit Mini 04 (₦492.6m), SoundWave Speaker 02 (₦489.3m).
- **Top categories:** Personal Care 14.40%, Computers & Accessories 14.18%, Mobile Phones 13.95%.
- **Branches:** Lagos (₦3.40bn) leads Abuja (₦2.13bn) and Port Harcourt (₦1.87bn).
- **Seasonality:** May peak ₦1.06bn vs November trough ₦0.90bn.
- **Risk:** Gaming & Entertainment has the highest return rate (3.30%); Maiduguri the highest
  cancellation rate (5.84%) — both point to fulfilment and credit-control actions.

## Impact

The analysis gives RetailPro a reconciled revenue baseline, a ranked product/category portfolio,
a customer segmentation (RFM: 161 Champions, 250 Loyal, 189 At Risk) and a clear shortlist of
margin and retention actions — replacing scattered spreadsheets with one auditable view.

## Skills demonstrated

Data quality auditing · advanced SQL (joins, CTEs, window functions, RFM) · pandas ETL ·
Pareto/cohort analysis · reconciliation discipline · executive reporting and dashboarding.

→ Full report: `phase-1-sql-retail/REPORT.html` · Dashboard: `phase-1-sql-retail/DASHBOARD.html`
