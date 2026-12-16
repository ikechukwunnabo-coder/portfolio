#!/usr/bin/env python3
"""
Phase 2 — EcoAdventure Resort
generate_hospitality_data.py

Creates a realistic synthetic hospitality dataset WITH deliberately planted
data-quality issues (mirroring the Phase 1 philosophy) so the Excel/Power Query
cleaning work is genuine.

Outputs (data/):
  Guests_Raw.csv, Rooms.csv, Packages.csv, Bookings_Raw.csv,
  Tours_Raw.csv, Payments_Raw.csv, Feedback_Raw.csv, DATA_DICTIONARY.md
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE
DATA.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(20250101)

FIRST = ["Amina", "Chidi", "Fatima", "Emeka", "Ngozi", "Tunde", "Zainab", "Obi", "Halima",
         "Kelechi", "Ifeoma", "Yusuf", "Bisi", "Nnamdi", "Aisha", "Segun", "Adaeze", "Musa",
         "Funmi", "Chinedu", "Grace", "Daniel", "Sarah", "Michael", "Linda", "James", "Ada",
         "Peter", "Blessing", "Hassan"]
LAST = ["Okafor", "Bello", "Adeyemi", "Eze", "Musa", "Ibrahim", "Olu", "Nwosu", "Abubakar",
        "Chukwu", "Lawal", "Okonkwo", "Adebayo", "Yakubu", "Obi", "Aliyu", "Ogun", "Kanu",
        "Sani", "Uzoma"]

COUNTRIES = ["Nigeria", "Ghana", "Kenya", "South Africa", "United Kingdom", "United States",
             "France", "Germany", "Canada", "United Arab Emirates"]
COUNTRY_VARIANTS = {
    "Nigeria": ["Nigeria", "nigeria", "NIGERIA", "NGA", "Nigeria "],
    "Ghana": ["Ghana", "ghana", "GHA"],
    "Kenya": ["Kenya", "kenya", "KEN"],
    "United Kingdom": ["United Kingdom", "UK", "uk", "United Kingdom "],
    "United States": ["United States", "USA", "us"],
    "South Africa": ["South Africa", "south africa", "RSA"],
}
SEGMENTS = ["Leisure", "Corporate", "Family", "Group", "Solo"]

ROOM_TYPES = [
    ("Standard", 45000, 2), ("Deluxe", 75000, 2), ("Suite", 140000, 4),
    ("Family Cabin", 110000, 5), ("Eco Lodge", 90000, 3), ("Villa", 260000, 6),
]
PACKAGES = [
    ("Rainforest Discovery", "Y", "Mid"), ("Coastal Escape", "Y", "Premium"),
    ("Safari Weekend", "Y", "Premium"), ("Wellness Retreat", "N", "Premium"),
    ("Family Adventure", "Y", "Mid"), ("Solo Explorer", "Y", "Budget"),
    ("Honeymoon Hideaway", "N", "Premium"), ("Corporate Offsite", "N", "Mid"),
    ("Birdwatching Trail", "Y", "Budget"), ("Mountain Hike", "Y", "Mid"),
    ("Cultural Immersion", "Y", "Mid"), ("Budget Eco Stay", "N", "Budget"),
]

# --------------------------------------------------------------------------- #
# Guests
# --------------------------------------------------------------------------- #
n_guests = 600
guest_names = [(rng.choice(FIRST), rng.choice(LAST)) for _ in range(n_guests)]
guests = pd.DataFrame({
    "GuestID": np.arange(1, n_guests + 1),
    "FirstName": [g[0] for g in guest_names],
    "LastName": [g[1] for g in guest_names],
    "Country": [rng.choice(COUNTRIES) for _ in range(n_guests)],
    "Segment": [rng.choice(SEGMENTS, p=[0.45, 0.22, 0.15, 0.10, 0.08]) for _ in range(n_guests)],
    "JoinDate": pd.to_datetime("2023-01-01") + pd.to_timedelta(rng.integers(0, 1000, n_guests), unit="D"),
})
guests["JoinDate"] = guests["JoinDate"].dt.strftime("%Y-%m-%d")

# Plant: inconsistent country spellings, blank segment, whitespace in names
for i, c in enumerate(guests["Country"]):
    if c in COUNTRY_VARIANTS and rng.random() < 0.35:
        guests.at[i, "Country"] = rng.choice(COUNTRY_VARIANTS[c])
blank_seg = rng.choice(guests.index, size=18, replace=False)
guests.loc[blank_seg, "Segment"] = ""
ws = rng.choice(guests.index, size=25, replace=False)
guests.loc[ws, "FirstName"] = " " + guests.loc[ws, "FirstName"] + " "

# --------------------------------------------------------------------------- #
# Rooms
# --------------------------------------------------------------------------- #
rooms = []
for i in range(1, 41):
    rt, rate, cap = ROOM_TYPES[(i - 1) % len(ROOM_TYPES)]
    rooms.append({"RoomID": i, "RoomType": rt, "RatePerNight": rate + int(rng.integers(-5000, 15000)),
                  "Capacity": cap})
rooms = pd.DataFrame(rooms)

# --------------------------------------------------------------------------- #
# Packages
# --------------------------------------------------------------------------- #
packages = pd.DataFrame([
    {"PackageID": i + 1, "PackageName": p[0], "IncludesTour": p[1], "PriceBand": p[2]}
    for i, p in enumerate(PACKAGES)
])

# --------------------------------------------------------------------------- #
# Bookings
# --------------------------------------------------------------------------- #
n_bookings = 1000
checkins = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n_bookings), unit="D")
nights = rng.integers(1, 11, n_bookings)
statuses = rng.choice(["Confirmed", "Checked Out", "Cancelled", "No Show"],
                      p=[0.30, 0.55, 0.11, 0.04], size=n_bookings)
bookings = pd.DataFrame({
    "BookingID": np.arange(1, n_bookings + 1),
    "GuestID": rng.integers(1, n_guests + 1, n_bookings),
    "RoomID": rng.integers(1, 41, n_bookings),
    "PackageID": [rng.integers(1, 13) if rng.random() < 0.75 else np.nan for _ in range(n_bookings)],
    "CheckInDate": checkins.strftime("%Y-%m-%d"),
    "Nights": nights,
    "Guests": rng.integers(1, 6, n_bookings),
    "Status": statuses,
})
bookings["CheckOutDate"] = (checkins + pd.to_timedelta(nights, unit="D")).strftime("%Y-%m-%d")

# Plant: status casing variants
for i in rng.choice(bookings.index, size=40, replace=False):
    bookings.at[i, "Status"] = rng.choice([bookings.at[i, "Status"].lower(),
                                           bookings.at[i, "Status"].upper()])

# Plant: duplicate bookings (~15 exact business duplicates with new IDs)
dupes = bookings.sample(15, random_state=7).copy()
dupes["BookingID"] = np.arange(n_bookings + 1, n_bookings + 1 + len(dupes))
bookings = pd.concat([bookings, dupes], ignore_index=True)

# --------------------------------------------------------------------------- #
# Tours
# --------------------------------------------------------------------------- #
n_tours = 800
tour_bookings = bookings["BookingID"].sample(n_tours, replace=True).values
fee = rng.integers(8000, 45000, n_tours)
tours = pd.DataFrame({
    "TourID": np.arange(1, n_tours + 1),
    "BookingID": tour_bookings,
    "GuideID": rng.integers(1, 16, n_tours),
    "TourDate": (pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n_tours), unit="D")).strftime("%Y-%m-%d"),
    "Participants": rng.integers(1, 8, n_tours),
    "Fee": fee,
})

# --------------------------------------------------------------------------- #
# Payments (room + tour revenue), with refund inconsistencies
# --------------------------------------------------------------------------- #
room_rate = rooms.set_index("RoomID")["RatePerNight"]
bn = bookings.merge(room_rate.rename("Rate"), left_on="RoomID", right_index=True, how="left")
bn["RoomRevenue"] = bn["Rate"] * bn["Nights"]
bn["TourRevenue"] = bn["BookingID"].map(tours.groupby("BookingID")["Fee"].sum()).fillna(0)
bn["Total"] = bn["RoomRevenue"] + bn["TourRevenue"]

pays = []
pid = 1
for _, r in bn.iterrows():
    if r["Status"] in ("Cancelled", "No Show", "cancelled", "CANCELLED", "no show", "NO SHOW"):
        status_choices = ["Refunded", "Pending"]
    else:
        status_choices = ["Paid", "Paid", "Paid", "Pending"]
    amount = r["Total"]
    pstatus = rng.choice(status_choices)
    if pstatus == "Refunded":
        # inconsistent: half negative, half flagged positive
        if rng.random() < 0.5:
            amount = -abs(amount)
    pays.append({
        "PaymentID": pid, "BookingID": r["BookingID"], "Amount": round(float(amount), 2),
        "Method": rng.choice(["Card", "Bank Transfer", "Cash", "Mobile Money"]),
        "Status": pstatus,
        "PaymentDate": r["CheckInDate"],
    })
    pid += 1
payments = pd.DataFrame(pays)
# Plant: a subset with DD/MM/YYYY date format
mask = rng.random(len(payments)) < 0.08
payments.loc[mask, "PaymentDate"] = pd.to_datetime(payments.loc[mask, "PaymentDate"]).dt.strftime("%d/%m/%Y")
# Plant: whitespace casing in method
pm = rng.choice(payments.index, size=30, replace=False)
payments.loc[pm, "Method"] = payments.loc[pm, "Method"].str.lower()

# --------------------------------------------------------------------------- #
# Feedback
# --------------------------------------------------------------------------- #
n_feedback = 700
fb = bookings.sample(n_feedback, random_state=3)[["BookingID"]].copy()
fb["FeedbackID"] = np.arange(1, n_feedback + 1)
fb["Rating"] = rng.choice([1, 2, 3, 4, 5, 4, 5, 5], n_feedback)
fb["Comment"] = rng.choice(
    ["Lovely stay", "Great guides", "Room was clean", "Food could be better",
     "Amazing rainforest", "Would return", "Staff very helpful", "A bit pricey",
     "Perfect family trip", "Quiet and relaxing"], n_feedback)
fb["Date"] = (pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n_feedback), unit="D")).strftime("%Y-%m-%d")
# Plant: missing ratings and out-of-range values
fb.loc[rng.choice(fb.index, size=30, replace=False), "Rating"] = np.nan
fb.loc[rng.choice(fb.index, size=8, replace=False), "Rating"] = 6
fb.loc[rng.choice(fb.index, size=5, replace=False), "Rating"] = 0
fb = fb[["FeedbackID", "BookingID", "Rating", "Comment", "Date"]]

# --------------------------------------------------------------------------- #
# Write
# --------------------------------------------------------------------------- #
guests.to_csv(DATA / "Guests_Raw.csv", index=False)
rooms.to_csv(DATA / "Rooms.csv", index=False)
packages.to_csv(DATA / "Packages.csv", index=False)
bookings.to_csv(DATA / "Bookings_Raw.csv", index=False)
tours.to_csv(DATA / "Tours_Raw.csv", index=False)
payments.to_csv(DATA / "Payments_Raw.csv", index=False)
fb.to_csv(DATA / "Feedback_Raw.csv", index=False)

print("Guests", len(guests), "| Rooms", len(rooms), "| Packages", len(packages))
print("Bookings (with dupes)", len(bookings), "| Tours", len(tours),
      "| Payments", len(payments), "| Feedback", len(fb))

dictionary = """# EcoAdventure Resort — Data Dictionary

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
"""
(DATA / "DATA_DICTIONARY.md").write_text(dictionary, encoding="utf-8")
print("wrote DATA_DICTIONARY.md")
