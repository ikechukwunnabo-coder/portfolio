# Data Analytics & FP&A Portfolio — 16 Projects

**Nnabo Ikechukwu Benjamin** · [nnabobenjamin@yahoo.com](mailto:nnabobenjamin@yahoo.com) · [github.com/ikechukwunnabo-coder](https://github.com/ikechukwunnabo-coder)

Sixteen end-to-end projects spanning **SQL**, **Excel**, **Power BI**, **Python** and **financial modelling**, each taking messy raw data to a decision-ready report with reconciled numbers and documented assumptions.

> **Synthetic data · simulated results.** Every business, organisation and dataset in this portfolio is fictional. All revenue, profit, budget, cost and operational figures are **simulated results** that demonstrate analytics method — they are **not** real client, company, government or market performance. Every figure is reproducible from the committed scripts.

> **Completion status.** All 16 projects are **completed** and **documented**. Automated validation evidence is available for Phases 1, 5 and 6–16. Phases 2–4 have completed deliverables and documentation. **No project is deployed** to a live production environment or delivered to a real client. Power BI interactive reports are **not shipped as `.pbix`** — the data, DAX and step-by-step build guides require **Power BI Desktop** to author.

## Start here

Open **[`index.html`](index.html)** for the portfolio hub: 16 project cards, 16 dashboard screenshots, filter by tool, status legend, reproducibility notes and contact details. The individual `DASHBOARD.html` pages are live HTML demonstrations; `REPORT.html` / `REPORT.pdf` are the 48-step audits; `ROADMAP.md` / `.html` / `.pdf` explain the build plan.

---

## Projects at a glance (16)

| # | Project | Industry | Stack | Headline simulated result | Status |
|---|---|---|---|---|---|
| 1 | **RetailPro Sales & Profitability Analysis** | Retail | SQL (T-SQL) · Python/pandas · Plotly · Excel | ₦11.75bn net revenue across 8,415 completed orders; 48 analyses | Completed · Documented · Tested (48/48 SQL↔Python parity) |
| 2 | **EcoAdventure Resort — Revenue & Occupancy** | Hospitality | Excel · Power Query-style cleaning · pivots · native charts | 31.3% occupancy, ₦566.6m revenue, 15.4% cancellation rate | Completed · Documented · Deliverables complete |
| 3 | **Northern Skills Training Centre — Learner Analytics** | Education | Power BI · DAX · star schema | 54.8% completion, 80.1% attendance, 74.6% fee collection | Completed · Documented · Requires Power BI Desktop |
| 4 | **Portfolio Presentation Pack** | Personal brand | Case studies · CV · LinkedIn · demo script | Hireable narrative with synthetic-data disclaimers | Completed · Documented · Presentation assets |
| 5 | **Meridian Advisory — FP&A Model & 2026 Plan** | Professional services | SQL · Excel · Power BI · Python · reports | ₦2.66bn 2025 revenue, 32.3% GM, ₦385.3m EBITDA; NPV +₦44.4m, IRR 40.1% | Completed · Documented · Tested (36/36 parity, 0 Excel errors) · Requires Power BI Desktop |
| 6 | **RealEstate — Sales & Profitability** | Real estate | SQL Server · Python · matplotlib · Excel | $182.12m revenue, $164.32m gross profit; 48 steps, DQ 0 | Completed · Documented · Tested |
| 7 | **FinanceAnalytics — P&L, Cash & AR/AP** | Finance | SQL Server · Python · matplotlib · Excel | $18.65m revenue, −$5.12m net income; 48 steps, DQ 0 | Completed · Documented · Tested |
| 8 | **OilGasAnalytics — Production & Downtime** | Oil, gas & energy | SQL Server · Python · matplotlib · Excel | 5.51m BOE, $8.81m downtime cost; 48 steps, DQ 0 | Completed · Documented · Tested |
| 9 | **HealthcareAnalytics — Admissions & Pharmacy** | Healthcare | SQL Server · Python · matplotlib · Excel | 3,500 admissions, 111 min avg wait; 48 steps, DQ 0 | Completed · Documented · Tested |
| 10 | **LogisticsAnalytics — Delivery & Fleet** | Logistics | SQL Server · Python · matplotlib · Excel | 12,000 deliveries, 55.42% on-time; 48 steps, DQ 0 | Completed · Documented · Tested |
| 11 | **TelecomAnalytics — Subscribers & Churn** | Telecom | SQL Server · Python · matplotlib · Excel | $3.16m revenue, 3.28% churn; 48 steps, DQ 0 | Completed · Documented · Tested |
| 12 | **EducationAnalytics — Enrolment & Fees** | Education | SQL Server · Python · matplotlib · Excel | 900 students, 87.38% attendance; 48 steps, DQ 0 | Completed · Documented · Tested |
| 13 | **AgricultureAnalytics — Yield & Cost** | Agriculture | SQL Server · Python · matplotlib · Excel | $14.81m revenue, $13.20m gross profit; 48 steps, DQ 0 | Completed · Documented · Tested |
| 14 | **MarketingAnalytics — Spend, ROAS & CLV** | Marketing | SQL Server · Python · matplotlib · Excel | $1.08m revenue, 3.14 blended ROAS; 48 steps, DQ 0 | Completed · Documented · Tested |
| 15 | **HRAnalytics — Attrition & Workforce Cost** | HR | SQL Server · Python · matplotlib · Excel | 514 active headcount, 40.2% 2-yr attrition; 48 steps, DQ 0 | Completed · Documented · Tested |
| 16 | **GovtAnalytics — Budget & Service Delivery** | Government | SQL Server · Python · matplotlib · Excel | $10.98bn budget, 82.7% collection efficiency; 48 steps, DQ 0 | Completed · Documented · Tested |

**Status definitions**

- **Completed** — deliverables, result tables, dashboards/reports and a case-study README exist. Automated pipelines are provided where applicable (Phase 4 is a presentation and career-assets pack).
- **Documented** — a case-study README, data dictionary/rules, source scripts and synthetic-data/simulated-results notices are committed.
- **Tested** — **data/artifact validation evidence** exists, which is distinct from software unit tests: Phase 1 has a recorded **48/48 SQL–Python parity** CSV (`outputs/validation/sql_python_parity.csv`); Phase 5 has a recorded **36/36 KPI parity** CSV and **0 Excel error cells**; Phases 6–16 report **0 narrow-pipeline DQ defects** (`dq_issues` in `summary.json`), supplemented by **293 executed Python DQ checks** in `outputs/dq_audit_log_consolidated.csv` (288 PASS, 0 FAIL, 5 documented WARN, 0 SKIP). **Software unit tests** (`python -m pytest tests -q`, 26 tests) currently cover the DQ helpers, SCD Type 2 demo and `run_all.py` runner — **not** full end-to-end unit coverage of all 16 pipelines. Live SQL Server parity re-runs and Power BI Desktop DAX/interactive validation were **not** re-executed in this environment and remain **UNVERIFIED** here. Phases 2–4 have completed deliverables and documentation plus per-phase `dq_audit_log.csv` checks, but are not included in the SQL–Python parity claim.
- **Deployed** — **none**. These are local, reproducible portfolio artifacts, not live production systems.
- **Published vs deployed** — a published GitHub repository, portfolio website or `index.html` hub shares **documentation and demonstration outputs**; it is **not** a production deployment of SQL warehouses, ETL pipelines, Power BI Service reports or client applications.
- **Production-ready** — **none**. Production hardening (hosting, auth, secrets management, scheduling, monitoring, backups) remains future work.

> **Currency convention:** Phases 1–5 use Nigerian Naira (₦) to reflect local commercial scenarios, while Phases 6–16 use US Dollars ($) to demonstrate international cross-industry reporting scenarios. All datasets and business results are synthetic or simulated.
>
> **Phase number vs milestone number vs release order:** **Phase number** (`1`–`16`) is the fixed curriculum/folder label (`phase-N-*`). **Milestone number** (`M1`–`M16`) is the development milestone in `ROADMAP.md`, and **build/release order** is the actual delivery sequence: Phase 5 was built 4th (`M4`, Weeks 9–11) and Phase 4 packaging was built 5th (`M5`, Week 12). Folder paths are unchanged.

---

## Dashboard screenshots & demonstrations

Screenshots rendered from the committed dashboards live in [`assets/screenshots/`](assets/screenshots/) and are shown in the [hub gallery](index.html#gallery). Each is a demonstration of simulated results on synthetic data.

| 01 · RetailPro | 02 · EcoAdventure | 03 · Northern Skills (layout mockup) | 04 · Presentation pack |
|---|---|---|---|
| [![RetailPro dashboard](assets/screenshots/phase-01.png)](phase-1-sql-retail/DASHBOARD.html) | [![EcoAdventure dashboard](assets/screenshots/phase-02.png)](phase-2-excel-hospitality/DASHBOARD.html) | [![Northern Skills layout](assets/screenshots/phase-03.png)](phase-3-powerbi-training/powerbi/dashboard_mockup.png) | [![Presentation pack](assets/screenshots/phase-04.png)](phase-4-portfolio/index.html) |

| 05 · Meridian FP&A | 06 · RealEstate | 07 · FinanceAnalytics | 08 · OilGasAnalytics |
|---|---|---|---|
| [![Meridian dashboard](assets/screenshots/phase-05.png)](phase-5-financial-modelling/DASHBOARD.html) | [![RealEstate dashboard](assets/screenshots/phase-06.png)](phase-6-real-estate/DASHBOARD.html) | [![Finance dashboard](assets/screenshots/phase-07.png)](phase-7-finance/DASHBOARD.html) | [![Oil & gas dashboard](assets/screenshots/phase-08.png)](phase-8-oil-gas/DASHBOARD.html) |

| 09 · HealthcareAnalytics | 10 · LogisticsAnalytics | 11 · TelecomAnalytics | 12 · EducationAnalytics |
|---|---|---|---|
| [![Healthcare dashboard](assets/screenshots/phase-09.png)](phase-9-healthcare/DASHBOARD.html) | [![Logistics dashboard](assets/screenshots/phase-10.png)](phase-10-logistics/DASHBOARD.html) | [![Telecom dashboard](assets/screenshots/phase-11.png)](phase-11-telecom/DASHBOARD.html) | [![Education dashboard](assets/screenshots/phase-12.png)](phase-12-education/DASHBOARD.html) |

| 13 · AgricultureAnalytics | 14 · MarketingAnalytics | 15 · HRAnalytics | 16 · GovtAnalytics |
|---|---|---|---|
| [![Agriculture dashboard](assets/screenshots/phase-13.png)](phase-13-agriculture/DASHBOARD.html) | [![Marketing dashboard](assets/screenshots/phase-14.png)](phase-14-marketing/DASHBOARD.html) | [![HR dashboard](assets/screenshots/phase-15.png)](phase-15-hr/DASHBOARD.html) | [![Government dashboard](assets/screenshots/phase-16.png)](phase-16-government/DASHBOARD.html) |

---

## Reproducible vs requires Power BI Desktop

No proprietary `.pbix` file is shipped. Every Power BI dataset, measure definition, schema diagram, theme, layout mockup and step-by-step build recipe is committed so the report can be authored and validated locally in Power BI Desktop.

| Phase | Shipped & reproducible (no Power BI needed) | Requires Power BI Desktop |
|---|---|---|
| **3 · Northern Skills** | 7-file CSV star schema, `data/generate_education_data.py`, `powerbi/build_powerbi_assets.py`, `powerbi/DAX_LIBRARY.md`, `powerbi/BUILD_GUIDE.md`, `star_schema.png`, `dashboard_mockup.png`, `summary.json` | Authoring the 5-page interactive `.pbix` report and running its Power Query transformations |
| **5 · Meridian Advisory** | 12-table CSV star schema, SQL `00`–`05`, `finance_pipeline.py`, `Financial_Model.xlsx` (16 sheets, live formulas), `DAX_LIBRARY.md`, `BUILD_GUIDE.md`, `theme.json`, diagrams, board memo, `DASHBOARD.html` | Authoring the 5-page interactive `.pbix` report and validating DAX against the 36 expected values in `DAX_LIBRARY.md` §11 |

All other phases (1, 2, 4, 6–16) are fully reproducible with Python, SQL and Excel; none require Power BI Desktop.

---

## Featured case studies

### 1 · RetailPro — SQL Sales & Profitability

**Question:** Which products, categories, branches and customers actually drive profit — and where is revenue leaking?

- Cleaned **33,951** raw order lines → **19,310** trusted sales lines; dropped test IDs, preserved genuine nulls, standardised gender/city/payment labels.
- Built a reporting schema (`stg → dbo → rpt`) and 48 analyses: KPIs, trends, Pareto, RFM, cohorts, discount bands, weekday/payment mix, returns and cancellations.
- **Simulated results:** gross **₦12.16bn**, discounts **₦0.41bn**, net **₦11.75bn**, gross profit **₦2.78bn**, AOV **₦1.396m**. **27 of 50 products = 80%** of revenue. Lagos leads branches at **₦3.40bn**; May peak **₦1.06bn** vs November trough **₦0.90bn**. SQL↔Python parity **48/48**.

→ [`phase-1-sql-retail/`](phase-1-sql-retail/) · [Dashboard](phase-1-sql-retail/DASHBOARD.html) · [48-step report](phase-1-sql-retail/REPORT.html)

### 2 · EcoAdventure Resort — Excel Reporting

**Question:** Which rooms, packages and source markets drive revenue, and where do cancellations and refunds hurt?

- Generated a realistic synthetic booking dataset (**600 guests, 40 rooms, 12 packages, 1,015 bookings**) and planted nine classes of data-quality issues.
- Cleaned and de-duplicated **1,015 → 1,000** bookings, normalised countries, parsed mixed dates, isolated **76 refunds**, nulled **13 invalid ratings**.
- **Simulated results:** **846** active bookings, **4,573** room-nights, **31.3%** occupancy, **₦566.6m** total revenue, ADR **₦119,974**, RevPAR **₦38,811**. Villas earn **₦186.7m**; the US is the top market (**₦85.8m**).

→ [`phase-2-excel-hospitality/`](phase-2-excel-hospitality/) · [Dashboard](phase-2-excel-hospitality/DASHBOARD.html)

### 3 · Northern Skills Training Centre — Power BI (build guide)

**Question:** How many learners enrol and finish, who attends, how do they score, and how much fee income is actually collected?

- Modelled a **star schema** (4 dimensions, 3 facts; **2,500** clean enrolments, 1,047 students).
- Documented **25+ DAX measures** (rates, time intelligence, ranking) and a 5-page report build guide — **authoring the `.pbix` requires Power BI Desktop**.
- **Simulated results:** **54.8%** completion, **80.1%** attendance, **67.4** average score, **86.7%** pass rate, **₦191.98m** collected of **₦257.35m** expected (**74.6%** — **₦65.4m** outstanding).

→ [`phase-3-powerbi-training/`](phase-3-powerbi-training/) · [Layout mockup](phase-3-powerbi-training/powerbi/dashboard_mockup.png) · [Build guide](phase-3-powerbi-training/powerbi/BUILD_GUIDE.md)

### 4 · Portfolio Presentation Pack

- Wrote one-page case studies (problem → approach → result → impact) with prominent synthetic-data and simulated-results disclaimers.
- Produced quantified CV bullets, LinkedIn copy and a five-minute interview demo script.
- Consolidated the narrative in the root README, roadmap and `index.html` hub.

→ [`phase-4-portfolio/`](phase-4-portfolio/)

### 5 · Meridian Advisory Partners — FP&A Model

**Question:** Where does profit and cash actually come from, and what should the board do in 2026?

- Cleaned **995 → 980** invoices and **140 → 138** valid contracts; audited 16 reconciliation checks across a staging → mart → reporting schema.
- Built a **16-sheet Excel model** (live formulas, assumptions, P&L, cash flow, budget, opex, forecast, scenarios, contract/client/service/segment/region P&L, break-even, market) with **9 native charts** and **0 error cells** after COM recalculation.
- Modelled a **12-table Power BI star schema**, **25+ DAX measures**, build guide, theme and layout mockup (**`.pbix` authored in Power BI Desktop, not shipped**); wrote a market/competitor study and a board recommendations memo.
- **Simulated results:** 2025 revenue **₦2.66bn** (+81%), gross margin **32.3%**, EBITDA **₦385.3m** (14.5%), cash **₦349.1m**, AR **₦682.9m** (71% overdue), DSO **79.3 days**. 2026 base forecast **₦2.97bn** revenue / **₦280.7m** EBITDA; restoring gross margin adds **~₦205m**. ₦120m investment case: payback **19.1 months**, NPV **+₦44.4m**, IRR **40.1%**.

→ [`phase-5-financial-modelling/`](phase-5-financial-modelling/) · [Dashboard](phase-5-financial-modelling/DASHBOARD.html) · [Board memo](phase-5-financial-modelling/reports/EXECUTIVE_RECOMMENDATIONS.html)

### 6–16 · Cross-industry SQL audits (11 phases)

Phases 6–16 apply the same **48-step Phase 1 report standard** (problem, data, DQ, reconciliation, 48 SQL questions with charts/insights, dashboards, recommendations) to synthetic practice datasets exported from local SQL Server models: **Real Estate, Finance, Oil & Gas, Healthcare, Logistics, Telecom, Education, Agriculture, Marketing, HR and Government**. Each includes `REPORT.html` / `.pdf`, `DASHBOARD.html` / `.xlsx`, SQL queries, Python pipeline, result CSVs, charts, `summary.json` and a case-study `README.md`. All financial and operational figures are **simulated results**, DQ checks report **0 issues**, and none are deployed.

---

## Skills matrix

● introduced · ●● applied · ●●● demonstrated at portfolio level

| Skill | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Data quality auditing | ●●● | ●● | ●● | | ●●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● |
| SQL (joins, windows, CTEs) | ●●● | | ● | | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● |
| Python / pandas | ●●● | ● | ● | | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● |
| Excel / charts / pivots | ● | ●●● | ●● | | ●●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● |
| Dimensional modelling | ●● | | ●●● | | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● |
| DAX | | | ●●● | | ●●● | | | | | | | | | | | |
| Data visualisation | ●● | ●●● | ●●● | ● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● |
| Dashboard UX | ●● | ●● | ●●● | | ●●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● |
| Financial modelling / FP&A | | ● | | | ●●● | ●● | ●● | | | | | ● | ● | ●● | ●● | ●● |
| Budgeting & variance | | ● | | | ●●● | | ●●● | | | | | | | | | ●●● |
| Forecasting · NPV / IRR | | | | | ●●● | | | | | | | | | | | |
| Market & competitor research | | | | | ●●● | | | | | | | | | | | |
| Business storytelling | ●● | ●● | ●● | ●●● | ●●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● | ●● |
| Documentation | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● | ●●● |

---

## Repository structure

```
portfolio/
├── index.html                       # 16-phase hub: gallery, status, reproducibility, contact
├── ROADMAP.md / .html / .pdf       # 12-week plan (phases 1–5) + 16-phase extension
├── README.md                        # this file
├── assets/
│   ├── hub.css / theme.css / theme.js / hub.js
│   └── screenshots/                 # 16 rendered dashboard screenshots
├── phase-1-sql-retail/              # SQL + Python + report + dashboard
├── phase-2-excel-hospitality/       # synthetic data + Excel report + dashboard demo
├── phase-3-powerbi-training/        # star schema + DAX + build guide (Desktop required)
├── phase-4-portfolio/               # case studies, CV, LinkedIn, demo script
├── phase-5-financial-modelling/     # SQL + Excel + Power BI + board reports + dashboard demo
└── phase-6-real-estate/ ... phase-16-government/
                                     # 11 × 48-step SQL audits, reports & dashboards
```

Each phase is reproducible from the scripts and source assets in its folder. Phase 1 now packages the required six raw CSVs in `phase-1-sql-retail/data/raw/` with SHA-256 checksums (pipeline also supports `RETAILPRO_DATA_DIR` / legacy sibling path). See `phase-1-sql-retail/README.md`.

---

## Master execution, DQ logs & automated tests

A safe master runner is provided at [`run_all.py`](run_all.py). It checks per-phase Python dependencies and directory layout, validates `summary.json` against the captured benchmark snapshot (`qa/baseline_benchmarks.json`), checks per-phase `dq_audit_log.csv` and recorded SQL parity CSVs, runs pytest, and writes `QA_SUMMARY.json`, `QA_SUMMARY.txt` and `EXECUTION_LOG.txt`.

```bash
python run_all.py --list                         # list all 16 phases, commands and dependency checks
python run_all.py --all --dry-run                 # plan only (no pipeline execution, no overwrites)
python run_all.py --phase 1                      # verify one phase (checks only; does not overwrite outputs)
python run_all.py --all                          # all phases: checks + pytest (pipelines skipped by safeguard)
python run_all.py --phase 1 --run-pipelines --allow-overwrite   # actually run a phase pipeline (explicit overwrite consent)
```

**Overwrite safeguard & exit codes:** write-heavy pipeline scripts are **not** executed unless both `--run-pipelines` and `--allow-overwrite` are passed. Pipeline runs skipped by this safeguard are reported as `SKIPPED` and phase status is `SUCCESS_CHECKS_ONLY` (never counted as an executed pipeline run). Exit code is `0` only when no phase check fails and pytest passes (or tests are explicitly skipped); `1` when any required check or test fails; `2` for invalid CLI usage. Skipped phases and dry-run items are listed separately from passed items.

**Data-quality logs:** [`scripts/dq_framework.py`](scripts/dq_framework.py) and [`scripts/build_dq_logs.py`](scripts/build_dq_logs.py) generate per-phase `phase-*/outputs/dq_audit_log.csv` and [`outputs/DQ_CONSOLIDATED_REPORT.md`](outputs/DQ_CONSOLIDATED_REPORT.md). They distinguish `[RAW SOURCE]` planted-defect cleaning (Phases 1, 2, 5) from curated warehouse post-ETL snapshots (Phases 6–16), and map Phase 5's 16 `03_post_etl_audit.sql` blocks to Python equivalents on star-schema CSV exports (labelled `[SQL-AUDIT CSV EQUIV]`, not live SQL Server runs).

**Automated tests & CI:** `tests/` contains pytest tests for DQ helpers, SCD Type 2 validity/history rules, and `run_all.py` exit codes/safeguards (`python -m pytest tests -q`). A GitHub Actions workflow is configured at `.github/workflows/ci.yml` (Python tests, dry-run, checks-only runner verification, SCD2 demo — no SQL Server or Power BI Desktop required); it has **not yet been executed on GitHub Actions**. Coverage percentages are **not** claimed (not measured).

**Other references:**
- **SCD Type 2 demonstration (demo scope only):** [`phase-5-financial-modelling/scd2/README.md`](phase-5-financial-modelling/scd2/README.md) — contract scope SCD2 with surrogate/business keys, `ValidFrom`/`ValidTo`/`IsCurrent`, SQL script, current/historical lookups and tests. Not claimed for other phases.
- **SQL parity re-run script:** `phase-1-sql-retail/analysis/check_sql_parity.py` (configure `SQLSERVER`, `SQLSERVER_DATABASE`, `SQLCMD` env vars; exits `3` with `UNVERIFIED` status and leaves `sql_python_parity.csv` untouched when `sqlcmd` or SQL Server is unavailable).
- **Master specification & audit trail:** [`MASTER_IMPLEMENTATION_PROMPT.md`](MASTER_IMPLEMENTATION_PROMPT.md), [`TECHNICAL_AUDIT_REPORT.md`](TECHNICAL_AUDIT_REPORT.md), [`GAP_REGISTER.csv`](GAP_REGISTER.csv), [`IMPLEMENTATION_CHANGELOG.md`](IMPLEMENTATION_CHANGELOG.md), [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md).

---

## Reproduce everything

```bash
# Phase 1 — retail pipeline, report and dashboard
# Uses packaged raw CSVs in phase-1-sql-retail/data/raw/ verified against SHA256SUMS.txt.
# Optional override: set RETAILPRO_DATA_DIR; legacy ../RetailPro_Project1_Dataset/ fallback still works.
python phase-1-sql-retail/analysis/retailpro_pipeline.py
python phase-1-sql-retail/analysis/build_dashboard.py
python phase-1-sql-retail/analysis/build_report.py

# Phase 2 — hospitality data and Excel workbook
python phase-2-excel-hospitality/data/generate_hospitality_data.py
python phase-2-excel-hospitality/excel/build_hospitality_excel.py

# Phase 3 — education star schema and Power BI assets (author .pbix in Power BI Desktop)
python phase-3-powerbi-training/data/generate_education_data.py
python phase-3-powerbi-training/powerbi/build_powerbi_assets.py

# Phase 5 — finance pipeline, Excel model and Power BI star schema
python phase-5-financial-modelling/data/generate_finance_data.py
python phase-5-financial-modelling/analysis/finance_pipeline.py
python phase-5-financial-modelling/excel/build_financial_model_excel.py
python phase-5-financial-modelling/powerbi/build_powerbi_assets.py

# Phases 6–16 — each folder has its pipeline, report and dashboard builders
python phase-6-real-estate/analysis/real_estate_pipeline.py
python phase-7-finance/analysis/build_dashboard.py
# ... see each phase README.md for its exact commands

# Docs — render Markdown to HTML, then print to PDF in Edge/Chrome
python assets/build_docs.py ROADMAP.md ROADMAP.html "Data Analyst Portfolio Roadmap"
python assets/build_docs.py phase-5-financial-modelling/reports/EXECUTIVE_RECOMMENDATIONS.md phase-5-financial-modelling/reports/EXECUTIVE_RECOMMENDATIONS.html "Meridian — Executive Recommendations"
python assets/build_docs.py phase-5-financial-modelling/reports/MARKET_COMPETITOR_RESEARCH.md phase-5-financial-modelling/reports/MARKET_COMPETITOR_RESEARCH.html "Meridian — Market & Competitor Research"
```

**Requirements:** Python 3.11+ with `pandas`, `numpy`, `openpyxl`, `matplotlib`, `plotly`, `jinja2`, `markdown`, `pypdf`. SQL Server and Power BI Desktop are optional for reproducing the Python/Excel outputs; SQL Server is needed to run the T-SQL parity gates, and Power BI Desktop is needed to author the two `.pbix` reports from the shipped guides.

---

## About the data

All businesses are fictional and the datasets are synthetic, designed to behave like messy real-world data — duplicate records, inconsistent labels, mixed date formats, invalid values and genuine nulls that must be preserved, not zero-filled. **All results are simulated**, so they illustrate method and reconciliation discipline, not real client or company performance. Each project documents its planted issues and cleaning decisions in a data dictionary and carries a synthetic-data disclaimer in its case study.

## Contact

- **Name** — Nnabo Ikechukwu Benjamin
- **Email** — [nnabobenjamin@yahoo.com](mailto:nnabobenjamin@yahoo.com)
- **GitHub** — [github.com/ikechukwunnabo-coder](https://github.com/ikechukwunnabo-coder)

