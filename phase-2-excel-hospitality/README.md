# Phase 2 — Hospitality · Excel Reporting

**EcoAdventure Resort — Revenue, Occupancy & Guest Experience (2025)**

An Excel-based reporting pack that turns a messy synthetic booking dataset into a clean,
refreshable workbook with pivot-style summaries, native charts and a one-page dashboard.

| | |
|---|---|
| **Industry** | Hospitality |
| **Core stack** | Microsoft Excel (Power Query-style cleaning, pivots, charts) + Python (data generation & workbook build) |
| **Period** | 2025 |
| **Currency** | Nigerian Naira (₦) |
| **Revenue basis** | Active bookings (Confirmed + Checked Out) |

---

## Business problem

EcoAdventure's front-desk and finance teams tracked bookings across scattered spreadsheets and
could not answer basic questions: which packages and room types earn most, when occupancy peaks,
which guest segments return, and where cancellations and refunds hurt. They needed a self-service
Excel pack they could refresh monthly.

## Dataset (synthetic, with planted issues)

| File | Grain | Rows |
|---|---|---:|
| `Guests_Raw.csv` | one row per guest | 600 |
| `Rooms.csv` | one row per room | 40 |
| `Packages.csv` | one row per package | 12 |
| `Bookings_Raw.csv` | one row per booking (incl. dupes) | 1,015 |
| `Tours_Raw.csv` | one row per tour booking | 800 |
| `Payments_Raw.csv` | one row per payment | 1,015 |
| `Feedback_Raw.csv` | one row per feedback | 700 |

**Planted issues:** duplicate bookings, inconsistent country spellings, blank segments, padded names,
status casing, mixed payment date formats, lower-case payment methods, refund sign inconsistencies,
and invalid/missing ratings.

**Cleaning applied:** de-duplicate bookings on (GuestID, RoomID, CheckIn, CheckOut) → **1,015 → 1,000**;
normalise country; fill 18 blank segments with `Unknown`; trim names; normalise status; parse both date
formats; identify **76 refund rows**; null **13 invalid ratings** (0/6/out-of-range).

## Headline results (active bookings)

| Metric | Value |
|---|---|
| Active bookings | **846** |
| Guests | **486** |
| Room-nights sold | **4,573** of 14,600 capacity |
| Occupancy | **31.32%** |
| Room revenue | **₦548.64m** |
| Tour revenue | **₦17.99m** |
| Total revenue | **₦566.64m** |
| ADR | **₦119,974** |
| RevPAR | **₦38,811** |
| Average stay | **5.41 nights** |
| Cancellation / no-show rate | **15.4%** |
| Average rating | **3.64 / 5** |

**Selected findings**

- **Top source market:** United States (₦85.8m, 107 bookings), then France (₦71.7m) and Nigeria (₦64.1m).
- **Top room type:** Villa — ₦186.7m across 130 bookings at an ADR of ₦261,831.
- **Top package:** Corporate Offsite (₦48.3m), followed by Wellness Retreat (₦47.0m) and Rainforest Discovery (₦43.4m).
- **Top segment:** Leisure — ₦222.0m across 351 bookings.
- **Risk:** a 15.4% cancellation/no-show rate and 76 refund rows point to deposit and confirmation gaps.

## Deliverables

| File | Description |
|---|---|
| `excel/EcoAdventure_Report.xlsx` | 15-sheet workbook: Dashboard (6 native charts), clean bookings, 8 summary tables, clean raw tables, documentation |
| `data/*.csv` | Seven synthetic source files with planted issues |
| `data/DATA_DICTIONARY.md` | Schema, row counts, planted issues and cleaning rules |
| `data/generate_hospitality_data.py` | Reproducible data generator |
| `excel/build_hospitality_excel.py` | Cleaning + KPI + workbook builder |
| `excel/summary.json` | Machine-readable KPI summary |

## Workbook structure

- **Dashboard** — KPI panel + 6 charts (monthly revenue, revenue by room type, package, country, ratings, status).
- **Rev_Month / Rev_RoomType / Rev_Package / Rev_Country / Rev_Segment** — pivot-style summaries.
- **Status_Mix / Rating_Dist / Method_Mix** — operational and experience views.
- **Clean_Bookings / Guests_Clean / Tours_Clean / Payments_Clean / Feedback_Clean** — analysis-ready tables.
- **Documentation** — data dictionary and cleaning log.

## Reproduce

```bash
python data/generate_hospitality_data.py     # rebuild the synthetic source
python excel/build_hospitality_excel.py      # clean, summarise, build the workbook
```

## Skills demonstrated

Excel/Power Query-style cleaning · deduplication · date & category normalisation · pivot-table design ·
native Excel charts · dashboard layout · hospitality KPIs (occupancy, ADR, RevPAR) · narrative reporting.

> EcoAdventure Resort is a fictional business; all data is synthetic.
