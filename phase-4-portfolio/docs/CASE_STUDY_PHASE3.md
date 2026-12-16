# Case Study — Northern Skills Training Centre Learner Analytics

**Industry:** Education / EdTech · **Stack:** Power BI Desktop, DAX, Power Query, star schema
**Scope:** 2,500 enrolments, 1,047 students, 24 courses, 5 campuses, 3 fact tables

---

## The problem

Northern Skills Training Centre runs six course categories across five campuses. Leadership could
not see, in one place, how many learners enrol and finish, who attends, how they score, and how
much fee income is actually collected — so retention, attendance and payment problems stayed
invisible until they showed up in the accounts.

## The approach

1. **Model as a star schema:** four dimensions (Students, Courses, Instructors, Date) around
   `FactEnrollments`, with `FactAttendance` and `FactAssessments` hanging off enrolments.
2. **Clean in Power Query:** normalise campus labels (`lagos/LAGOS/Lagos Campus → Lagos`) and
   gender, de-duplicate **2,520 → 2,500** enrolments, keep missing fees as blank (not zero), and
   remove invalid assessment scores (-5, 120, 150) before recomputing outcomes.
3. **Write a documented DAX library:** 25+ measures across core rates, attendance, assessments,
   finance, time intelligence and ranking — all DIVIDE-safe and organised in display folders.
4. **Design a five-page report** (Overview, Trends, Courses, Attendance & Outcomes, Finance) with
   KPI cards, slicers, drillthrough and a hover tooltip page.
5. **QA against a Python reference** so the model, measures and source data reconcile exactly.

## Results

| Metric | Value |
|---|---|
| Clean enrolments | 2,500 |
| Active students | 1,047 |
| Completion rate | 54.8% |
| Finished completion rate | 72.3% |
| Attendance | 80.1% |
| Average score | 67.4 / 100 |
| Pass rate | 86.7% |
| Fees expected | ₦257.35m |
| Fees collected | ₦191.98m |
| Collection rate | 74.6% (₦65.4m outstanding) |

**Findings**

- **Software Development** is the largest category (527 enrolments) and completes at **56.9%** —
  the strongest of the six; **Design** trails at **53.2%**.
- Enrolment is stable year-round, peaking in **March (234)** and **July (231)** — two natural intakes.
- **80.1% attendance** is below the 85% target; combined with **74.6% fee collection**, attendance
  and payment follow-up are the two biggest levers.
- Assessment quality is healthy (**86.7% pass**), so dropout risk is operational, not academic.

## Impact

The report gives leadership one interactive view of the learner funnel — from enrolment through
attendance and assessment to fee collection — and highlights the two operational levers
(attendance and collections) most likely to improve completion and cash flow.

## Skills demonstrated

Dimensional modelling · Power Query cleaning · date-table design · DAX (time intelligence,
ranking, safe rates) · report UX (KPI cards, slicers, drillthrough) · data-quality handling ·
reproducible documentation.

→ Build guide: `phase-3-powerbi-training/powerbi/BUILD_GUIDE.md` ·
DAX: `phase-3-powerbi-training/powerbi/DAX_LIBRARY.md`
