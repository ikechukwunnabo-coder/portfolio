You are a principal analytics engineer, BI architect, and FP&A director. Review and rewrite my Data Analytics Portfolio Roadmap (`ROADMAP.md` / `ROADMAP.html`) to elevate it to production-grade rigor across UI/UX, technical/data engineering, KPI formulas, and financial modelling.

Preserve ALL existing factual figures, currency (`₦`), dataset row counts, cleaning rules, deliverables, and target benchmarks unless explicitly flagged below. Do not invent fake metrics that contradict existing benchmarks.

Apply the following improvements systematically:

### 1. UI/UX, Structure & Readability
- Replace `[Your Name]` with a clean, structured author/reviewer metadata block.
- Add a concise "How to Navigate This Roadmap" guide near the top tailored to hiring managers, data/BI leads, and FP&A reviewers, with clear anchor links/navigation cues.
- Resolve the phase numbering vs. timeline sequence mismatch (Phase 4 is listed in Week 12 while Phase 5 runs in Weeks 9–11, and folder names use `phase-4-portfolio` and `phase-5-financial-modelling`). Either align the phase numbering/folder structure or explicitly explain the sequencing logic and milestone IDs (`M1`–`M5`) so there is zero ambiguity.
- Tighten dense multi-column tables and add brief takeaway callouts/bullets so tables remain easy to scan on narrower screens and side panels.

### 2. Technical & Data Engineering Architecture
- **SQL vs. Python Parity:** Address the portable T-SQL vs. Python execution model by specifying a canonical SQL dialect standard (and local test engine such as SQLite/DuckDB/SQL Server) plus automated parity checks comparing SQL outputs against Python `pandas` outputs.
- **Environment Pinning & Reproducibility:** Replace unpinned `"latest"` versions (`numpy / latest`, `pandas 3.1.2 / latest`) and desktop-only tool notes (`Office16`, Power BI Desktop `2.160`) with pinned environment specs (`requirements.txt` / lockfile guidance) and scripted validation steps.
- **Deterministic Synthetic Data & Cleaning Rules:** Specify deterministic random seeds, data-generation script references, and exact row-level handling for all planted anomalies across Phases 2, 3, and 5 (including how Phase 5's `10 duplicates + 5 negatives removed` and `3 outliers flagged, not deleted` are implemented and audited).
- **Dimensional Modelling & SCD Rules:** For Phase 3 (`Northern Skills Training Centre`) and Phase 5 (`12-table star schema`), define table grains, primary/foreign/surrogate keys, conformed dimensions, and Slowly Changing Dimension (SCD Type 1 vs. Type 2) handling for changing attributes (e.g., campus/instructor transfers, client segment shifts).
- **Semantic Naming & Scope Governance:** Enforce strict naming conventions across SQL views, Python pipelines, `summary.json`, Excel sheets, and DAX measures so period-scoped figures (e.g., Jan 2024–Dec 2025 P&L/cash/budget) are never conflated with contract-lifetime figures (`₦5.03bn` lifetime revenue vs. `₦4.13bn` two-year P&L total in Phase 5).
- **Automated QA Gates:** Expand the "Definition of Done" with concrete automated validation checks (zero Excel formula errors such as `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, exact reconciliation to `summary.json` and SQL/Python outputs, and required artifact checks).

### 3. KPI Formulas & Analytical Methodology
- **Phase 1 (RetailPro):** Define exact formulas and methodology for RFM scoring (quintiles vs. business thresholds), CLV (historical vs. predictive), gross/net margin, discount impact (controlling for basket size and category mix), and Pareto concentration.
- **Phase 2 (EcoAdventure Resort):** Add concrete target KPIs, data-cleaning rules, acceptance criteria, and exact formulas/edge cases for Occupancy Rate, ADR (Average Daily Rate), RevPAR, cancellation/refund impact, package revenue mix, and guest ratings.
- **Phase 3 (Northern Skills Training Centre):** Add concrete target KPIs, data-cleaning rules, acceptance criteria, and exact formulas/edge cases for Enrolment Count, Completion Rate, Pass Rate, Attendance %, Fee Collection Rate, and MoM Growth (including how withdrawals, retakes, and missing fees are handled).

### 4. Financial Model & Valuation Rigor (Phase 5 — Meridian Advisory Partners)
- Document the exact financial formulas and modelling conventions behind `₦1,467.8m` (2024) and `₦2,663.1m` (2025) revenue, `₦860.3m` gross profit (`32.3%` margin), `₦385.3m` EBITDA (`14.5%` margin), `₦349.1m` closing cash, `₦682.9m` AR / `₦487.1m` overdue, `79.3` days DSO, `17 of 138` low-margin contracts, `−₦140.4m` budget variance, `₦1,470.5m` break-even / `44.8%` Margin of Safety, `₦2,970.7m` base 2026 forecast (`₦280.7m` EBITDA, `₦447.1m` cash), and `+₦44.4m` NPV / `40.1%` IRR / `19.1` months payback.
- Specify the discount rate/hurdle rate methodology, monthly vs. annual cash flow timing and working capital/DSO assumptions, break-even/MoS formulas, and explicit driver assumptions across the Base, Recovery, and Downside scenarios.

Output the complete, polished roadmap cleanly in Markdown so I can save it directly as `ROADMAP.md` and render `ROADMAP.html` / `ROADMAP.pdf`.