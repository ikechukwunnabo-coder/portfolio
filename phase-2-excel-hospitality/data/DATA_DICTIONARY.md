# EcoAdventure Resort — Data Dictionary

Synthetic hospitality dataset for the Phase 2 Excel reporting project.
Period: 2025. Currency: NGN.

| File | Grain | Rows | Key fields |
|---|---|---:|---|
| Guests_Raw.csv | one row per guest | 600 | GuestID, Country, Segment, JoinDate |
| Rooms.csv | one row per room | 40 | RoomID, RoomType, RatePerNight, Capacity |
| Packages.csv | one row per package | 12 | PackageID, PackageName, IncludesTour, PriceBand |
| Bookings_Raw.csv | one row per booking (incl. duplicates) | 1015 | BookingID, GuestID, RoomID, CheckInDate, Nights, Status |
| Tours_Raw.csv | one row per guided tour booking | 800 | TourID, BookingID, GuideID, TourDate, Participants, Fee |
| Payments_Raw.csv | one row per payment | 1015 | PaymentID, BookingID, Amount, Method, Status |
| Feedback_Raw.csv | one row per feedback | 700 | FeedbackID, BookingID, Rating, Date |

## Deliberately planted data-quality issues

1. **Duplicate bookings** — ~15 exact business duplicates with new BookingIDs.
2. **Inconsistent country spellings** — e.g. `Nigeria` / `nigeria` / `NGA`.
3. **Blank segments** — 18 guests have no segment.
4. **Whitespace in names** — 25 guests have padded names.
5. **Status casing** — Confirmed / confirmed / CONFIRMED.
6. **Mixed payment date formats** — ISO and DD/MM/YYYY.
7. **Payment method casing** — lower-case variants.
8. **Refund inconsistency** — refunds recorded as negative amounts and/or flagged `Refunded`.
9. **Invalid/missing ratings** — ratings of 0, 6, and blanks.

## Cleaning rules applied in the workbook

- De-duplicate bookings on (GuestID, RoomID, CheckInDate, CheckOutDate), keep lowest BookingID.
- Normalise country to a canonical list.
- Fill blank segment with `Unknown`.
- Trim names.
- Normalise status to Confirmed / Checked Out / Cancelled / No Show.
- Parse both date formats for PaymentDate.
- Normalise payment method casing.
- Treat `Status = Refunded` or negative amount as a refund.
- Keep only ratings 1–5; blanks/invalid flagged as missing.
