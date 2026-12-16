# Data Analytics & FP&A Portfolio — Retail · Hospitality · Education · Professional Services

Five end-to-end projects spanning **SQL**, **Excel**, **Power BI**, **financial modelling** and
**professional presentation**, each taken from messy raw data to a decision-ready report with
reconciled numbers and documented assumptions.

> Synthetic data, real methods. Every figure in these projects is reproducible from the
> committed scripts.

## Start here

Open **[`index.html`](index.html)** for the portfolio hub. It links every phase from one page:
headline dashboards, reports, workbooks, model files, case studies and the roadmap.

---

## Projects at a glance

| # | Project | Industry | Stack | Headline result |
|---|---|---|---|---|
| 1 | **RetailPro Sales & Profitability Analysis** | Retail | SQL (T-SQL) · Python/pandas · Plotly · Excel | Reconciled **₦11.75bn** net revenue across **8,415** completed orders; 48 analyses |
| 2 | **EcoAdventure Resort — Revenue & Occupancy** | Hospitality | Excel · Power Query-style cleaning · pivots · native charts | **31.3%** occupancy, **₦566.6m** revenue, **15.4%** cancellation rate |
| 3 | **Northern Skills Training Centre — Learner Analytics** | Education | Power BI · DAX · star schema | **54.8%** completion, **80.1%** attendance, **74.6%** fee collection |
| 4 | **Portfolio Presentation Pack** | Personal brand | Case studies · CV · LinkedIn · demo script | Hireable narrative across four industries |
| 5 | **Meridian Advisory — FP&A Model & 2026 Plan** | Professional services | SQL · Excel · Power BI · Python · reports | **₦2.66bn** 2025 revenue, **32.3%** GM, **₦385.3m** EBITDA; 2026 forecast, NPV **+₦44.4m**, IRR **40.1%** |

---

## 1 · RetailPro — SQL Sales & Profitability

**Question:** Which products, categories, branches and customers actually drive profit — and
where is revenue leaking?

- Cleaned **33,951** raw order lines → **19,310** trusted sales lines; dropped test IDs, preserved
  genuine nulls, standardised gender/city/payment labels.
- Built a reporting schema (`stg → dbo → rpt`) and 48 analyses: KPIs, trends, Pareto, RFM,
  cohorts, discount bands, weekday/payment mix, returns and cancellations.
- **Results:** gross **₦12.16bn**, discounts **₦0.41bn**, net **₦11.75bn**, gross profit
  **₦2.78bn**, AOV **₦1.396m**. **27 of 50 products = 80%** of revenue. Lagos leads branches at
  **₦3.40bn**; May peak **₦1.06bn** vs November trough **₦0.90bn**.

**Deliverables:** `sql/00`–`05` · `analysis/retailpro_pipeline.py` · `REPORT.html/pdf` (48 steps,
50 tables, 16 charts) · `DASHBOARD.html/xlsx` · `README.md`

→ [`phase-1-sql-retail/`](phase-1-sql-retail/)

---

## 2 · EcoAdventure Resort — Excel Reporting

**Question:** Which rooms, packages and source markets drive revenue, and where do
cancellations and refunds hurt?

- Generated a realistic booking dataset (**600 guests, 40 rooms, 12 packages, 1,015 bookings**)
  and planted nine classes of data-quality issues.
- Cleaned and de-duplicated **1,015 → 1,000** bookings, normalised countries, parsed mixed dates,
  isolated **76 refunds**, nulled **13 invalid ratings**.
- **Results:** **846** active bookings, **4,573** room-nights, **31.3%** occupancy,
  **₦566.6m** total revenue, ADR **₦119,974**, RevPAR **₦38,811**. Villas earn **₦186.7m**;
  the US is the top market (**₦85.8m**).

**Deliverables:** `excel/EcoAdventure_Report.xlsx` (15 sheets, 6 native charts) ·
`data/*.csv` + data dictionary · generator + builder · `README.md`

→ [`phase-2-excel-hospitality/`](phase-2-excel-hospitality/)

---

## 3 · Northern Skills Training Centre — Power BI

**Question:** How many learners enrol and finish, who attends, how do they score, and how much
fee income is actually collected?

- Modelled a **star schema** (4 dimensions, 3 facts; **2,500** clean enrolments, 1,047 students).
- Documented **25+ DAX measures** (rates, time intelligence, ranking) and a 5-page report build.
- **Results:** **54.8%** completion (**72.3%** of finished), **80.1%** attendance,
  **67.4** average score, **86.7%** pass rate, **₦191.98m** collected of **₦257.35m** expected
  (**74.6%** — **₦65.4m** outstanding).

**Deliverables:** `data/*.csv` star schema + dictionary · `powerbi/DAX_LIBRARY.md` ·
`BUILD_GUIDE.md` · schema diagram + layout mockup · `README.md`

→ [`phase-3-powerbi-training/`](phase-3-powerbi-training/)

---

## 4 · Portfolio Presentation Pack

**Question:** How do the technical projects become a coherent, hireable story?

- Wrote one-page case studies (problem → approach → result → impact) for phases 1–3.
- Produced quantified CV bullets, LinkedIn copy and a five-minute interview demo script.
- Consolidated the narrative in the root README, roadmap and `index.html` hub.

**Deliverables:** `docs/` case studies, CV bullets, LinkedIn profile, demo script · root
`README.md` · `index.html` · `ROADMAP.html` / `.pdf`

→ [`phase-4-portfolio/`](phase-4-portfolio/)

---

## 5 · Meridian Advisory Partners — FP&A Model

**Question:** Where does profit and cash actually come from, and what should the board do in 2026?

- Cleaned **995 → 980** invoices and **140 → 138** valid contracts; audited 16 reconciliation
  checks across a staging → mart → reporting schema.
- Built a **16-sheet Excel model** (live formulas, assumptions, P&L, cash flow, budget, opex,
  forecast, scenarios, contract/client/service/segment/region P&L, break-even, market) with
  **9 native charts** and **0 error cells** after COM recalculation.
- Modelled a **12-table Power BI star schema**, **25+ DAX measures**, build guide, theme and
  layout mockup; wrote a market/competitor study and a board recommendations memo.
- **Results:** 2025 revenue **₦2.66bn** (+81%), gross margin **32.3%**, EBITDA **₦385.3m**
  (14.5%), cash **₦349.1m**, AR **₦682.9m** (71% overdue), DSO **79.3 days**. 2026 base
  forecast **₦2.97bn** revenue / **₦280.7m** EBITDA; restoring gross margin adds **~₦205m**.
  ₦120m investment case: payback **19.1 months**, NPV **+₦44.4m**, IRR **40.1%**.

**Deliverables:** `sql/00`–`05` · `analysis/finance_pipeline.py` · `excel/Financial_Model.xlsx`
+ builder · `powerbi/` data, `DAX_LIBRARY.md`, `BUILD_GUIDE.md`, diagrams, theme ·
`reports/` executive memo + market research (MD/HTML/PDF) · `README.md`

→ [`phase-5-financial-modelling/`](phase-5-financial-modelling/)

---

## Skills matrix

| Skill | Phase 1 | Phase 2 | Phase 3 | Phase 4 | Phase 5 |
|---|:---:|:---:|:---:|:---:|:---:|
| Data quality auditing | ●●● | ●● | ●● | | ●●● |
| SQL (joins, windows, CTEs) | ●●● | | ● | | ●●● |
| Python / pandas | ●●● | ● | ● | | ●●● |
| Excel / Power Query / pivots | | ●●● | ●● | | ●●● |
| Dimensional modelling | ●● | | ●●● | | ●●● |
| DAX | | | ●●● | | ●●● |
| Data visualisation | ●● | ●●● | ●●● | ● | ●●● |
| Dashboard UX | ●● | ●● | ●●● | | ●●● |
| Financial modelling / FP&A | | ● | | | ●●● |
| Budgeting & variance | | ● | | | ●●● |
| Forecasting · NPV / IRR | | | | | ●●● |
| Market & competitor research | | | | | ●●● |
| Business storytelling | ●● | ●● | ●● | ●●● | ●●● |
| Documentation | ●●● | ●●● | ●●● | ●●● | ●●● |

● introduced · ●● applied · ●●● demonstrated at portfolio level

---

## Repository structure

```
portfolio/
├── index.html                       # central hub linking every phase
├── ROADMAP.md / .html / .pdf       # 12-week plan, risk register, skills matrix
├── README.md                        # this file
├── assets/                          # hub CSS/JS + shared doc CSS + HTML renderer
├── phase-1-sql-retail/              # SQL + Python + report + dashboard
│   ├── sql/                         # 00 schema → 05 advanced analytics
│   ├── analysis/                    # pipeline, dashboard & report builders
│   ├── outputs/                     # cleaned data, 48 result tables, 16 charts
│   ├── REPORT.html / .pdf
│   ├── DASHBOARD.html / .xlsx
│   └── README.md
├── phase-2-excel-hospitality/       # synthetic data + Excel report
│   ├── data/
│   ├── excel/
│   └── README.md
├── phase-3-powerbi-training/        # star schema + DAX + build guide
│   ├── data/
│   ├── powerbi/
│   └── README.md
├── phase-4-portfolio/               # case studies, CV, LinkedIn, demo script
│   ├── index.html                   # rendered presentation pack
│   └── docs/
└── phase-5-financial-modelling/     # SQL + Excel + Power BI + board reports
    ├── data/                        # synthetic source + data dictionary
    ├── sql/                         # 00 schema → 05 forecast/ROI/market
    ├── analysis/                    # finance_pipeline.py (source of truth)
    ├── excel/                       # 16-sheet Financial_Model.xlsx + builder
    ├── powerbi/                     # 12-table star schema, DAX, build guide, theme
    ├── reports/                     # executive memo + market research (MD/HTML/PDF)
    ├── outputs/                     # 15 result tables, 10 charts, summary.json
    └── README.md
```

Each phase is self-contained and reproducible from the scripts in its folder.

---

## Reproduce everything

```bash
# Phase 1 — retail pipeline, report and dashboard
python phase-1-sql-retail/analysis/retailpro_pipeline.py
python phase-1-sql-retail/analysis/build_dashboard.py
python phase-1-sql-retail/analysis/build_report.py

# Phase 2 — hospitality data and Excel workbook
python phase-2-excel-hospitality/data/generate_hospitality_data.py
python phase-2-excel-hospitality/excel/build_hospitality_excel.py

# Phase 3 — education star schema and Power BI assets
python phase-3-powerbi-training/data/generate_education_data.py
python phase-3-powerbi-training/powerbi/build_powerbi_assets.py

# Phase 5 — finance pipeline, Excel model and Power BI star schema
python phase-5-financial-modelling/data/generate_finance_data.py
python phase-5-financial-modelling/analysis/finance_pipeline.py
python phase-5-financial-modelling/excel/build_financial_model_excel.py
python phase-5-financial-modelling/powerbi/build_powerbi_assets.py

# Docs — render Markdown to HTML, then print to PDF in Edge/Chrome
python assets/build_docs.py ROADMAP.md ROADMAP.html "Data Analyst Portfolio Roadmap"
python assets/build_docs.py phase-5-financial-modelling/reports/EXECUTIVE_RECOMMENDATIONS.md phase-5-financial-modelling/reports/EXECUTIVE_RECOMMENDATIONS.html "Meridian — Executive Recommendations"
python assets/build_docs.py phase-5-financial-modelling/reports/MARKET_COMPETITOR_RESEARCH.md phase-5-financial-modelling/reports/MARKET_COMPETITOR_RESEARCH.html "Meridian — Market & Competitor Research"
```

**Requirements:** Python 3.11+ with `pandas`, `numpy`, `openpyxl`, `matplotlib`, `plotly`,
`jinja2`, `markdown`, `pypdf`. SQL Server is optional — the T-SQL is portable and the Python
pipeline reproduces every headline figure.

---

## About the data

All five businesses are fictional and the datasets are synthetic. They are designed to behave
like messy real-world data — duplicate records, inconsistent labels, mixed date formats, invalid
values and genuine nulls that must be preserved, not zero-filled. Each project documents its
planted issues and cleaning decisions in a data dictionary.

## Contact

Replace these with your details before publishing.

- **Name** — Your Name
- **Email** — you@example.com
- **LinkedIn** — linkedin.com/in/your-handle
- **GitHub** — github.com/your-handle
