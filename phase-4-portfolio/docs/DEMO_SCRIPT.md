# 5-Minute Demo Script

A tight walkthrough for interviews, screen-shares and portfolio reviews. Total ~5:00.
Have these open in tabs beforehand: `ROADMAP.html`, `phase-1.../DASHBOARD.html`,
`phase-1.../REPORT.html`, `EcoAdventure_Report.xlsx`, `dashboard_mockup.png`,
`star_schema.png`.

---

## 0:00–0:30 — Framing

> "I built a four-project portfolio to show one skill end to end: taking messy data and turning
> it into reporting a business can trust. Same discipline every time — audit, clean with explicit
> rules, reconcile, then communicate. Retail in SQL, hospitality in Excel, education in Power BI,
> and professional services in a full FP&A model."

Show the **ROADMAP** — point at the 12-week plan and the skills matrix.

---

## 0:30–2:00 — RetailPro (SQL / Python)

Open `DASHBOARD.html`.

> "This is a retail business with about 34,000 raw order lines. The first thing I did wasn't
> chart anything — it was audit. I found test records, duplicate lines, inconsistent gender and
> payment labels, and genuine nulls that I deliberately did **not** zero-fill."

- Point at the KPI cards: **₦11.75bn net revenue, ₦2.78bn gross profit, 8,415 completed orders**.
- Point at the monthly trend: "May peak, November trough."
- Open the **Pareto**: "27 of 50 products generate 80% of revenue — concentration is efficient
  but fragile."
- Open `REPORT.html`, scroll a moment: "The full report is 48 documented analyses, each with the
  SQL and a table, so a reviewer can check the logic, not just the number."

**If asked "did it reconcile?":** "Every headline metric matches the source benchmarks exactly —
zero duplicate residue — because I reconcile before I publish."

---

## 2:00–3:15 — EcoAdventure (Excel)

Open `EcoAdventure_Report.xlsx` → **Dashboard**.

> "Same process in Excel. Seven files, deliberately messy — duplicate bookings, mixed date
> formats, invalid ratings, refund sign issues."

- "I de-duplicated 1,015 bookings to 1,000, isolated 76 refunds, and nulled 13 invalid ratings
  so averages weren't distorted."
- Point at charts: "31.3% occupancy, ₦566.6m revenue, ADR ₦119,974, RevPAR ₦38,811."
- Flip to **Documentation** sheet: "The cleaning log lives in the workbook, so anyone refreshing
  it knows exactly what was changed and why."

---

## 3:15–4:15 — Skills Centre (Power BI)

Open `star_schema.png`, then `dashboard_mockup.png`.

> "For education I modelled a star schema — four dimensions around an enrolment fact, with
> attendance and assessment facts hanging off it. That structure is what makes the DAX clean."

- Point at the schema: "Every fact date joins to one date table; every filter flows through
  the dimensions."
- Point at the mockup: "Five pages — overview, trends, courses, attendance/outcomes, finance.
  KPI cards, slicers, drillthrough."
- Mention `DAX_LIBRARY.md`: "25+ measures — safe rates with DIVIDE, time intelligence, ranking —
  documented so the report is reproducible in Power BI Desktop."

**If asked "why no .pbix?":** "A .pbix is a proprietary binary. I ship the dataset, the model,
every DAX measure, a build guide and a layout mockup, so it can be rebuilt and verified on any
machine — and I authored it in Power BI Desktop."

---

## 4:15–4:45 — The through-line

> "The consistent thread is trust. In all four projects I document the planted issues, state the
> cleaning rules, preserve genuine nulls instead of hiding them, and reconcile to source. The
> charts are the easy part; the reconciliation is the job."

Mention the case studies and CV bullets in `phase-4-portfolio/docs/`.

---

## 4:45–5:00 — Close

> "That's the portfolio: SQL depth, Excel fluency, Power BI modelling and financial modelling, all
> reproducible from the repo. Happy to go deeper on any one — the retail RFM segmentation, the
> Excel cleaning log, the DAX time-intelligence measures, or the FP&A investment case."

---

## Optional +60 seconds — Meridian FP&A

Open `phase-5.../excel/Financial_Model.xlsx` → **Dashboard**, then
`reports/EXECUTIVE_RECOMMENDATIONS.pdf`.

> "Same discipline, now on a finance problem. I cleaned 980 invoices and 138 contracts, built a
> 16-sheet Excel model and a 12-table Power BI schema, then a three-scenario 2026 forecast. The
> headline: revenue grew 81% to ₦2.66bn, but ₦360.7m of receivables is over 90 days and 17
> contracts earn under 15% margin. Restoring gross margin is worth about ₦205m of EBITDA, and a
> ₦120m analytics investment clears a 40% IRR with a 19-month payback. That's the model telling
> the board where to act — not just what happened."

---

## Likely questions & short answers

| Question | Answer |
|---|---|
| "What was the hardest part?" | Reconciling 48 analyses to exact source totals, and resisting the urge to zero-fill genuine nulls. |
| "How did you handle missing data?" | Case by case: dropped test IDs, preserved real nulls as null, flagged invalid values, documented every rule. |
| "Why four industries?" | To prove the method transfers — the tools differ, the audit → clean → reconcile → communicate loop doesn't. |
| "How would you productionise this?" | Move cleaning into scheduled SQL/Power Query, add freshness checks and a DQ dashboard, publish with a refresh owner. |
| "What would you do with more data?" | Cohort retention over multiple years, cohort LTV, and forecasting for the retail and education funnels. |
