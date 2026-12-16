# Case Study — EcoAdventure Resort Revenue & Occupancy

**Industry:** Hospitality · **Stack:** Microsoft Excel, Power Query-style cleaning, pivots, native charts
**Scope:** 1,015 bookings, 600 guests, 40 rooms, 12 packages, 7 source files

---

## The problem

EcoAdventure's front desk and finance teams tracked bookings in scattered spreadsheets. They
could not say which room types, packages and source markets earn most, when occupancy peaks,
who returns, or how much revenue leaks through cancellations and refunds. They needed a
self-service Excel pack they could refresh each month.

## The approach

1. **Generate a realistic dataset** with deliberate messiness — duplicate bookings, inconsistent
   country spellings, blank guest segments, padded names, mixed status casing, two payment-date
   formats, lower-case payment methods, refund sign issues and invalid ratings.
2. **Clean in Excel/Power Query:** trim and title-case names; normalise countries; fill 18 blank
   segments as `Unknown`; standardise status; parse both date formats.
3. **De-duplicate** bookings on (GuestID, RoomID, CheckIn, CheckOut): **1,015 → 1,000**.
4. **Fix measures:** identify **76 refund rows**, null **13 invalid ratings** (0/6/out-of-range)
   so averages are not distorted.
5. **Summarise & visualise:** pivot-style tables by month, room type, package, country and segment;
   a one-page dashboard with six native Excel charts.

## Results

| Metric | Value |
|---|---|
| Active bookings | 846 |
| Guests | 486 |
| Room-nights sold | 4,573 / 14,600 capacity |
| **Occupancy** | **31.32%** |
| Room revenue | ₦548.64m |
| Tour revenue | ₦17.99m |
| **Total revenue** | **₦566.64m** |
| ADR | ₦119,974 |
| RevPAR | ₦38,811 |
| Average stay | 5.41 nights |
| Cancellation / no-show | 15.4% |
| Average rating | 3.64 / 5 |

**Findings**

- **Top source market:** United States (₦85.8m, 107 bookings), then France (₦71.7m) and Nigeria (₦64.1m).
- **Top room type:** Villas — ₦186.7m over 130 bookings at a ₦261,831 ADR.
- **Top package:** Corporate Offsite (₦48.3m), then Wellness Retreat (₦47.0m).
- **Top segment:** Leisure — ₦222.0m over 351 bookings.
- **Risk:** 15.4% cancellation/no-show and 76 refunds point to deposit and confirmation gaps.

## Impact

The workbook gives the resort a single refreshable source for occupancy, ADR/RevPAR, market mix
and experience scores — and a prioritised list of revenue-protection actions (deposits, corporate
packages, villa pricing).

## Skills demonstrated

Excel data cleaning · deduplication · date and category normalisation · pivot-table design ·
native charts · dashboard layout · hospitality KPIs (occupancy, ADR, RevPAR) · narrative reporting.

→ Workbook: `phase-2-excel-hospitality/excel/EcoAdventure_Report.xlsx`
