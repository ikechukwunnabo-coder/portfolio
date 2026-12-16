# Phase 3 — Education · Power BI

**Northern Skills Training Centre — Enrolment, Attendance & Outcomes Analytics (2025)**

A Power BI project that models enrolment, attendance, assessment and fee data as a clean
star schema, with a documented DAX library and a reproducible report build guide.

| | |
|---|---|
| **Industry** | Education / EdTech |
| **Core stack** | Power BI Desktop · DAX · Power Query · star schema |
| **Period** | 2025 |
| **Currency** | Nigerian Naira (₦) |
| **Grain** | one row per enrolment (student × course × start date) |

---

## Business problem

Northern Skills Training Centre runs six course categories across five campuses. Leadership
could not see, in one place, how many students enrol and finish, who attends, how they score,
and how much fee income is actually collected. The ask: a single interactive Power BI report
that answers those questions and flags where performance is slipping.

## Dimensional model

```
DimStudents ─┐                     ┌─ DimInstructors
             ├──► FactEnrollments ◄┤
DimCourses  ─┘        │  ▲         └─ DimDate
                      │  │
        FactAttendance│  │FactAssessments
                      └──┘
```

| Table | Grain | Rows |
|---|---|---:|
| DimStudents | student | 1,200 |
| DimCourses | course | 24 |
| DimInstructors | instructor | 30 |
| DimDate | day | 365 |
| FactEnrollments | enrolment | 2,520 raw → **2,500** clean |
| FactAttendance | session attendance | 8,000 |
| FactAssessments | assessment | 4,000 |

Relationships and role-playing dates are documented in `powerbi/BUILD_GUIDE.md` §3.

## Headline results

| Metric | Value |
|---|---|
| Enrolments (clean) | **2,500** |
| Active students | **1,047** |
| Courses / instructors | **24 / 30** |
| Completion rate | **54.8%** (72.3% of finished) |
| Attendance | **80.1%** |
| Average assessment score | **67.4 / 100** |
| Pass rate | **86.7%** |
| Fees expected | **₦257.35m** |
| Fees collected | **₦191.98m** |
| Collection rate | **74.6%** (₦65.4m outstanding) |

**Selected findings**

- **Software Development** is the largest category (527 enrolments) and completes at **56.9%**
  — the strongest of the six categories; **Design** trails at **53.2%**.
- Enrolment is stable through the year, peaking in **March (234)** and **July (231)**,
  suggesting two natural intake windows rather than one.
- **80.1% attendance** sits below the 85% target; combining that with a **74.6% fee collection
  rate** makes attendance and payment follow-up the two biggest levers.
- Assessment quality is healthy (**86.7% pass**, **67.4 average**), so the dropout risk is
  operational (attendance/fees) rather than academic.

## Deliverables

| File | Description |
|---|---|
| `data/*.csv` | Seven-file star schema (dims + facts) with planted DQ issues |
| `data/DATA_DICTIONARY.md` | Schema, relationships, planted issues, cleaning rules |
| `data/generate_education_data.py` | Reproducible data generator (seed 2025) |
| `powerbi/DAX_LIBRARY.md` | 25+ measures and calculated columns, organised by folder |
| `powerbi/BUILD_GUIDE.md` | Step-by-step Power BI Desktop build (load → clean → model → 5 pages → QA) |
| `powerbi/build_powerbi_assets.py` | Cleans data, computes KPIs, renders schema + layout |
| `powerbi/star_schema.png` | Dimensional model diagram |
| `powerbi/dashboard_mockup.png` | Target report layout |
| `powerbi/summary.json` | Machine-readable KPI summary |

## Report pages (target)

1. **Overview** — KPI cards, monthly enrolments, completion by category, campus share, course table.
2. **Trends** — monthly combo, category × quarter matrix, decomposition tree, MTD/MoM.
3. **Courses** — ranked bar, score-vs-completion scatter, course table, drillthrough.
4. **Attendance & Outcomes** — attendance gauge, score trend, pass rate, score histogram.
5. **Finance** — expected vs collected, outstanding by category, collection by fee band.

Full field-by-field instructions are in `powerbi/BUILD_GUIDE.md`.

## Reproduce

```bash
python data/generate_education_data.py      # rebuild the synthetic star schema
python powerbi/build_powerbi_assets.py      # clean, compute KPIs, render diagram + mockup
```

Then follow `powerbi/BUILD_GUIDE.md` to author the `.pbix` in Power BI Desktop and
`powerbi/DAX_LIBRARY.md` for the measures.

## Skills demonstrated

Dimensional modelling (star schema) · Power Query cleaning · date-table design · DAX measures
(time intelligence, ranking, DIVIDE-safe rates) · report UX (KPI cards, slicers, drillthrough)
· data-quality handling · stakeholder-ready documentation.

> Northern Skills Training Centre is a fictional business; all data is synthetic.
