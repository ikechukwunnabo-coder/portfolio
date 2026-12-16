#!/usr/bin/env python3
"""
Phase 2 — EcoAdventure Resort
build_hospitality_excel.py

Cleans the raw hospitality data (planted issues), computes KPIs and summary
tables, and writes Excel_Report.xlsx with a Dashboard of native charts plus
clean data sheets and a documented cleaning log.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
DATA = PROJECT / "data"
OUT = PROJECT / "excel"
OUT.mkdir(parents=True, exist_ok=True)
XLSX = OUT / "EcoAdventure_Report.xlsx"

COUNTRY_MAP = {
    "NIGERIA": "Nigeria", "NGA": "Nigeria", "GHANA": "Ghana", "GHA": "Ghana",
    "KENYA": "Kenya", "KEN": "Kenya", "UNITED KINGDOM": "United Kingdom", "UK": "United Kingdom",
    "UNITED STATES": "United States", "USA": "United States", "US": "United States",
    "SOUTH AFRICA": "South Africa", "RSA": "South Africa", "FRANCE": "France",
    "GERMANY": "Germany", "CANADA": "Canada", "UNITED ARAB EMIRATES": "United Arab Emirates",
}
STATUS_MAP = {"confirmed": "Confirmed", "checked out": "Checked Out",
              "cancelled": "Cancelled", "no show": "No Show"}


def norm_country(x) -> str:
    key = str(x).strip().upper()
    return COUNTRY_MAP.get(key, str(x).strip().title())


def norm_status(x) -> str:
    return STATUS_MAP.get(str(x).strip().lower(), str(x).strip())


def load_and_clean() -> dict:
    log = {}

    guests = pd.read_csv(DATA / "Guests_Raw.csv")
    guests["FirstName"] = guests["FirstName"].astype(str).str.strip()
    guests["LastName"] = guests["LastName"].astype(str).str.strip()
    guests["Country"] = guests["Country"].map(norm_country)
    blank_seg = guests["Segment"].isna() | (guests["Segment"].astype(str).str.strip() == "")
    guests["Segment"] = guests["Segment"].where(~blank_seg, "Unknown")
    log["guest_blank_segment_filled"] = int(blank_seg.sum())

    rooms = pd.read_csv(DATA / "Rooms.csv")
    packages = pd.read_csv(DATA / "Packages.csv")
    packages["PackageName"] = packages["PackageName"].str.strip()

    bookings = pd.read_csv(DATA / "Bookings_Raw.csv")
    bookings["Status"] = bookings["Status"].map(norm_status)
    bookings["CheckInDate"] = pd.to_datetime(bookings["CheckInDate"], errors="coerce")
    bookings["CheckOutDate"] = pd.to_datetime(bookings["CheckOutDate"], errors="coerce")
    before = len(bookings)
    bookings = (bookings.sort_values("BookingID")
                .drop_duplicates(subset=["GuestID", "RoomID", "CheckInDate", "CheckOutDate"], keep="first"))
    log["bookings_before"] = before
    log["bookings_after_dedup"] = len(bookings)
    log["duplicates_removed"] = before - len(bookings)

    tours = pd.read_csv(DATA / "Tours_Raw.csv")
    tours["TourDate"] = pd.to_datetime(tours["TourDate"], errors="coerce")

    payments = pd.read_csv(DATA / "Payments_Raw.csv")
    payments["PaymentDate"] = pd.to_datetime(payments["PaymentDate"], errors="coerce", format="mixed", dayfirst=False)
    # fallback for any unparsed (DD/MM/YYYY)
    bad = payments["PaymentDate"].isna()
    if bad.any():
        payments.loc[bad, "PaymentDate"] = pd.to_datetime(
            pd.read_csv(DATA / "Payments_Raw.csv").loc[bad, "PaymentDate"], errors="coerce", dayfirst=True)
    payments["Method"] = payments["Method"].astype(str).str.strip().str.title()
    payments["Status"] = payments["Status"].astype(str).str.strip().str.title()
    payments["IsRefund"] = (payments["Status"] == "Refunded") | (payments["Amount"] < 0)
    log["refund_rows"] = int(payments["IsRefund"].sum())

    feedback = pd.read_csv(DATA / "Feedback_Raw.csv")
    feedback["Rating"] = pd.to_numeric(feedback["Rating"], errors="coerce")
    invalid = (feedback["Rating"] < 1) | (feedback["Rating"] > 5)
    feedback["Rating"] = feedback["Rating"].where(~invalid, np.nan)
    log["invalid_ratings_nulled"] = int(invalid.sum())
    feedback["Date"] = pd.to_datetime(feedback["Date"], errors="coerce")

    return {"guests": guests, "rooms": rooms, "packages": packages, "bookings": bookings,
            "tours": tours, "payments": payments, "feedback": feedback, "log": log}


def build_tables(c: dict) -> dict:
    bookings, rooms, packages = c["bookings"], c["rooms"], c["packages"]
    guests, tours, payments, feedback = c["guests"], c["tours"], c["payments"], c["feedback"]

    tour_rev = tours.groupby("BookingID")["Fee"].sum().rename("TourRevenue")
    b = (bookings.merge(guests, on="GuestID", how="left")
         .merge(rooms, on="RoomID", how="left")
         .merge(packages, on="PackageID", how="left")
         .merge(tour_rev, on="BookingID", how="left"))
    b["TourRevenue"] = b["TourRevenue"].fillna(0)
    b["RoomRevenue"] = b["RatePerNight"] * b["Nights"]
    b["TotalRevenue"] = b["RoomRevenue"] + b["TourRevenue"]
    b["GuestName"] = b["FirstName"].fillna("") + " " + b["LastName"].fillna("")
    b["PackageName"] = b["PackageName"].fillna("No Package")
    b["Month"] = b["CheckInDate"].dt.strftime("%b %Y")
    b["MonthStart"] = b["CheckInDate"].dt.to_period("M").dt.to_timestamp()

    active = b[b["Status"].isin(["Confirmed", "Checked Out"])]
    room_nights = int(active["Nights"].sum())
    room_rev = float(active["RoomRevenue"].sum())
    tour_rev_total = float(active["TourRevenue"].sum())
    total_rev = room_rev + tour_rev_total
    capacity_nights = len(rooms) * 365
    occupancy = room_nights / capacity_nights
    adr = room_rev / room_nights if room_nights else 0

    kpis = {
        "TotalBookings": int(len(b)),
        "ActiveBookings": int(len(active)),
        "Guests": int(b["GuestID"].nunique()),
        "RoomNightsSold": room_nights,
        "CapacityNights": capacity_nights,
        "OccupancyPct": round(occupancy * 100, 2),
        "RoomRevenue": round(room_rev, 2),
        "TourRevenue": round(tour_rev_total, 2),
        "TotalRevenue": round(total_rev, 2),
        "ADR": round(adr, 2),
        "RevPAR": round(total_rev / capacity_nights, 2),
        "AvgNights": round(float(active["Nights"].mean()), 2) if len(active) else 0,
        "Cancelled": int((b["Status"] == "Cancelled").sum()),
        "NoShow": int((b["Status"] == "No Show").sum()),
        "CancellationRatePct": round((b["Status"].isin(["Cancelled", "No Show"])).mean() * 100, 2),
        "AvgRating": round(float(feedback["Rating"].mean()), 2),
        "RefundRows": int(payments["IsRefund"].sum()),
    }

    month = (active.groupby("MonthStart")
             .agg(Bookings=("BookingID", "nunique"), RoomRevenue=("RoomRevenue", "sum"),
                  TourRevenue=("TourRevenue", "sum"), TotalRevenue=("TotalRevenue", "sum"))
             .reset_index())
    month["Month"] = month["MonthStart"].dt.strftime("%b %Y")
    month = month[["MonthStart", "Month", "Bookings", "RoomRevenue", "TourRevenue", "TotalRevenue"]]

    room_type = (active.groupby("RoomType")
                 .agg(Bookings=("BookingID", "nunique"), RoomNights=("Nights", "sum"),
                      RoomRevenue=("RoomRevenue", "sum")).reset_index())
    room_type["ADR"] = (room_type["RoomRevenue"] / room_type["RoomNights"]).round(2)
    room_type = room_type.sort_values("RoomRevenue", ascending=False)

    pkg = (active.groupby("PackageName")
           .agg(Bookings=("BookingID", "nunique"), TotalRevenue=("TotalRevenue", "sum")).reset_index())
    pkg["AvgRevenue"] = (pkg["TotalRevenue"] / pkg["Bookings"]).round(2)
    pkg = pkg.sort_values("TotalRevenue", ascending=False)

    country = (active.groupby("Country")
               .agg(Guests=("GuestID", "nunique"), Bookings=("BookingID", "nunique"),
                    TotalRevenue=("TotalRevenue", "sum")).reset_index()
               .sort_values("TotalRevenue", ascending=False))

    segment = (active.groupby("Segment")
               .agg(Guests=("GuestID", "nunique"), Bookings=("BookingID", "nunique"),
                    TotalRevenue=("TotalRevenue", "sum")).reset_index()
               .sort_values("TotalRevenue", ascending=False))

    status = b["Status"].value_counts().rename_axis("Status").reset_index(name="Bookings")
    status["SharePct"] = (status["Bookings"] / status["Bookings"].sum() * 100).round(2)

    rating = (feedback["Rating"].dropna().astype(int).value_counts().sort_index()
              .rename_axis("Rating").reset_index(name="Count"))
    rating["SharePct"] = (rating["Count"] / rating["Count"].sum() * 100).round(2)

    method = (payments.groupby("Method")
              .agg(Payments=("PaymentID", "count"), Amount=("Amount", "sum")).reset_index()
              .sort_values("Amount", ascending=False))

    clean_bookings = active[[
        "BookingID", "GuestID", "GuestName", "Country", "Segment", "RoomType", "PackageName",
        "CheckInDate", "CheckOutDate", "Nights", "Guests", "Status",
        "RoomRevenue", "TourRevenue", "TotalRevenue"]].copy()
    clean_bookings["CheckInDate"] = clean_bookings["CheckInDate"].dt.strftime("%Y-%m-%d")
    clean_bookings["CheckOutDate"] = clean_bookings["CheckOutDate"].dt.strftime("%Y-%m-%d")

    return {
        "kpis": kpis, "month": month, "room_type": room_type, "package": pkg,
        "country": country, "segment": segment, "status": status, "rating": rating,
        "method": method, "clean_bookings": clean_bookings,
        "guests_clean": guests, "tours_clean": tours,
        "payments_clean": payments, "feedback_clean": feedback, "log": c["log"],
    }


def write_workbook(t: dict) -> None:
    sheets = {
        "Clean_Bookings": t["clean_bookings"],
        "Rev_Month": t["month"],
        "Rev_RoomType": t["room_type"],
        "Rev_Package": t["package"],
        "Rev_Country": t["country"],
        "Rev_Segment": t["segment"],
        "Status_Mix": t["status"],
        "Rating_Dist": t["rating"],
        "Method_Mix": t["method"],
        "Guests_Clean": t["guests_clean"],
        "Tours_Clean": t["tours_clean"],
        "Payments_Clean": t["payments_clean"],
        "Feedback_Clean": t["feedback_clean"],
    }

    with pd.ExcelWriter(XLSX, engine="openpyxl") as writer:
        book = writer.book
        dash = book.create_sheet("Dashboard", 0)

        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)
            ws = writer.sheets[name]
            for cell in ws[1]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="0D7A6F")
                cell.alignment = Alignment(horizontal="center")
            for col in ws.columns:
                width = max(12, min(30, max(len(str(c.value)) for c in col if c.value) + 2))
                ws.column_dimensions[get_column_letter(col[0].column)].width = width

        # ---- Dashboard ----
        dash["A1"] = "EcoAdventure Resort — Revenue & Guest Dashboard (2025)"
        dash["A1"].font = Font(size=16, bold=True, color="1D232B")
        dash["A2"] = "Active bookings (Confirmed + Checked Out) · NGN"
        dash["A2"].font = Font(size=10, italic=True, color="5B6672")

        k = t["kpis"]
        rows = [
            ("Metric", "Value"),
            ("Active bookings", k["ActiveBookings"]),
            ("Guests", k["Guests"]),
            ("Room-nights sold", k["RoomNightsSold"]),
            ("Occupancy", f"{k['OccupancyPct']}%"),
            ("Room revenue", k["RoomRevenue"]),
            ("Tour revenue", k["TourRevenue"]),
            ("Total revenue", k["TotalRevenue"]),
            ("ADR", k["ADR"]),
            ("RevPAR", k["RevPAR"]),
            ("Avg nights", k["AvgNights"]),
            ("Cancellation rate", f"{k['CancellationRatePct']}%"),
            ("Avg rating", k["AvgRating"]),
        ]
        for i, (label, val) in enumerate(rows, start=4):
            dash.cell(row=i, column=1, value=label).font = Font(bold=(i == 4))
            cell = dash.cell(row=i, column=2, value=val)
            if i > 4 and isinstance(val, (int, float)):
                cell.number_format = "₦#,##0" if label in (
                    "Room revenue", "Tour revenue", "Total revenue", "ADR", "RevPAR") else "#,##0"
        dash.column_dimensions["A"].width = 22
        dash.column_dimensions["B"].width = 18

        def line_chart(anchor, sheet, title, nrows, ycol, catcol):
            ch = LineChart()
            ch.title = title
            ch.height, ch.width, ch.style = 7.5, 15, 12
            data = Reference(writer.sheets[sheet], min_col=ycol, min_row=1, max_row=nrows + 1)
            cats = Reference(writer.sheets[sheet], min_col=catcol, min_row=2, max_row=nrows + 1)
            ch.add_data(data, titles_from_data=True)
            ch.set_categories(cats)
            dash.add_chart(ch, anchor)

        def bar_chart(anchor, sheet, title, nrows, ycol, horizontal=True):
            ch = BarChart()
            ch.type = "bar" if horizontal else "col"
            ch.title = title
            ch.height, ch.width, ch.style = 7.5, 15, 12
            data = Reference(writer.sheets[sheet], min_col=ycol, min_row=1, max_row=nrows + 1)
            cats = Reference(writer.sheets[sheet], min_col=1, min_row=2, max_row=nrows + 1)
            ch.add_data(data, titles_from_data=True)
            ch.set_categories(cats)
            if horizontal:
                ch.legend = None
            dash.add_chart(ch, anchor)

        line_chart("D4", "Rev_Month", "Total revenue by month", len(t["month"]), 6, 2)
        bar_chart("D22", "Rev_RoomType", "Room revenue by room type", len(t["room_type"]), 4)
        bar_chart("D40", "Rev_Package", "Total revenue by package", len(t["package"]), 3)
        bar_chart("N4", "Rev_Country", "Total revenue by country", len(t["country"]), 3)
        bar_chart("N22", "Rating_Dist", "Guest rating distribution", len(t["rating"]), 2, horizontal=False)

        pie = PieChart()
        pie.title = "Bookings by status"
        pie.height, pie.width, pie.style = 7.5, 15, 12
        data = Reference(writer.sheets["Status_Mix"], min_col=2, min_row=1, max_row=len(t["status"]) + 1)
        cats = Reference(writer.sheets["Status_Mix"], min_col=1, min_row=2, max_row=len(t["status"]) + 1)
        pie.add_data(data, titles_from_data=True)
        pie.set_categories(cats)
        dash.add_chart(pie, "N40")

        # ---- Data dictionary + cleaning log ----
        dd = book.create_sheet("Documentation")
        dd["A1"] = "Data dictionary & cleaning log"
        dd["A1"].font = Font(size=14, bold=True)
        dd.append([])
        dd.append(["Table", "Grain", "Source file"])
        for cell in dd[3]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="0D7A6F")
        for row in [
            ("Guests", "one row per guest", "Guests_Raw.csv"),
            ("Rooms", "one row per room", "Rooms.csv"),
            ("Packages", "one row per package", "Packages.csv"),
            ("Bookings", "one row per booking", "Bookings_Raw.csv"),
            ("Tours", "one row per tour booking", "Tours_Raw.csv"),
            ("Payments", "one row per payment", "Payments_Raw.csv"),
            ("Feedback", "one row per feedback", "Feedback_Raw.csv"),
        ]:
            dd.append(row)
        dd.append([])
        dd.append(["Cleaning step", "Count"])
        for cell in dd[dd.max_row]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="B26A1F")
        lg = t["log"]
        for row in [
            ("Bookings before de-duplication", lg["bookings_before"]),
            ("Duplicate bookings removed", lg["duplicates_removed"]),
            ("Bookings after de-duplication", lg["bookings_after_dedup"]),
            ("Blank segments filled with 'Unknown'", lg["guest_blank_segment_filled"]),
            ("Refund rows identified", lg["refund_rows"]),
            ("Invalid ratings set to missing", lg["invalid_ratings_nulled"]),
        ]:
            dd.append(row)
        dd.column_dimensions["A"].width = 40
        dd.column_dimensions["B"].width = 26
        dd.column_dimensions["C"].width = 22

    print(f"wrote {XLSX}")


def main() -> None:
    c = load_and_clean()
    t = build_tables(c)
    write_workbook(t)
    summary = {"kpis": t["kpis"], "log": t["log"],
               "top_country": t["country"].iloc[0].to_dict(),
               "top_room_type": t["room_type"].iloc[0].to_dict(),
               "top_package": t["package"].iloc[0].to_dict()}
    (PROJECT / "excel" / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(t["kpis"], indent=2))


if __name__ == "__main__":
    main()
