# Save PBIX (Power BI Desktop is open)

Power BI Desktop has no supported shell CLI to generate a real `.pbix` binary. Use the open blank PBIX:

## Option A (fastest)
1. **Home > Get Data > Text/CSV** and load the 12 CSVs from `./data/`.
2. Create relationships per `star_schema.png` / `BUILD_GUIDE.md`.
3. Add measures from `DAX_LIBRARY.md`; apply `theme.json`.
4. **File > Save As** -> save as `MeridianAdvisory_FP&A.pbix` in this folder.

## Option B (PBIP)
1. **File > Open** -> open `Phase5_MeridianAdvisory.pbip` (this folder).
2. When prompted, point sources to `./data/*.csv`.
3. **File > Save As** -> save PBIX as `MeridianAdvisory_FP&A.pbix`.

## Required repo assets already present
- `BUILD_GUIDE.md`, `DAX_LIBRARY.md`, `star_schema.png`, `dashboard_mockup.png`, `summary.json`, `theme.json`, 12 star-schema CSVs.
