# Save PBIX (Power BI Desktop is open)

Power BI Desktop has no supported shell CLI to generate a real `.pbix` binary. Use the open blank PBIX:

## Option A (fastest)
1. In Power BI Desktop: **File > Import > Power Query, Power Pivot, Power View** is not needed.
2. **Home > Get Data > Text/CSV** and load CSVs from this phase's `data/` (Phase 3: `../data/*.csv`; Phase 5: `./data/*.csv`).
3. Apply model relationships/measures from `DAX_LIBRARY.md` and layout from `BUILD_GUIDE.md` / `dashboard_mockup.png`.
4. **File > Save As** -> save as `NorthernSkills_Training.pbix` in this folder.

## Option B (PBIP)
1. **File > Open** -> open `Phase3_NorthernSkills.pbip` (this folder).
2. When prompted, point Power Query sources to the CSVs in `../data/`.
3. **File > Save As** -> save PBIX as `NorthernSkills_Training.pbix`.

## Required repo assets already present
- `BUILD_GUIDE.md`, `DAX_LIBRARY.md`, `star_schema.png`, `dashboard_mockup.png`, `summary.json`, star-schema CSVs.
