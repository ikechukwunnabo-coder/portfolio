# Power BI Build Guide — Northern Skills Training Centre

A step-by-step recipe to reproduce the Phase 3 report in **Power BI Desktop** from the
seven CSVs in `../data/`. Expected build time: ~60–90 minutes.

> **Why a guide and not a `.pbix`?** `.pbix` is a proprietary binary. This pack ships the
> full dataset, the dimensional model, every DAX measure, a schema diagram and a layout
> mockup so the report can be authored and verified in Power BI Desktop on any machine.

---

## 0. Prerequisites

- Power BI Desktop (Microsoft Store app is fine — confirmed installed on the build machine).
- The seven CSV files in `phase-3-powerbi-training/data/`.
- `DAX_LIBRARY.md` open in a second window for copy/paste.

---

## 1. Load the data

1. **Home → Get data → Text/CSV** and load each file, or use **Get data → Folder** pointed at
   `data/` and **Combine**.
2. In the preview dialog click **Transform Data** (not Load) so cleaning happens in Power Query.
3. Confirm these tables appear: `DimStudents`, `DimCourses`, `DimInstructors`, `DimDate`,
   `FactEnrollments`, `FactAttendance`, `FactAssessments`.

---

## 2. Clean in Power Query

Apply the following steps to mirror the Python cleaning in `build_powerbi_assets.py`.

### 2.1 DimStudents
- `Campus`: **Transform → Format → Capitalize Each Word**, then **Replace Values**:
  `Lagos Campus → Lagos`, `Abuja Campus → Abuja`, etc. Confirm the five values
  **Lagos / Abuja / Kano / Port Harcourt / Ibadan**.
- `Gender`: replace `F → Female`, `M → Male`.
- `Age`: set data type **Whole Number**.
- `EnrolDate`: set data type **Date**.

### 2.2 DimCourses / DimInstructors / DimDate
- `Fee` → **Decimal Number**; `DurationWeeks` → **Whole Number**.
- `DimDate[Date]` → **Date**.

### 2.3 FactEnrollments
- `StartDate` → **Date**.
- `FeePaid` → **Decimal Number**. **Keep nulls** — do not replace with 0.
- Remove duplicates on `StudentID`, `CourseID`, `StartDate`
  (Home → Remove Rows → Remove Duplicates with those three columns selected). This drops the
  ~20 planted duplicates.
- `Status` → trim and capitalise (`Completed`, `Enrolled`, `Withdrawn`, `Failed`).

### 2.4 FactAttendance
- `SessionDate` → **Date**; `Present` → **Whole Number**.

### 2.5 FactAssessments
- `Score` → **Decimal Number**.
- Remove out-of-range scores: **Filter rows** `Score is less than 0` → delete,
  `Score is greater than 100` → delete (or replace with null).
- `Outcome`: preferably recompute in DAX (see §5) rather than trust the source.

Click **Close & Apply**.

---

## 3. Build the model

### 3.1 Create the date table
Modeling → **New table**, paste the `DimDate = ADDCOLUMNS(CALENDAR(...))` expression from
`DAX_LIBRARY.md` §1 (if you did not already load `DimDate.csv`). Then
**Table tools → Mark as date table → Date**.

### 3.2 Relationships

| From | To | Cardinality | Cross-filter |
|---|---|---|---|
| FactEnrollments[StudentID] | DimStudents[StudentID] | Many-to-one | Single |
| FactEnrollments[CourseID] | DimCourses[CourseID] | Many-to-one | Single |
| FactEnrollments[InstructorID] | DimInstructors[InstructorID] | Many-to-one | Single |
| FactEnrollments[StartDate] | DimDate[Date] | Many-to-one | Single |
| FactAttendance[EnrollmentID] | FactEnrollments[EnrollmentID] | Many-to-one | Single |
| FactAssessments[EnrollmentID] | FactEnrollments[EnrollmentID] | Many-to-one | Single |

Optional role-playing dates: relate `FactAttendance[SessionDate]` and
`FactAssessments[AssessmentDate]` to `DimDate[Date]` as **inactive** relationships and use
`USERELATIONSHIP` in specific measures.

### 3.3 Verify
Model view should look like `star_schema.png`:
four dimensions around `FactEnrollments`, with `FactAttendance` and `FactAssessments`
hanging off the enrolment fact.

---

## 4. Add measures

1. Create the measure table: **Modeling → New table**, enter `_Measures = {BLANK()}`.
2. With `_Measures` selected, **New measure** for each entry in `DAX_LIBRARY.md`.
3. Set display folders (`01 Core`, `02 Attendance`, …) and formats:
   rates `0.0%`, currency `₦#,0`, scores `0.0`.
4. Add the target columns from `DAX_LIBRARY.md` §9 if you want KPI visuals.

---

## 5. Build the report pages

Layout reference: `dashboard_mockup.png`.

### Page 1 — Overview
- **4 KPI cards:** `Total Enrolments`, `Completion Rate`, `Attendance %`, `Collection Rate`.
- **Line chart:** `DimDate[MonthName]` (axis) × `Total Enrolments` (values), with a
  `Enrolments Running Total` secondary line.
- **Clustered bar:** `DimCourses[Category]` × `Completion Rate`.
- **Donut:** `DimStudents[Campus]` × `Total Enrolments`.
- **Table:** `CourseName`, `Total Enrolments`, `Completion Rate`, `Average Score`.
- **Slicers:** `DimStudents[Campus]`, `DimDate[Quarter]`, `DimCourses[Category]`.

### Page 2 — Enrolment Trends
- **Column + line combo:** monthly `Total Enrolments` and `Enrolments MoM %`.
- **Matrix:** `Category` rows × `Quarter` columns × `Total Enrolments`.
- **Decomposition tree:** `Total Enrolments` → Campus → Category → Course.
- **Card:** `Enrolments MTD`, `Enrolments MoM %`.

### Page 3 — Course Performance
- **Ranked bar:** `DimCourses[CourseName]` × `Total Enrolments`, sorted descending,
  top-10 filter.
- **Scatter:** `Average Score` (X) vs `Completion Rate` (Y), details `CourseName`,
  size `Total Enrolments`. Highlight quadrants.
- **Table:** course, category, level, fee, enrolments, completion, avg score, collection.
- **Drillthrough:** to a course detail page showing monthly enrolments and status mix.

### Page 4 — Attendance & Outcomes
- **Gauge:** `Attendance %` vs 85% target.
- **Line:** `Average Score` by month.
- **Column:** `Pass Rate` by `DimCourses[Category]`.
- **Histogram:** assessment `Score` in 10-point bins (use `Score Band` column).
- **Matrix:** Campus × Status showing `Attendance %` and `Withdrawal Rate`.
- **Scatter:** `Attendance %` vs `Average Score` by student (or course).

### Page 5 — Finance
- **Cards:** `Fees Expected`, `Fees Collected`, `Outstanding Fees`, `Collection Rate`.
- **Waterfall or stacked bar:** fees expected → collected → outstanding by category.
- **Bar:** `Collection Rate` by `Fee Band`.
- **Table:** course, expected, collected, outstanding, missing-fee count.
- **Tooltip page:** course-level finance summary.

---

## 6. Polish

- Apply a consistent theme (View → Themes → Customise): ink `#1d232b`, teal `#0d7a6f`,
  ochre `#b26a1f`, cool grey `#5b6672`, paper `#faf8f4`.
- Set page size 16:9, add a header with the report title and a last-refresh date.
- Add **sync slicers** across pages for Campus and Quarter.
- Turn on **drillthrough**, **tooltips**, and **bookmarks** for the Overview/KPI views.
- Rename pages: `Overview`, `Trends`, `Courses`, `Attendance`, `Finance`.
- Add a **Report tooltip** page if you want hover detail on the trend line.

---

## 7. QA checklist

- [ ] Row counts match `DATA_DICTIONARY.md` (Enrollments 2,500 after dedupe).
- [ ] Relationship cardinalities are many-to-one, single direction.
- [ ] `DimDate` marked as date table; every fact date joins to it.
- [ ] `Fees Collected` excludes blanks (not treated as zero) — check `Missing Fee Enrolments`.
- [ ] Invalid scores removed (`Average Score` = 67.4, `Pass Rate` = 86.7%).
- [ ] KPI cards reconcile with `powerbi/summary.json`.
- [ ] Slicers filter every page; no orphan visuals.
- [ ] All measures have display folders and correct formats.

---

## 8. Publish & refresh

- **File → Publish** to a Power BI workspace (optional).
- For scheduled refresh, publish the dataset and configure a gateway if the CSVs live on-prem.
- Document the refresh cadence and data owner on the Overview page footer.

---

## 9. Reference figures (from `summary.json`)

| KPI | Value |
|---|---:|
| Enrolments | 2,500 |
| Active students | 1,047 |
| Courses | 24 |
| Completion rate | 54.8% |
| Finished completion rate | 72.3% |
| Attendance | 80.1% |
| Average score | 67.4 |
| Pass rate | 86.7% |
| Fees expected | ₦257.35m |
| Fees collected | ₦191.98m |
| Collection rate | 74.6% |

If your report shows different numbers, re-check the Power Query cleaning steps in §2.
