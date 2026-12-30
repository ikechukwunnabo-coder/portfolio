# Data Analytics Portfolio - Master Roadmap

**A sixteen-phase, cross-industry analytics portfolio** built to show one analyst applying one method across retail, hospitality, education, professional services and eleven additional industries.

> **Synthetic data · simulated results.** Every organisation and dataset in this portfolio is fictional. All revenue, profit, budget, cost and operational figures are **simulated results** that demonstrate analytics method — they are **not** real client, company, government or market performance.
>
> **Status.** All 16 phases are **completed** and **documented**. Automated validation evidence is available for Phases 1, 5 and 6–16. Phases 2–4 have completed deliverables and documentation. **None are deployed**. Power BI reports in Phases 3 and 5 are authored from the shipped data, DAX and build guides in **Power BI Desktop** — no `.pbix` is distributed. See [`README.md`](README.md) and [`index.html`](index.html) for the 16-project overview and dashboard screenshots.

| Field | Value |
|---|---|
| **Document** | Data Analytics Portfolio - Master Roadmap |
| **Version** | 2.0 |
| **Owner / Author** | Nnabo Ikechukwu Benjamin |
| **Reviewers** | Hiring manager / Data and BI lead / FP&A reviewer |
| **Status** | Build-ready; figures reconciled to source pipelines |
| **Last reviewed** | 2026-12-06 |
| **Currency** | Nigerian Naira (₦) |
| **Timeline** | Original 12-week development plan and project milestones (completed) |
| **Formats** | This Markdown master, `ROADMAP.html`, `ROADMAP.pdf` |

---

## 1. How to navigate this roadmap {#how-to-navigate}

Use the route that matches your review job. Every route starts with the same evidence and ends with a different level of proof.

| Reviewer | Read first | Then inspect | What you are testing |
|---|---|---|---|
| **Hiring manager** | [Portfolio at a glance](#at-a-glance), [Phase 4](#phase-4), [Skills matrix](#skills) | `index.html`, phase `README.md` files, case studies | Business framing, communication, breadth, credibility |
| **Data or BI lead** | [Architecture](#architecture), [Phase 1](#phase-1), [Phase 2](#phase-2), [Phase 3](#phase-3), [QA gates](#qa) | SQL, pipelines, star schemas, DAX, build guides | Technical depth, data quality, model design, reproducibility |
| **FP&A reviewer** | [Phase 5](#phase-5), [Phase 5 formulas](#phase-5-formulas), [Phase 5 scenarios](#phase-5-scenarios) | `finance_pipeline.py`, `Financial_Model.xlsx`, board memo | Financial logic, assumptions, cash flow, valuation, decision quality |

**Fast path:** read [the at-a-glance table](#at-a-glance), then open the phase that matches the role you are hiring for. Each phase section ends with its deliverables and acceptance checks.

**Anchor links** below point to stable section IDs. They are explicit so the Markdown, HTML and PDF renderings stay aligned as the document changes.

---

## 2. Purpose and positioning {#positioning}

This portfolio is not a set of unrelated exercises. It is one analytical method applied across sixteen phases, then packaged for a hiring conversation:

1. **Frame** the business problem and the decisions the work must support.
2. **Audit** the data and record its quality.
3. **Clean and model** it with explicit, defensible rules.
4. **Analyse** it against a fixed question set.
5. **Visualise** the result for a named audience.
6. **Recommend** an action and quantify the impact.

Each phase proves a different stack while keeping the same standard: documented cleaning, reconciled totals, runnable code, a clear visual, and a recommendation that follows from the evidence.

**Target roles:** Data Analyst, Business Intelligence Analyst, Reporting Analyst, FP&A Analyst, Commercial Analyst, Junior Data Scientist, Operations Analyst.

**What makes the work credible**

- Every headline figure has a named source and a reproducible pipeline.
- Cleaning decisions are rules, not one-off edits.
- Reconciliation is a gate, not an afterthought.
- Recommendations distinguish observed evidence from assumptions.
- The portfolio states what is synthetic, what is estimated, and what is outside scope.

---

## 3. Portfolio at a glance {#at-a-glance}

Read the table by **build order**, not by phase number. Phase numbers are stable curriculum and folder labels. The build order shows what was actually delivered first.

> **Currency note:** Phases 1–5 use Nigerian Naira (₦) to reflect local commercial scenarios, while Phases 6–16 use US Dollars ($) to demonstrate international cross-industry reporting scenarios. All datasets and business results are synthetic or simulated.

| Phase | Folder | Build order | Industry | Core stack | Signature deliverable | Weeks | Milestone |
|---|---|---|---:|---|---|---|---|
| **1** | `phase-1-sql-retail` | 1 | Retail | SQL + Python | 48-step SQL analytics report | 1-3 | **M1** |
| **2** | `phase-2-excel-hospitality` | 2 | Hospitality | Excel + Power Query | Interactive pivot report and dashboard | 4-5 | **M2** |
| **3** | `phase-3-powerbi-training` | 3 | Education | Power BI + DAX | Star-schema BI dashboard | 6-8 | **M3** |
| **4** | `phase-4-portfolio` | **5** | Portfolio presentation | HTML, PDF, CV, LinkedIn | Presentation pack and interview narrative | 12 | **M5** |
| **5** | `phase-5-financial-modelling` | **4** | Professional services | SQL + Excel + Power BI + Python | FP&A model, 2026 forecast and board memo | 9-11 | **M4** |
| **6–16** | `phase-6-real-estate` … `phase-16-government` | 6–16 | 11 industries | SQL + Python + Excel | 11 × 48-step SQL audits, HTML reports and dashboards | Extension | **M6–M16** |

**Why the numbering and timing differ**

- Phases 1-3 are built in numeric order and end at M1, M2 and M3.
- Phase 5 is the fourth build. It runs in Weeks 9-11 and ends at M4.
- Phase 4 is the packaging phase. It is numbered before Phase 5 in the curriculum because it turns the four projects into a presentation pack, but it runs last in Week 12 and ends at M5.
- Folder names stay stable so links, reports and case studies do not break. When you quote a phase, use “Phase 5 (M4)” or “Phase 4 (M5)” if the sequence matters.

**Signature numbers**

- **Phase 1:** 8,415 completed orders; ₦11.75bn net revenue; ₦2.78bn gross profit; 48 analyses.
- **Phase 2:** 1,000 clean bookings; 31.32% occupancy; ₦566.6m total revenue; ₦119,974 ADR.
- **Phase 3:** 2,500 clean enrolments; 54.8% completion; 74.6% fee collection.
- **Phase 5:** ₦2.663bn 2025 revenue; 32.30% gross margin; ₦385.3m EBITDA; 138 valid contracts.
- **Phase 4:** portfolio hub, case studies, CV bullets, LinkedIn copy and a five-minute demo script.
- **Phases 6–16:** eleven 48-step cross-industry SQL audits — Real Estate `$182.12m` revenue, Finance `−$5.12m` net income, Oil & Gas `5.51m BOE`, Healthcare `3,500` admissions, Logistics `55.42%` on-time, Telecom `$3.16m` revenue, Education `87.38%` attendance, Agriculture `$14.81m` revenue, Marketing `3.14` ROAS, HR `40.2%` attrition, Government `$10.98bn` budget. All figures are simulated; all phases report 0 DQ issues.

**Why sixteen industries?** Phases 1–5 prove transactional SQL, Excel pivot craft, dimensional modelling and dashboard design, financial modelling, scenario analysis and board communication. Phases 6–16 apply the same 48-step audit discipline across eleven more domains to show adaptability, not a one-trick tool list.

---

## 4. How to read the numbers {#number-conventions}

- **Period labels matter.** `2024` and `2025` mean calendar years. `TTM` means the trailing 12 months ending 2025-12-31; in this dataset that equals 2025.
- **Exact and display values.** `summary.json` is the exact source. Prose may round to ₦m or one decimal place. Do not recompute a rounded number and present it as exact.
- **Negative values.** A minus sign means a shortfall or an outflow. Revenue below budget is unfavourable; OPEX below budget is favourable.
- **Phase 5 scope.** P&L, cash, budget and variance cover Jan 2024-Dec 2025. Contract, client, service-line, segment and region tables cover the full contract life, including billings into 2026. Lifetime revenue is ₦5.03bn; the two-year P&L total is ₦4.13bn. Never put both under the same “Revenue” label.
- **`No Package` is a category, not a missing value.** In Phase 2 it is the largest package line by revenue.
- **RevPAR convention.** The Phase 2 workbook uses total revenue (room plus tour) divided by capacity nights. That is a project convention, not the hotel-industry room-only definition. Label it “Total-revenue RevPAR” when comparing externally.
- **Phase 5 `Revenue` is billings.** It is invoice amount by invoice date, including unpaid and written-off invoices. `Collections` is cash received by paid date. Bad debt is a separate expense.

---

## 5. Architecture and repository structure {#architecture}

### 5.1 Delivery architecture

```
Fixed or seeded source data
        |
        v
Staging tables / raw imports
        |
        v
Validated clean layer
  - duplicates resolved
  - types and labels normalised
  - anomalies flagged, not hidden
        |
        v
Analysis layer
  - Python pandas pipeline = executable source of truth
  - SQL marts = parity-checked reporting layer
  - Excel and Power BI semantic models
        |
        v
Decision artefacts
  - HTML / PDF reports
  - interactive dashboards
  - board memo and presentation pack
        |
        v
QA gates
  - row counts and reconciliations
  - SQL versus Python parity
  - Excel error scan
  - link, contrast and responsive checks
```

### 5.2 Repository map

```
portfolio/
├── index.html                    # central hub
├── ROADMAP.md                    # this document
├── ROADMAP.html / ROADMAP.pdf    # presentation renderings
├── requirements.txt              # pinned Python runtime
├── assets/                       # shared theme, document builder, validation helpers
├── phase-1-sql-retail/
│   ├── sql/                      # 00 schema to 05 analyses
│   ├── analysis/                 # Python pipeline and report builders
│   ├── outputs/
│   │   ├── cleaned/              # analysis-ready CSVs
│   │   ├── results/              # one CSV per analytical question
│   │   └── charts/               # static PNG charts
│   ├── REPORT.html / .pdf
│   ├── DASHBOARD.html / .xlsx
│   └── README.md
├── phase-2-excel-hospitality/
│   ├── data/                     # synthetic source + data dictionary
│   ├── excel/                    # workbook, summary and build script
│   └── README.md
├── phase-3-powerbi-training/
│   ├── data/                     # synthetic star schema
│   ├── powerbi/                  # assets, DAX library, build guide, summary
│   └── README.md
├── phase-4-portfolio/
│   ├── index.html
│   └── docs/                     # case studies, CV, LinkedIn, demo script
└── phase-5-financial-modelling/
    ├── data/                     # synthetic source + data dictionary
    ├── sql/                      # 00 schema to 05 forecast and ROI
    ├── analysis/                 # finance_pipeline.py
    ├── excel/                    # 16-sheet model + builder
    ├── powerbi/                  # 12-table schema, DAX, build guide
    ├── reports/                  # board memo and market research
    ├── outputs/                  # result tables, charts, summary
    └── README.md
```

**External source dependency:** Phase 1 reads the fixed snapshot in `../RetailPro_Project1_Dataset/`, outside this folder. It is **not self-contained** until those files are copied in. A published copy must either include the six source CSVs (with checksums) or document exactly how a reviewer can obtain and place them. Do not publish confidential or restricted source data, and do not silently replace the snapshot.

### 5.3 Naming and scope governance

| Layer | Convention | Rule |
|---|---|---|
| SQL objects | `schema.object` with `stg_`, `cln_`, `mart_` or `vw_` prefixes where applicable | SQL Server object names stay in `snake_case`; no spaces |
| Python pipelines | `snake_case.py`; functions are verb-led (`load_clean`, `compute_rfm`) | One pipeline entry point per phase |
| Result files | `qNN_topic.csv` | One table per question; stable column names |
| JSON summaries | PascalCase keys already used by `summary.json` | Extend with a period suffix; never rename an existing key silently |
| Excel sheets | `Pascal_Case` for multiword sheets (`Budget_vs_Actual`, `BreakEven_ROI`) | Sheet names match the documented workbook map |
| DAX measures | Title Case with `%`, `TTM`, `MTD` suffixes where relevant | Display folders group measures by theme |
| Period-scoped metrics | `Revenue2024`, `Revenue2025`, `RevenueTTM`, `Forecast2026RevenueBase` | A period or scenario must be visible in the name |
| Lifetime metrics | `Revenue (life)` in tables; `RevenueLifetime` if a JSON key is added later | Never use bare `Revenue` for a lifetime figure |
| Scope labels | P&L, cash and budget = Jan 2024-Dec 2025; forecast = 2026; AR = 2025-12-31 | Repeat the scope in every chart or table that could be misread |

### 5.4 SQL versus Python parity {#sql-parity}

**Canonical SQL dialect:** Microsoft T-SQL for SQL Server 2022, compatibility level 160. The Phase 1 and Phase 5 scripts use `GO` batches, `TRY_CONVERT`, `BULK INSERT` guidance and T-SQL window functions. SQLite and DuckDB cannot execute those scripts unchanged, so they are not the canonical test engine.

**Local test engine:** SQL Server 2022 Developer or Express, or the official container:

```powershell
docker run --name portfolio-sql -e "ACCEPT_EULA=Y" `
  -e "MSSQL_SA_PASSWORD=<local-strong-password>" `
  -p 1433:1433 -d mcr.microsoft.com/mssql/server:2022-latest
```

Use `sqlcmd` to run the numbered scripts in order. Keep the password in a local environment variable or secret store; never commit it.

**Which layer is authoritative?** The Python pipeline is the executable source of truth for portfolio figures because it runs without a database and feeds the Excel, Power BI and report builders. SQL is a first-class reporting layer and must reproduce the same results. A disagreement is a defect, not a matter of preference.

**Parity gate**

1. Export each SQL result set to `phase-1-sql-retail/outputs/sql_parity/qNN_topic.csv` with the same grain and column names as the Python result.
2. Match every file pair. Row counts must be exact. Numeric columns must match within ₦0.01 or 0.01 percentage points. Text and date columns must match exactly.
3. Compare as sets, not by row order. Sort by the business key before diffing.
4. Write a parity record to `outputs/validation/sql_python_parity.csv` with step, rows, status and mismatch detail.
5. Fail the release if any pair is missing, has a different row count, or exceeds tolerance. Do not “fix” a mismatch by rounding the Python output after the fact.

For Phase 5, the same rule applies to the financial marts. IRR and NPV are computed in Python and must consume the SQL mart inputs without relabelling or re-scoping them. The 16 post-ETL audit checks remain the SQL-side gate.

---

## 6. Environment and reproducibility {#environment}

### 6.1 Pinned Python environment

| Layer | Tool | Version | Role |
|---|---|---|---|
| Language | Python | **3.14.8** | Pipelines, cleaning, charts |
| Data | pandas | **3.1.2** | Tabular processing |
| Data | numpy | **2.5.5** | Numeric operations and seeding |
| Excel I/O | openpyxl | **3.1.5** | Workbook build and inspection |
| Static charts | matplotlib | **3.11.2** | Report visuals |
| Interactive charts | plotly | **7.2.0** | HTML dashboards |
| Docs | Jinja2 | **3.1.6** | Report templating |
| Docs | Markdown | **3.11.4** | HTML rendering |
| PDF | pypdf | **7.0.0** | PDF inspection and page-count checks |

The direct pins live in `requirements.txt`. Do not replace them with `latest`.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

For a fully resolved lock, install in a clean virtual environment and record the resolved set:

```powershell
python -m pip freeze > requirements-lock.txt
```

Keep `requirements.txt` as the readable direct dependency set. Treat `requirements-lock.txt` as the machine-specific resolution record. Regenerate the lock only with a reviewed dependency change.

### 6.2 Desktop tools and PDF rendering

Excel and Power BI are manual authoring tools. Their outputs are still reproducible, but the application build must be recorded at release time.

| Tool | Release pin | Validation |
|---|---|---|
| Microsoft Excel | Microsoft 365 Apps, Current Channel; exact build recorded in the release record | Recalculate the workbook, scan for `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, then compare key cells to `summary.json` |
| Power BI Desktop | Version recorded in the release record and `powerbi/BUILD_GUIDE.md`; `IRR` support required | Run the DAX validation table against `summary.json`; confirm every page relationship and filter behaves |
| HTML to PDF | Chromium-based Edge or Chrome, exact build recorded | Check page count, no navigation chrome, no clipped tables, all fonts embedded |

`Office16` and a generic “Power BI 2.160” note are not enough on their own. The artefact plus the recorded build is the pin.

### 6.3 Deterministic data generation

| Phase | Source | Seed | Generation command |
|---|---|---|---|
| 1 | Fixed snapshot in `../RetailPro_Project1_Dataset/` | Not applicable | No generator; use the fixed six CSV files |
| 2 | `phase-2-excel-hospitality/data/generate_hospitality_data.py` | **20250101** | `python data/generate_hospitality_data.py` |
| 3 | `phase-3-powerbi-training/data/generate_education_data.py` | **2025** | `python data/generate_education_data.py` |
| 5 | `phase-5-financial-modelling/data/generate_finance_data.py` | **2026** | `python data/generate_finance_data.py` |

Every generator uses one fixed seed. Re-running a generator must produce the documented row counts and KPI values. If a run changes a count or a benchmark, stop and treat it as a regression.

### 6.4 Scripted validation

Run the pipelines from the `portfolio/` root:

```powershell
python phase-1-sql-retail/analysis/retailpro_pipeline.py
python phase-1-sql-retail/analysis/build_dashboard.py
python phase-1-sql-retail/analysis/build_report.py
python phase-2-excel-hospitality/excel/build_hospitality_excel.py
python phase-3-powerbi-training/powerbi/build_powerbi_assets.py
python phase-5-financial-modelling/analysis/finance_pipeline.py
python phase-5-financial-modelling/excel/build_financial_model_excel.py
python phase-5-financial-modelling/powerbi/build_powerbi_assets.py
```

Then run the reconciliation and parity checks in [QA gates](#qa). A release is not complete because a script printed “done”; it is complete when the checks below pass.

---

## 7. Data quality and cleaning rules {#data-quality}

### 7.1 Phase 1 - RetailPro

| Issue | Exact treatment | Result |
|---|---|---|
| Duplicate `OrderDetailID` | Keep **126**; drop **999999** | 22,887 → **22,886** order details |
| Missing discount on `OrderDetailID 501` | Preserve as **NULL** in the cleaned source | Never convert the source to zero |
| Three blank customer cities | Keep customers; relabel “Unknown City” in reports | 3 customers retained |
| Gender variants (`F`, `female`, `M`) | Normalise to `Female` / `Male` | 504 female, 496 male |
| Payment casing (`bank transfer`) | Normalise to `Bank Transfer` | 5 canonical methods |
| Staged versus loaded rows | **33,951** staged; **33,950** loaded after one duplicate detail is removed | Reconciliation variance 0.00 |

The missing discount is NULL in the data layer. The revenue formula treats a missing discount as 0% for arithmetic, but the source record must never be rewritten as a zero-discount sale.

### 7.2 Phase 2 - EcoAdventure Resort

| Issue | Exact treatment | Result |
|---|---|---|
| Duplicate bookings | Sort by `BookingID`; de-duplicate on (`GuestID`, `RoomID`, `CheckInDate`, `CheckOutDate`); keep the first | 1,015 → **1,000**; 15 removed |
| Country variants | Map to a canonical country list | All guests retain a country |
| Blank segment | Fill with `Unknown` | 18 filled |
| Padded names | Trim first and last name | Clean names |
| Status casing | Map to `Confirmed`, `Checked Out`, `Cancelled`, `No Show` | 846 active bookings |
| Mixed payment dates | Parse ISO and `DD/MM/YYYY` | One date type |
| Negative and flagged refunds | `IsRefund = Status = Refunded OR Amount < 0` | 76 refund rows identified |
| Invalid ratings | Treat ratings below 1 or above 5 as missing | 13 nulled |

### 7.3 Phase 3 - Northern Skills Training Centre

| Issue | Exact treatment | Result |
|---|---|---|
| Duplicate enrolments | Sort by `EnrollmentID`; de-duplicate on (`StudentID`, `CourseID`, `StartDate`); keep the first | 2,520 → **2,500**; 20 removed |
| Campus variants | Map to Lagos, Abuja, Kano, Port Harcourt, Ibadan | Canonical campus |
| Gender variants | `F` → `Female`; `M` → `Male` | Canonical gender |
| Missing fees | Keep `FeePaid` blank; do not treat as zero | 80 missing |
| Invalid assessment scores | Set scores below 0 or above 100 to blank | 20 invalid |
| Outcome | Recompute from valid score: **Pass ≥ 50**, otherwise Fail | 3,467 pass, 533 fail on the raw file |

Attendance and assessment rows are filtered to the surviving `EnrollmentID` values after de-duplication. A blank outcome is missing, not a fail.

### 7.4 Phase 5 - Meridian Advisory Partners

| Issue | Exact treatment | Result |
|---|---|---|
| Duplicate invoices | De-duplicate on (`ContractID`, `InvoiceDate`, `Amount`, `Status`); keep first | 10 removed |
| Negative invoices | Remove and log as credit-note errors | 5 removed |
| Clean invoices | 995 raw minus 15 removed | **980** |
| Zero-value contracts | Flag `IsValid = 0`; exclude from profitability | 2 flagged |
| Cost outliers | Flag when `TotalDirectCost > 4 × ExpectedMonthly`; **do not delete** | 3 flagged |
| `ExpectedMonthly` | `NetValue × 60% ÷ DurationMonths`; zero denominator handled | Used only for the outlier flag |
| Mixed invoice dates | Parse with `format="mixed", dayfirst=True` | One date type |
| Missing `PaidDate` | Treat as uncollected; derive ageing from terms | Open AR retained |

The data dictionary must describe the same rule the code executes: **4× expected monthly cost**, not 5× contract median. The 3 flagged cost rows stay in the audit table and are excluded from margin aggregation. Do not silently drop them from the row-count reconciliation.

---

## 8. Phase 1 - Retail | SQL analytics {#phase-1}

### 8.1 Business problem

RetailPro Stores Ltd. is a multi-branch Nigerian retailer. Leadership suspects that headline revenue is flattered by cancelled and returned orders, that discounting is eroding margin on a small set of products, and that branch performance is uneven. The company has raw operational data but no reconciled view of completed sales, customer value or product profitability.

### 8.2 Guiding questions

1. What are true revenue, margin and order KPIs when only completed sales are counted?
2. How do sales trend across months, quarters and weekdays?
3. Which products, categories, branches and regions drive performance?
4. Who are the most valuable customers by RFM, frequency and historical value?
5. How do payments and order statuses behave, and what return/cancel exposure exists?
6. Does discounting pay for itself?
7. Which SKUs are the vital few, and does the ledger reconcile?

### 8.3 Dataset

| Table | Raw rows | Loaded rows | Grain |
|---|---:|---:|---|
| Customers | 1,000 | 1,000 | one row per customer |
| Categories | 8 | 8 | one row per category |
| Products | 50 | 50 | one row per product |
| Branches | 6 | 6 | one row per branch |
| Orders | 10,000 | 10,000 | one row per order |
| OrderDetails | 22,887 | 22,886 | one row per order line |

**Row-count takeaway:** the raw snapshot is 33,951 rows; the clean loaded set is 33,950 rows. The one-row difference is the duplicate order detail. Both numbers are valid at their layer.

### 8.4 Analysis set

The 48-step question set is fixed:

| Block | Steps | Theme |
|---|---|---|
| KPIs and trend | 1-4 | Revenue, orders, AOV, month-over-month trend |
| Product and category | 5-7 | Top sellers, category mix, margin |
| Branch and region | 8-9 | Branch ranking, regional contribution |
| Customers | 10-14 | Top customers, RFM, frequency |
| Payment and status | 15-16 | Payment mix, status breakdown |
| Returns and cancellations | 17-20 | Exposure, rates, patterns |
| Demographics | 21-22 | Gender and city |
| AOV and discounting | 23-29 | Depth, burden and margin relationship |
| Profitability | 30-32 | Product, category and branch profit |
| Time patterns | 33-35 | Quarterly and weekday flows |
| Payment and time | 36-39 | Payment behaviour by day |
| Frequency and value | 40-42 | Loyalty and historical customer value |
| Contribution and Pareto | 43-47 | Vital-few analysis |
| Reconciliation | 48 | Ledger tie-out |

### 8.5 Metric formulas {#phase-1-formulas}

All revenue metrics use **completed orders only**: `OrderStatus = "Completed"`.

| Metric | Formula | Notes |
|---|---|---|
| Gross revenue | `Quantity × SoldUnitPrice` | Before discount |
| Discount amount | `Quantity × SoldUnitPrice × DiscountPct ÷ 100` | Missing `DiscountPct` uses 0% in arithmetic; source stays NULL |
| Net revenue | `GrossRevenue − DiscountAmount` | Reporting revenue basis |
| Cost of goods | `Quantity × CostPrice` | Product cost, not list price |
| Gross profit | `NetRevenue − CostOfGoods` | No operating expense allocation |
| Gross margin | `GrossProfit ÷ NetRevenue × 100` | Not a company net margin |
| AOV | `NetRevenue ÷ distinct OrderID` | Completed orders only |
| Discount rate | `DiscountAmount ÷ GrossRevenue × 100` | 3.41% overall |
| RFM recency | days from customer’s last completed order to the max `OrderDate` | Snapshot = max order date |
| RFM score | `R = 6 − qcut(recency rank, 5) + 1`; `F` and `M` = quintile ranks | Quintiles, not fixed business thresholds |
| Historical CLV | sum of each customer’s completed net revenue | Descriptive, not predicted future value |
| Pareto share | cumulative revenue share after descending sort | Top-decile customer share = **18.32%** |

**RFM segment rules** use the 1-5 scores, not raw thresholds:

- **Champions:** R ≥ 4, F ≥ 4 and M ≥ 4.
- **Loyal:** R ≥ 3 and F ≥ 3.
- **New / Promising:** R ≥ 4 and F ≤ 2.
- **At Risk:** R ≤ 2 and F ≥ 3.
- **Hibernating:** R ≤ 2 and F ≤ 2.
- **Needs Attention:** everyone else.

**Analytical guardrails**

- The discount analysis is descriptive. It compares discounted and undiscounted lines, depth bands and category margin, but it does not control for basket size or category mix in a causal model. Do not claim that discounting caused a margin loss without that test.
- CLV in this phase is historical value, not a predictive lifetime-value model.
- Pareto concentration is moderate: the top 10% of customers produce 18.32% of net revenue. Do not repeat a generic “80/20” claim that the data does not support.
- Missing discount is preserved as NULL in the clean layer; only the calculation treats it as zero.

### 8.6 Benchmarks and acceptance

| Check | Target |
|---|---:|
| Completed orders | 8,415 |
| Completed line items | 19,310 |
| Gross revenue | ₦12,161,029,417.52 |
| Discounts given | ₦414,262,166.24 |
| Net revenue | ₦11,746,767,251.28 |
| Gross profit | ₦2,784,574,550.09 |
| AOV | ₦1,395,931.94 |
| Active customers | 1,000 |
| Top-decile customer revenue share | 18.32% |
| Ledger reconciliation variance | 0.00 |
| Order details after de-duplication | 22,886 |
| Staged / loaded rows | 33,951 / 33,950 |
| Peak month | May |
| Lowest month | November |

A Phase 1 release passes when the pipeline reproduces all 48 result tables, the reconciliation variance is zero, and the SQL exports match the Python outputs within the [parity gate](#sql-parity).

### 8.7 Deliverables

- `sql/00` to `sql/05` - schema, staging, validation, ETL, audit and 48 analyses.
- `analysis/retailpro_pipeline.py` - full reproducible pipeline.
- `REPORT.html` / `.pdf` - problem, method, all 48 steps, conclusions.
- `DASHBOARD.html` - interactive Plotly dashboard.
- `DASHBOARD.xlsx` - workbook with native charts and all result sheets.
- `README.md` - portfolio case study.

**Skills proven:** SQL joins, aggregation and window functions; data-quality auditing; ETL; KPI design; RFM; Pareto; reconciliation; Python automation; report and dashboard design.

---

## 9. Phase 2 - Hospitality | Excel reporting {#phase-2}

### 9.1 Business problem

EcoAdventure Resort is a boutique eco-resort offering rooms, guided tours and packages. Management tracks bookings in scattered spreadsheets and cannot answer basic questions: which packages earn most, when occupancy peaks, which guest segments return, and where cancellations and refunds hurt. The deliverable is a self-service Excel reporting pack that front-desk and finance staff can refresh monthly.

### 9.2 Dataset

The source is synthetic and deterministic: `generate_hospitality_data.py`, seed **20250101**.

| Table | Rows | Grain / key fields |
|---|---:|---|
| Guests | 600 | one row per guest; `GuestID`, country, segment, join date |
| Rooms | 40 | one row per room; `RoomID`, type, nightly rate, capacity |
| Packages | 12 | one row per package; `PackageID`, name, tour flag, price band |
| Bookings | 1,015 raw; 1,000 clean | one row per booking; `BookingID`, guest, room, dates, nights, status |
| Tours | 800 | one row per guided tour booking; `TourID`, `BookingID`, fee |
| Payments | 1,015 | one row per payment; `PaymentID`, `BookingID`, amount, method, status |
| Feedback | 700 | one row per feedback; `FeedbackID`, `BookingID`, rating, date |

### 9.3 Metric formulas {#phase-2-formulas}

| Metric | Formula | Edge case / note |
|---|---|---|
| Active bookings | count of bookings with status `Confirmed` or `Checked Out` | 846 of 1,000 |
| Room nights sold | sum of `Nights` on active bookings | 4,573 |
| Capacity nights | `40 rooms × 365 days` | 14,600; no closures or overbooking modelled |
| Occupancy rate | `RoomNightsSold ÷ CapacityNights × 100` | 31.32% |
| Room revenue | `RatePerNight × Nights` on active bookings | ₦548,643,340 |
| Tour revenue | sum of tour fees attached to active bookings | ₦17,992,318 |
| Total revenue | `RoomRevenue + TourRevenue` | ₦566,635,658 |
| ADR | `RoomRevenue ÷ RoomNightsSold` | ₦119,974.49 |
| RevPAR | `TotalRevenue ÷ CapacityNights` | ₦38,810.66; project convention is total revenue |
| Average nights | mean `Nights` on active bookings | 5.41 |
| Cancellation rate | `(Cancelled + No Show) ÷ all clean bookings × 100` | 15.4%; no-shows count as cancellations |
| Refund rows | count where `Status = Refunded` or `Amount < 0` | 76; refunds are payments, not revenue |
| Average rating | mean of valid ratings 1-5 | 3.64; blanks and invalid values are missing, not zero |
| Package mix | package revenue ÷ active total revenue | `No Package` is included and is the largest line at 24.8% |

**Edge cases**

- A cancelled or no-show booking contributes no room nights and no revenue to the active totals.
- The cancellation rate is a booking-status rate, not a revenue-loss estimate. Lost revenue from cancellations is not in the current outputs.
- Refunds are not subtracted from total revenue because revenue is already recognised on active bookings; the refund count is a payment-control indicator.
- RevPAR is total-revenue RevPAR. State that label wherever it appears; a room-only RevPAR would use room revenue and is not the number shown here.

### 9.4 Target KPIs and acceptance

| KPI | Actual | Review target | Reading |
|---|---:|---:|---|
| Occupancy | 31.32% | ≥ 35% | Below target |
| ADR | ₦119,974.49 | ≥ ₦115,000 | Above target |
| RevPAR (total revenue) | ₦38,810.66 | ≥ ₦38,000 | Above target |
| Cancellation rate | 15.4% | ≤ 12% | Above target |
| Average guest rating | 3.64 | ≥ 4.0 | Below target |
| Refund rows | 76 | monitor | Payment-control signal |
| `No Package` revenue share | 24.8% | ≤ 30% | Within target |

The targets are review thresholds, not historical facts. Keep them labelled as management targets so the actual values remain unambiguous.

**Release checks:** 1,000 clean bookings; 846 active; 486 active guests; 4,573 room nights; 14,600 capacity nights; 18 blank segments filled; 76 refunds; 13 invalid ratings nulled; the workbook opens without repair and contains no formula errors.

### 9.5 Deliverables

- `data/` - seven source CSVs, `DATA_DICTIONARY.md` and issue log.
- `excel/EcoAdventure_Report.xlsx` - cleaned data, pivots, charts, dashboard and notes.
- `excel/build_hospitality_excel.py` - reproducible workbook builder.
- `README.md` - case study.

**Skills proven:** Excel and Power Query, data cleaning, pivot design, dashboard layout, hospitality KPIs, narrative reporting.

---

## 10. Phase 3 - Education | Power BI dashboard {#phase-3}

### 10.1 Business problem

Northern Skills Training Centre is a vocational provider running courses across five campuses. Leadership needs one governed view of enrolment, completion, attendance and fee collection so it can spot at-risk cohorts and improve outcomes. The report must filter by campus, term and course without ambiguous totals.

### 10.2 Dataset

The source is synthetic and deterministic: `generate_education_data.py`, seed **2025**.

| Table | Rows | Grain |
|---|---:|---|
| `DimStudents` | 1,200 | one row per student |
| `DimCourses` | 24 | one row per course |
| `DimInstructors` | 30 | one row per instructor |
| `DimDate` | 365 | one row per day |
| `FactEnrollments` | 2,520 raw; 2,500 clean | one row per enrolment |
| `FactAttendance` | 8,000 | one row per session attendance |
| `FactAssessments` | 4,000 | one row per assessment |

### 10.3 Metric formulas {#phase-3-formulas}

| Metric | Formula | Edge case / note |
|---|---|---|
| Total enrolments | count of `FactEnrollments` rows | 2,500 after de-duplication |
| Active students | distinct `StudentID` in the clean fact | 1,047 |
| Completed enrolments | count where `Status = "Completed"` | 1,370 |
| Completion rate | `Completed ÷ Total enrolments × 100` | 54.8%; all 2,500 in denominator |
| Finished completion rate | `Completed ÷ (Completed + Withdrawn + Failed) × 100` | 72.26%; excludes still-enrolled |
| Withdrawal rate | `Withdrawn ÷ Total enrolments × 100` | Uses all enrolments |
| Failure rate | `Failed ÷ Total enrolments × 100` | Uses all enrolments |
| Attendance % | `SUM(Present) ÷ COUNT(attendance rows) × 100` | 80.13%; only rows linked to clean enrolments |
| Average score | mean of valid `Score` values | 67.44; invalid scores are blank |
| Pass rate | `Pass outcomes ÷ nonblank outcomes × 100` | 86.66%; blank outcomes excluded |
| Fees expected | `SUM(DimCourses[Fee])` for each clean enrolment | ₦257,350,000; missing `FeePaid` does not reduce expected |
| Fees collected | `SUM(FactEnrollments[FeePaid])` | ₦191,975,000; blanks are not zero |
| Collection rate | `Fees collected ÷ Fees expected × 100` | 74.6% |
| Outstanding fees | `Fees expected − Fees collected` | Positive balance |
| MoM growth | `(Current − Previous) ÷ Previous` | `DIVIDE` returns blank when previous is zero or missing |

**Denominator rules**

- Completion rate and finished completion rate answer different questions. Do not use them interchangeably.
- Withdrawals count in the denominator of finished completion but never in the numerator.
- A retake with a different `StartDate` is a separate enrolment; only exact student-course-start duplicates are removed.
- Missing `FeePaid` stays blank. It is included in expected fees through the course fee and excluded from collected fees; it is never imputed as zero.
- Attendance and assessment facts are filtered to surviving enrolment IDs so deleted duplicates do not leak into outcomes.
- The 20 invalid assessment scores are nulled before the average score and pass rate are calculated.

### 10.4 Target KPIs and acceptance

| KPI | Actual | Review target | Reading |
|---|---:|---:|---|
| Completion rate | 54.8% | ≥ 60% | Below target |
| Finished completion | 72.26% | ≥ 75% | Below target |
| Attendance | 80.13% | ≥ 85% | Below target |
| Pass rate | 86.66% | ≥ 80% | Above target |
| Fee collection | 74.6% | ≥ 85% | Below target |
| Average score | 67.44 | ≥ 70 | Below target |

**Release checks:** 2,500 enrolments; 1,047 students; 24 courses; 8,000 attendance rows; 4,000 assessment rows; 20 duplicate enrolments removed; 80 missing fees retained; 20 invalid scores nulled; all relationships validate in the Power BI model.

### 10.5 Dimensional model and SCD rules {#phase-3-model}

| Table | Grain | Primary / foreign keys | SCD handling |
|---|---|---|---|
| `DimStudents` | one row per student | `StudentID` natural PK; target `StudentSK` | Type 2 on `Campus`; Type 1 for spelling or name corrections |
| `DimCourses` | one row per course | `CourseID` natural PK; target `CourseSK` | Type 1 for name or category corrections; Type 2 if fee or duration must be preserved at enrolment |
| `DimInstructors` | one row per instructor | `InstructorID` natural PK; target `InstructorSK` | Type 2 on campus or specialism transfers; Type 1 for spelling |
| `DimDate` | one row per day | `Date` PK | Type 0; static calendar |
| `FactEnrollments` | one row per enrolment | `EnrollmentID` PK; `StudentID`, `CourseID`, `InstructorID`, `StartDate` FKs | Stores target surrogate FKs; natural keys remain for audit |
| `FactAttendance` | one row per session attendance | `AttendanceID` PK; `EnrollmentID` FK | `SessionDate` is a role-playing date |
| `FactAssessments` | one row per assessment | `AssessmentID` PK; `EnrollmentID` FK | `AssessmentDate` is a role-playing date |

**Conformed dimensions:** student, course, instructor and date. The date dimension plays three roles: enrolment start, session date and assessment date.

**SCD target fields:** `ValidFrom`, `ValidTo`, `IsCurrent`, `SourceSystem`, `LoadTimestamp`. Until those columns exist, the model is a Type 1 snapshot. Do not claim Type 2 history that is not stored.

### 10.6 Deliverables

- `data/` - seven CSVs and `DATA_DICTIONARY.md`.
- `powerbi/` - star schema, DAX library, build guide, theme, schema and mockup images.
- `README.md` - case study.

**Skills proven:** dimensional modelling, Power Query, DAX, dashboard UX, education KPIs, drill-through and filter design.

> **Build note:** the `.pbix` is authored in Power BI Desktop from the shipped model, DAX and build guide. The repository ships the data, measures and validation table so the report is reproducible without shipping a proprietary binary.

---

## 11. Phase 4 - Portfolio presentation {#phase-4}

Phase 4 is the packaging and interview-readiness phase. It runs last, in Week 12, and closes at **M5**.

### 11.1 Deliverables

- **GitHub repository** - clean folder structure, per-phase READMEs, runnable code, screenshots.
- **Root README** - portfolio overview, skills matrix, project cards and links.
- **Case studies** - one-page PDFs for Phases 1-3; the Phase 5 board memo is the fourth case study.
- **CV bullets** - quantified, action-verb statements drawn from real results.
- **LinkedIn profile** - headline, About section and featured projects.
- **Demo script** - a five-minute walkthrough for interviews.

### 11.2 Acceptance

- Every case-study number traces to a phase `summary.json` or report.
- No placeholder names, contact details or broken links remain.
- The demo script can be delivered in five minutes without reading from the page.
- Synthetic data and fictional companies are labelled as such.

**Skills proven:** communication, business storytelling, documentation and personal branding.

---

## 12. Phase 5 - Professional services | Financial modelling {#phase-5}

### 12.1 Business problem

Meridian Advisory Partners is a boutique management-consulting firm selling six service lines across Lagos, Abuja, Port Harcourt, remote and international delivery. Revenue grew 81% in 2025, but leadership cannot reconcile revenue, margin, cash and budget on one view. They cannot see which contracts destroy margin and have no defensible 2026 forecast or investment case.

The deliverable is a full FP&A model: cleaned finance data, monthly P&L, cash flow, budget and variance, contract and client profitability, a three-scenario forecast, a break-even and investment case, and a board memo.

### 12.2 Dataset and cleaning

The source is synthetic and deterministic: `generate_finance_data.py`, seed **2026**.

| Table | Raw rows | Treatment | Clean |
|---|---:|---|---:|
| Clients | 64 | Trim; title-case industry; segment and region normalised | 64 (56 active) |
| Contracts | 140 | Flag zero-value contracts | 138 valid |
| Invoices | 995 | 10 duplicates + 5 negatives removed | **980** |
| Contract costs | 1,533 | 3 outliers flagged, not deleted | 1,533 |
| OPEX | 144 | 6 categories × 24 months | 144 |
| Budget | 24 | One row per month | 24 |
| Market / competitors | 6 / 7 | Service-line and firm-level | 6 / 7 |

**Exact rules**

- Invoice duplicates: `(ContractID, InvoiceDate, Amount, Status)`, keep first. 10 removed.
- Negative invoice amounts: remove and log as credit-note errors. 5 removed.
- Cost outlier: `TotalDirectCost > 4 × ExpectedMonthly`, where `ExpectedMonthly = NetValue × 60% ÷ DurationMonths`. 3 flagged; not deleted.
- Zero-value contracts: `ContractValue ≤ 0`; excluded from profitability. 2 flagged.
- Dates: parse with `format="mixed", dayfirst=True`.
- Written-off invoices remain in revenue and are charged to bad debt; they are not open AR.

The 980 clean invoices and 1,533 cost rows are the reconciliation base. A release that changes either count must explain why.

### 12.3 Model tables, grains and keys {#phase-5-model}

| Table | Grain | Primary / foreign keys |
|---|---|---|
| `DimClients` | one row per client | `ClientID` PK |
| `DimContracts` | one row per contract | `ContractID` PK; `ClientID` FK; `ServiceLine` FK |
| `DimServiceLine` | one row per service line | `ServiceLine` PK |
| `DimDate` | one row per day | `Date` PK |
| `DimScenario` | one row per scenario | `ScenarioID` PK |
| `DimCompetitor` | one row per competitor | `Competitor` PK; `IsUs` flag |
| `FactInvoices` | one row per invoice | `InvoiceID` PK; `ContractID`, `ClientID`, `InvoiceDate` FKs |
| `FactContractCosts` | one row per contract-month | `CostID` PK; `ContractID`, `MonthDate` FKs |
| `FactOpex` | one row per month-category | `OpexID` PK; `MonthDate` FK |
| `FactBudget` | one row per month | `MonthDate` PK/FK |
| `FactCashFlow` | one row per month | `CashFlowID` PK; `MonthDate` FK |
| `FactForecast` | one row per scenario-month | `ForecastID` PK; `ScenarioID`, `MonthDate` FKs |

**SCD rules**

| Dimension | Changing attribute | Treatment |
|---|---|---|
| `DimClients` | Industry, segment, region, account manager | Type 1 by default; Type 2 on segment or region if historical segmentation is used for reporting |
| `DimContracts` | Contract value, end date, service line, delivery lead | Type 2 when a change affects historical margin or scope; Type 1 for corrections |
| `DimServiceLine` | Market size or growth | Type 2 by year; current table is a single-year snapshot |
| `DimDate` | Calendar attributes | Type 0 |
| `DimScenario` | Scenario definition | Type 0; scenario keys are fixed |

**Current versus target:** the CSV model uses natural keys. The target semantic model adds surrogate keys (`ClientSK`, `ContractSK`, `DateKey`, `ScenarioSK`) and stores them in facts. Natural keys stay for audit and joins. Until the SCD columns exist, every dimension is a Type 1 snapshot; label it that way.

### 12.4 Financial formulas and conventions {#phase-5-formulas}

**Period:** Jan 2024-Dec 2025 monthly actuals; 2026 forecast. **Currency:** NGN. **Revenue basis:** accrual billings.

| Metric | Exact definition |
|---|---|
| Revenue | Sum of `FactInvoices[Amount]` by `InvoiceDate` month; includes unpaid and written-off invoices |
| Collections | Sum of paid invoice amounts by `PaidDate` |
| Direct cost | Sum of non-outlier `TotalDirectCost` by `MonthDate` |
| Gross profit | `Revenue − DirectCost` |
| Gross margin | `GrossProfit ÷ Revenue` |
| OPEX | Sum of `FactOpex[Actual]` by month |
| Bad debt | Written-off invoice amount by invoice month |
| EBITDA | `GrossProfit − OPEX − BadDebt` |
| EBITDA margin | `EBITDA ÷ Revenue` |
| Closing cash | `OpeningCash + cumulative(Collections − DirectCostPaid − OpExPaid)` |
| DSO | Mean of `max(0, PaidDate − InvoiceDate)` over paid invoices |
| AR total | Open invoices at 2025-12-31: invoice date on or before cutoff, unpaid or paid after cutoff, not written off |
| AR days | `AR total ÷ (TTM revenue ÷ 365)` |
| Overdue | Open invoices where `InvoiceDate + PaymentTermsDays < 2025-12-31` |
| Low-margin contract | Valid contract with gross margin **below 15%** |
| Top-20% client share | Revenue share of the top `ceil(20% × client count)` clients by revenue |
| Revenue budget variance | `Actual − Budget`; negative means below budget |
| OPEX budget variance | `Actual − Budget`; negative means favourable |
| Break-even revenue | `(TTM OPEX + TTM BadDebt) ÷ TTM gross margin` |
| Margin of safety | `(TTM revenue − BreakEven) ÷ TTM revenue` |
| Payback | `Investment ÷ Annual incremental gross profit × 12` |
| 3-year ROI | `(3 × Annual gross profit − Investment) ÷ Investment` |
| NPV | `Σ CashFlow_t ÷ (1 + r)^t`, with `t = 0..3` |
| IRR | Discount rate where NPV = 0 |

**Cash-flow convention:** opening cash is **₦650,000,000**. Collections are recognised in the month cash is received. Direct cost and OPEX are assumed paid in the month incurred; there is no payables lag, capex, tax or interest in the operating cash flow. The forecast uses a collection rate, not an explicit DSO roll-forward.

**Revenue versus cash:** an unpaid invoice increases revenue and AR, not cash. A written-off invoice remains in revenue and is charged to bad debt. Never call revenue “cash collected”.

### 12.5 Benchmarks {#phase-5-benchmarks}

**P&L and cash**

| Metric | Exact value | Display |
|---|---:|---:|
| Revenue 2024 | ₦1,467,826,846 | ₦1,467.8m |
| Revenue 2025 / TTM | ₦2,663,148,406 | ₦2,663.1m |
| Revenue growth 2025 | 81.4% | +81.4% |
| Gross profit TTM | ₦860,318,105 | ₦860.3m |
| Gross margin TTM | 32.3045% | 32.3% |
| EBITDA TTM | ₦385,292,376 | ₦385.3m |
| EBITDA margin TTM | 14.4676% | 14.5% |
| OPEX TTM | ₦416,967,000 | ₦417.0m |
| Bad debt TTM | ₦58,058,729 | ₦58.1m |
| Closing cash, Dec 2025 | ₦349,131,974 | ₦349.1m |

**Working capital and contracts**

| Metric | Exact value | Display |
|---|---:|---:|
| DSO | 79.3289 days | 79.3 days |
| AR total | ₦682,900,972 | ₦682.9m |
| AR days | 93.5956 days | 93.6 days |
| Overdue AR | ₦487,062,836 | ₦487.1m |
| Valid contracts | 138 | 138 |
| Active clients | 56 | 56 |
| Average contract margin | 34.0748% | 34.1% |
| Low-margin contracts | 17 of 138 | 17 |
| Top-20% client revenue share | 40.7549% | 40.75% |
| Clients needed for 80% of revenue | 32 | 32 |

**Budget, forecast, investment and market**

| Metric | Exact value | Display |
|---|---:|---:|
| Revenue budget variance | −₦140,424,748 | −₦140.4m |
| OPEX budget variance | −₦10,491,000 | −₦10.5m |
| Break-even revenue | ₦1,470,460,758.23 | ₦1,470.5m |
| Margin of safety | 44.7849% | 44.8% |
| 2026 base revenue | ₦2,970,658,241.33 | ₦2,970.7m |
| 2026 base EBITDA | ₦280,723,932.65 | ₦280.7m |
| 2026 base closing cash | ₦447,123,620.08 | ₦447.1m |
| Investment payback | 19.0476 months | 19.1 months |
| 3-year ROI | 0.89 | 89% |
| NPV at 18% | ₦44,375,033.47 | +₦44.4m |
| IRR | 40.0803% | 40.1% |
| TAM 2025 | ₦44,900,000,000 | ₦44.9bn |
| Overall market share | 5.9313% | 5.93% |
| Weighted market growth | 12.7394% | 12.74% |
| HHI | 288.09 | 288.09 |

### 12.6 Forecast scenarios {#phase-5-scenarios}

The forecast uses a monthly driver model for 2026:

- **Starting revenue:** mean of the last three months of 2025 = **₦236,599,411.33**.
- **Seasonality:** 2025 monthly revenue divided by the 2025 mean, then renormalised to a mean of 1.
- **Direct-cost ratio:** last six months of 2025 = **74.6208%** of revenue.
- **Bad-debt rate:** last six months of 2025 = **1.8488%** of revenue.
- **OPEX:** December 2025 OPEX = **₦33,961,000**, growing **0.4% per month**.
- **Opening cash:** **₦349,131,974**.

| Scenario | Pipeline key | Monthly revenue growth | Collection rate | Other drivers |
|---|---|---:|---:|---|
| **Base** | `Base` | 0.7% | 92% | Same direct-cost, bad-debt and OPEX assumptions |
| **Recovery** | `Best` | 1.3% | 95% | Same direct-cost, bad-debt and OPEX assumptions |
| **Downside** | `Worst` | -0.4% | 85% | Same direct-cost, bad-debt and OPEX assumptions |

`Recovery` and `Downside` are display labels for the existing `Best` and `Worst` pipeline keys. Do not rename the output columns without updating the workbook, Power BI model and summary keys. The current model does not flex the direct-cost ratio or bad-debt rate by scenario; if you change those, label the result as a sensitivity, not the base scenario.

**Forecast check:** base 2026 revenue must equal **₦2,970,658,241.33**, base EBITDA **₦280,723,932.65**, and base cash **₦447,123,620.08**.

### 12.7 Break-even and investment case

**Break-even**

- TTM fixed costs = OPEX + bad debt = **₦475,025,729**.
- TTM gross margin = **32.3045%**.
- Break-even revenue = **₦1,470,460,758.23**.
- Margin of safety = **44.7849%**.

This break-even treats OPEX and bad debt as fixed and direct cost as variable through the gross margin. It is an annual planning measure, not a monthly cash break-even.

**Investment case**

- Investment: **₦120,000,000** at `t = 0`.
- Incremental revenue: **₦180,000,000** per year.
- Incremental gross margin: **42%**.
- Annual incremental gross profit: **₦75,600,000**.
- Payback: **19.0476 months**.
- 3-year ROI: **0.89**.
- NPV at **18%**: **+₦44,375,033.47**.
- IRR: **40.0803%**.

**Method:** annual end-of-year cash flows, `Y0 = -₦120m`, `Y1-Y3 = ₦75.6m`. The 18% rate is the firm’s investment hurdle, not a calculated WACC. No terminal value, tax, inflation, financing cost or incremental working capital is included. If any of those are added, rerun the model and label the result as a different valuation case.

### 12.8 Scope governance for Phase 5

- P&L, cash, budget and variance: **Jan 2024-Dec 2025**.
- Contract, client, service-line, segment and region tables: **full contract life**, including 2026 billings.
- Lifetime revenue: **₦5.03bn**. Two-year P&L revenue: **₦4.13bn**.
- AR and DSO: point-in-time at **2025-12-31**; DSO uses paid invoices only.
- Forecast: **2026**; scenario keys are `Base`, `Best`, `Worst`.

Every table that mixes scope must carry the label `Revenue (life)` or the period in the title. The board memo and workbook must repeat the scope note near the first relevant table.

### 12.9 Deliverables and acceptance

- `sql/00` to `sql/05`; `analysis/finance_pipeline.py`; 15 result tables; charts; `summary.json`.
- `excel/Financial_Model.xlsx` - 16 sheets, 9 native charts, 0 error cells.
- `powerbi/data/*.csv` - 12 tables; `DAX_LIBRARY.md`; `BUILD_GUIDE.md`; theme; schema and mockup.
- `reports/EXECUTIVE_RECOMMENDATIONS.*` and `reports/MARKET_COMPETITOR_RESEARCH.*` in Markdown, HTML and PDF.
- `README.md` - case study, scope note and reproduction steps.

**Release checks:** 980 clean invoices; 1,533 cost rows; 138 valid contracts; 56 active clients; 3 outliers flagged and not deleted; Excel error scan clean; key model cells match `summary.json`; Power BI validation table matches; every report number traces to the summary.

**Skills proven:** financial modelling, budgeting and variance, contract and client profitability, working capital and AR ageing, scenario forecasting, break-even, NPV/IRR/payback, market sizing, star schema, DAX, Excel dashboarding and board-level writing.

---

## 12A. Phases 6–16 — Cross-industry SQL audits {#phases-6-16}

These eleven phases extend the Phase 1 48-step audit standard to synthetic datasets exported from local SQL Server models. Each folder contains `REPORT.html` / `.pdf`, `DASHBOARD.html` / `.xlsx`, SQL scripts, a Python pipeline, result CSVs, charts, `summary.json` and a case-study `README.md`. **Every figure is a simulated result on synthetic data; 0 DQ issues were recorded in each phase; none are deployed.**

| Phase | Folder | Industry | Simulated headline result | Status |
|---|---|---|---|---|
| 6 | `phase-6-real-estate` | Real estate | $182.12m revenue, $164.32m gross profit | Completed · Documented · Tested (DQ 0) |
| 7 | `phase-7-finance` | Finance | $18.65m revenue, −$5.12m net income | Completed · Documented · Tested (DQ 0) |
| 8 | `phase-8-oil-gas` | Oil, gas & energy | 5.51m BOE, $8.81m downtime cost | Completed · Documented · Tested (DQ 0) |
| 9 | `phase-9-healthcare` | Healthcare | 3,500 admissions, 111 min avg wait | Completed · Documented · Tested (DQ 0) |
| 10 | `phase-10-logistics` | Logistics | 12,000 deliveries, 55.42% on-time | Completed · Documented · Tested (DQ 0) |
| 11 | `phase-11-telecom` | Telecom | $3.16m revenue, 3.28% churn | Completed · Documented · Tested (DQ 0) |
| 12 | `phase-12-education` | Education | 900 students, 87.38% attendance | Completed · Documented · Tested (DQ 0) |
| 13 | `phase-13-agriculture` | Agriculture | $14.81m revenue, $13.20m gross profit | Completed · Documented · Tested (DQ 0) |
| 14 | `phase-14-marketing` | Marketing | $1.08m revenue, 3.14 blended ROAS | Completed · Documented · Tested (DQ 0) |
| 15 | `phase-15-hr` | HR | 514 active headcount, 40.2% 2-yr attrition | Completed · Documented · Tested (DQ 0) |
| 16 | `phase-16-government` | Government | $10.98bn budget, 82.7% collection efficiency | Completed · Documented · Tested (DQ 0) |

---

## 13. Build sequence and milestones {#timeline}

This is the original 12-week development plan and project milestones (now completed). It follows build order. Phase 4 is the final packaging step even though it is numbered fourth. Phases 6–16 were added as a cross-industry extension following the same 48-step standard.

| Week | Build focus | Key output | Gate |
|---|---|---|---|
| 1 | Phase 1 - frame, audit, model, clean | Schema, staging and data-quality log | Source counts reconcile |
| 2 | Phase 1 - ETL and first 24 analyses | Pipeline stage 1 and result tables | Completed-only totals match |
| 3 | Phase 1 - remaining analyses, report, dashboards | REPORT, DASHBOARD, README | **M1:** 48 steps and zero variance |
| 4 | Phase 2 - generate data, Power Query, pivots | Clean workbook and pivots | 1,000 bookings; 846 active |
| 5 | Phase 2 - charts, dashboard, write-up | Excel report and README | **M2:** KPI and target table complete |
| 6 | Phase 3 - generate data, model, Power Query | Star schema and clean model | 2,500 enrolments; relationships valid |
| 7 | Phase 3 - DAX and report pages | Dashboard pages | Measures match `summary.json` |
| 8 | Phase 3 - polish, screenshots, docs | Power BI pack and build guide | **M3:** DAX validation passes |
| 9 | Phase 5 - finance data, SQL model, audit | Clean marts and result tables | 980 invoices; 16 audit checks pass |
| 10 | Phase 5 - Excel model and Power BI pack | 16-sheet workbook and star schema | **M4a:** zero Excel errors |
| 11 | Phase 5 - forecast, reports, QA | Board memo and market report | **M4:** forecast and investment case reconcile |
| 12 | Phase 4 - GitHub, README, case studies, CV, LinkedIn, demo, final QA | Presentation pack | **M5:** all release gates pass |
| Extension | Phases 6–16 - 11 × 48-step SQL audits | Reports, dashboards, case-study READMEs | **M6–M16:** DQ 0; synthetic/simulated labels present |

**Milestones**

- **M1 (end Week 3):** Phase 1 fully reconciled and published.
- **M2 (end Week 5):** Phase 2 Excel pack complete.
- **M3 (end Week 8):** Phase 3 Power BI report complete.
- **M4 (end Week 11):** Phase 5 FP&A model, forecast and board memo complete.
- **M5 (end Week 12):** portfolio live and presentation-ready.

---

## 14. Skills matrix {#skills}

Legend: **I** = introduced, **A** = applied, **D** = demonstrated at portfolio level.

| Skill | Phase 1 | Phase 2 | Phase 3 | Phase 4 | Phase 5 |
|---|:---:|:---:|:---:|:---:|:---:|
| Data-quality auditing | D | A | A |  | D |
| SQL joins, windows and CTEs | D |  | I |  | D |
| Python and pandas | D | I | I |  | D |
| Excel, Power Query and pivots |  | D | A |  | D |
| Dimensional modelling | A |  | D |  | D |
| DAX |  |  | D |  | D |
| Data visualisation | A | D | D | A | D |
| Dashboard UX | A | A | D |  | D |
| Financial modelling and FP&A |  | I |  |  | D |
| Budgeting and variance |  | I |  |  | D |
| Forecasting, NPV and IRR |  |  |  |  | D |
| Market and competitor research |  |  |  |  | D |
| Business storytelling | A | A | A | D | D |
| Documentation | D | D | D | D | D |

Read the matrix as evidence, not a self-rating. Each **D** should have a linked artefact in the phase section. Phases 6–16 extend the same SQL, Python, Excel, visualisation, storytelling and documentation evidence across eleven additional industries.

---

## 15. Risk register {#risks}

| Risk | Impact | Mitigation |
|---|---|---|
| SQL Server unavailable locally | T-SQL scripts cannot be executed | Use SQL Server 2022 Developer or the official container; Python remains the runnable source of truth; mark SQL parity as unverified |
| Environment drift | Results change without a code change | Use `requirements.txt`; run `pip check`; regenerate a reviewed lock in a clean venv |
| Phase 1 source snapshot missing | Pipeline cannot rebuild from raw data | Keep the fixed `RetailPro_Project1_Dataset` snapshot with a checksum or publish a checksummed copy; document the external dependency if data cannot be published |
| Desktop application version drift | Excel or Power BI output differs | Record the exact Excel and Power BI builds; validate against `summary.json`; never rely on “latest” |
| SQL versus Python divergence | Two versions of the truth | Run the parity gate; fail the release on row-count or tolerance mismatch |
| Cost-outlier rule drift | Cleaning does not match the data dictionary | Code is canonical: `> 4 × ExpectedMonthly`; update the dictionary and audit log |
| Lifetime versus period revenue confusion | Board or recruiter misreads a KPI | Use `Revenue (life)`, `Revenue2025`, `RevenueTTM` and `Forecast2026` labels; repeat the scope note |
| RevPAR definition mismatch | Hospitality comparison is wrong | Label total-revenue RevPAR; do not compare directly with room-only RevPAR |
| Excel formula errors after edits | Wrong board numbers | Recalculate, scan for `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`; compare key cells to summary |
| Missing fees treated as zero | Overstated collection rate | Keep `FeePaid` blank; include expected fee from the course; disclose missing count |
| Forecast margin assumption | Plan overstates earnings | Show Base, Recovery and Downside; flag any change to direct-cost ratio as a sensitivity |
| Scope creep across 48 steps | Slipped timeline | Fixed question set; time-box each block; publish the six-step method |
| Credential exposure | Security incident | Never commit local credentials; keep secrets in environment variables; scan the tree before publishing |
| Synthetic data looks unrealistic | Weakens credibility | Document generators, seeds and assumptions; present the portfolio as a method demonstration |
| Phase numbering confusion | Reviewer thinks Phase 4 precedes Phase 5 | Use the build-order table and milestone IDs; quote “Phase 5 (M4)” when sequence matters |

---

## 16. Glossary {#glossary}

- **ADR** - Average Daily Rate; room revenue divided by room nights sold.
- **AR** - Accounts receivable; open invoices at a point in time.
- **AR days** - AR total divided by average daily TTM revenue.
- **AOV** - Average Order Value; net revenue divided by distinct completed orders.
- **Canonical dialect** - the SQL version treated as authoritative; here, T-SQL for SQL Server 2022.
- **CLV** - Customer Lifetime Value; in Phase 1 it is historical net revenue, not a prediction.
- **DAX** - Data Analysis Expressions; Power BI measure language.
- **DSO** - Days Sales Outstanding; mean days from invoice to payment for paid invoices.
- **EBITDA** - Earnings before interest, tax, depreciation and amortisation.
- **ETL** - Extract, Transform, Load.
- **FP&A** - Financial Planning and Analysis.
- **Grain** - the business meaning of one row in a table.
- **HHI** - Herfindahl-Hirschman Index; sum of squared market shares × 10,000.
- **Hurdle rate** - the minimum return required for an investment; the Phase 5 NPV uses 18%.
- **IRR** - Internal Rate of Return; the discount rate at which NPV is zero.
- **MoS** - Margin of Safety; `(revenue − break-even) ÷ revenue`.
- **NPV** - Net Present Value; discounted incremental cash flows.
- **Parity** - agreement between the SQL result and the Python result at the same grain.
- **Pareto** - contribution concentration; the vital-few analysis.
- **RFM** - Recency, Frequency, Monetary customer segmentation.
- **SCD Type 1** - overwrite a changed attribute; no history.
- **SCD Type 2** - add a new row with validity dates; preserve history.
- **Star schema** - fact tables surrounded by conformed dimensions.
- **Surrogate key** - a generated key used in the warehouse; the natural key remains the business key.
- **TAM** - Total Addressable Market.
- **TTM** - Trailing twelve months; here Jan-Dec 2025.

---

## 17. Definition of done and QA gates {#qa}

A deliverable is **done** only when all applicable gates pass. A clean script run is not enough.

### 17.1 Data gates

- Source snapshot, generator and seed are documented.
- Re-running a generator reproduces the documented row counts.
- Duplicate, negative, invalid and outlier treatments match the phase rules.
- Flagged rows remain auditable; nothing is silently deleted.
- Missing fees, ratings and discounts remain missing, not zero.

### 17.2 Code and parity gates

- `python -m pip check` reports no broken requirements.
- Every pipeline exits with code 0 from the documented entry point.
- SQL results and Python results match at the same grain: row counts exact; numeric tolerance ₦0.01 or 0.01 percentage points; text and dates exact.
- Missing or extra result files fail the release.
- The parity record is saved with step, row counts, status and mismatch detail.

### 17.3 Reconciliation gates

- Phase 1: 8,415 completed orders; 19,310 lines; net ₦11,746,767,251.28; gross ₦12,161,029,417.52; discounts ₦414,262,166.24; variance 0.00.
- Phase 2: 1,000 bookings; 846 active; 4,573 room nights; 31.32% occupancy; ₦566,635,658 total revenue.
- Phase 3: 2,500 enrolments; 54.8% completion; 80.13% attendance; 86.66% pass rate; 74.6% collection.
- Phase 5: 980 invoices; 138 valid contracts; ₦2,663,148,406 TTM revenue; 32.3045% gross margin; ₦385,292,376 EBITDA; ₦349,131,974 closing cash; 17 low-margin contracts.
- Phases 6–16: 0 DQ issues per phase; every simulated headline figure traces to that phase's `summary.json`.
  - **Scope clarification:** `0 DQ issues` refers to the narrow `dq_issues` fields in `summary.json` (e.g. Phase 7 counts Step 45 orphans + Step 46 negative amounts only). Expanded Python DQ checks (`293` checks in `outputs/dq_audit_log_consolidated.csv`: `288` PASS, `0` FAIL, `5` WARN, `0` SKIP) and pytest tests (`tests/`) now supplement this evidence. Phase 7 AR/AP subledger-vs-GL variances remain non-zero and are logged as `WARN` (see root `README.md` DQ scope note). Table labels `Tested (DQ 0)` denote data-quality evidence, not comprehensive unit-test coverage.
- Every headline number in prose matches a value in a phase `summary.json`.

### 17.4 Spreadsheet and semantic-model gates

- Excel recalculates with **zero** formula-error cells: `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`.
- Workbook key cells match `summary.json`.
- Power BI relationships validate; every page filter behaves; the DAX validation table matches `summary.json`.
- The `.pbix` build is described honestly; the repository does not claim to ship an automated `.pbix`.

### 17.5 Presentation gates

- Markdown, HTML and PDF render the same content and figures.
- Anchor links resolve; no broken relative links.
- Tables remain readable at narrow widths and in print.
- Light and dark contrast pass; charts are legible with labelled axes and units.
- PDF page count is stable; no navigation chrome appears in the PDF.
- No placeholder names, secrets, private URLs or original-data mutations remain.
- Every case study carries a synthetic-data disclaimer, labels financial figures as simulated results, states completion status and distinguishes reproducible work from what requires Power BI Desktop.

### 17.6 Release commands

Run these from `portfolio/`:

```powershell
python -m pip check
python -m compileall -q phase-1-sql-retail phase-2-excel-hospitality phase-3-powerbi-training phase-5-financial-modelling phase-6-real-estate phase-7-finance phase-8-oil-gas phase-9-healthcare phase-10-logistics phase-11-telecom phase-12-education phase-13-agriculture phase-14-marketing phase-15-hr phase-16-government
python phase-1-sql-retail/analysis/retailpro_pipeline.py
python phase-1-sql-retail/analysis/build_dashboard.py
python phase-1-sql-retail/analysis/build_report.py
python phase-2-excel-hospitality/excel/build_hospitality_excel.py
python phase-3-powerbi-training/powerbi/build_powerbi_assets.py
python phase-5-financial-modelling/analysis/finance_pipeline.py
python phase-5-financial-modelling/excel/build_financial_model_excel.py
python phase-5-financial-modelling/powerbi/build_powerbi_assets.py
python assets/build_docs.py ROADMAP.md ROADMAP.html "Data Analytics Portfolio - Master Roadmap"
```

Then run the SQL parity check when a SQL Server instance is available, regenerate `ROADMAP.pdf` from `ROADMAP.html`, and complete the visual review. A release is blocked if any gate has no evidence.

---

*End of roadmap. Start with Phase 1 and build in the sequence above.*
