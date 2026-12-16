# Portfolio Report UI/UX Standard (Phase 1 Exact Pattern)

Use this for every new phase REPORT.html / uild_report.py so report UI/UX and document structure match Phase 1 (phase-1-sql-retail) exactly.

## Canonical reference
- phase-1-sql-retail/analysis/build_report.py
- phase-1-sql-retail/REPORT.html
- phase-1-sql-retail/assets/doc.css + ../assets/theme.css + ../assets/theme.js

## Required page structure (same order as Phase 1)
- <!doctype html><html lang="en">... <body><main class="wrap"> ... </main></body></html>
- Header: eyebrow (Data Analytics Portfolio · Phase X · ...), H1 (teal underline style), lead paragraph, meta table (meta-table) with Analyst/Date/Dataset/Tools/Scope.
- Executive summary (summary paragraph + KPI grid + key findings + recommendations).
- 1. Problem statement (+ objectives).
- 2. Data & methodology (table + method note).
- 3. Data quality & cleaning decisions/controls.
- 4. Reconciliation & benchmark notes (or ETL/audit/reconciliation equivalent).
- 5. The 48-step analysis with TOC (class="toc") and grouped steps (class="group-head").
- 6. Dashboards / deliverables section.
- 7. Conclusions & recommendations.
- Appendix A — Reproducibility.
- Footer note.

## Required component classes/markup
- KPI grid: <div class="kpi-grid"> with <div class="kpi"><span class="label">...</span><span class="value">...</span></div> (4-column; no note spans).
- Step: <div class="step" id="stepN"> + <h3><span class="num">Step N.</span> ...</h3> + <div class="q">...</div>.
- SQL: <details class="sql" open><summary>SQL - Step N</summary><pre><code>...</code></pre></details>.
- Result table: <div class="table-wrap"><table class="data">...
- Chart (when relevant): <figure class="chart"><img alt="chart" src="..."></figure> inside the step.
- Insight: <div class="insight"><strong>Insight.</strong> ...</div>.

## Do not use
- No exec-grid / exec-card, no chart-card grid, no why/findings blocks, no KPI 
ote spans, no replacing Insight. label.

## Build checklist
1. Copy Phase 1 builder structure and adapt content/metrics only.
2. Keep section order + class names aligned with Phase 1.
3. Regenerate REPORT.html and print REPORT.pdf (Edge headless).
4. Verify: required sections present, TOC/group heads present, 48 steps, Phase 1 component classes.

## Applied
- Phase 6, 7, 8, 9 report builders/HTML/PDF aligned to this Phase 1 structure.
