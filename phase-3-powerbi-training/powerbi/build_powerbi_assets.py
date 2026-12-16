#!/usr/bin/env python3
"""
Phase 3 — Northern Skills Training Centre
build_powerbi_assets.py

Cleans the star schema, computes KPIs, and produces Power BI–ready assets:
  • star_schema.png       — the dimensional model diagram
  • dashboard_mockup.png  — the target report layout
  • summary.json          — KPI values used in the docs
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
DATA = PROJECT / "data"

INK, TEAL, OCHRE, MUTED, PAPER, GRID = "#1d232b", "#0d7a6f", "#b26a1f", "#5b6672", "#faf8f4", "#e3ded3"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID,
                     "axes.labelcolor": INK, "axes.titlecolor": INK, "font.size": 10})

CAMPUS_MAP = {"LAGOS": "Lagos", "ABUJA": "Abuja", "KANO": "Kano",
              "PORT HARCOURT": "Port Harcourt", "IBADAN": "Ibadan"}
CAMPUSES = ["Lagos", "Abuja", "Kano", "Port Harcourt", "Ibadan"]


def norm_campus(x) -> str:
    key = str(x).strip().upper().replace(" CAMPUS", "")
    return CAMPUS_MAP.get(key, str(x).strip().title())


def load_clean() -> dict:
    students = pd.read_csv(DATA / "DimStudents.csv")
    students["Campus"] = students["Campus"].map(norm_campus)
    students["Gender"] = np.where(students["Gender"].astype(str).str.upper().str[0] == "F", "Female", "Male")

    courses = pd.read_csv(DATA / "DimCourses.csv")
    instructors = pd.read_csv(DATA / "DimInstructors.csv")
    dim_date = pd.read_csv(DATA / "DimDate.csv")

    enroll = pd.read_csv(DATA / "FactEnrollments.csv")
    enroll["StartDate"] = pd.to_datetime(enroll["StartDate"], errors="coerce")
    enroll = (enroll.sort_values("EnrollmentID")
              .drop_duplicates(subset=["StudentID", "CourseID", "StartDate"], keep="first"))

    attendance = pd.read_csv(DATA / "FactAttendance.csv")
    attendance = attendance[attendance["EnrollmentID"].isin(enroll["EnrollmentID"])]

    assess = pd.read_csv(DATA / "FactAssessments.csv")
    assess = assess[assess["EnrollmentID"].isin(enroll["EnrollmentID"])]
    assess["Score"] = pd.to_numeric(assess["Score"], errors="coerce")
    invalid = (assess["Score"] < 0) | (assess["Score"] > 100)
    assess["Score"] = assess["Score"].where(~invalid, np.nan)
    assess["Outcome"] = pd.Series(
        np.where(assess["Score"] >= 50, "Pass",
                 np.where(assess["Score"].notna(), "Fail", None)),
        index=assess.index, dtype="object").where(assess["Score"].notna(), None)

    return {"students": students, "courses": courses, "instructors": instructors,
            "dim_date": dim_date, "enroll": enroll, "attendance": attendance, "assess": assess}


def compute(c: dict) -> dict:
    enroll, attend, assess = c["enroll"], c["attendance"], c["assess"]
    courses = c["courses"]

    fee_map = courses.set_index("CourseID")["Fee"]
    enroll = enroll.copy()
    enroll["ExpectedFee"] = enroll["CourseID"].map(fee_map)
    enroll["Month"] = enroll["StartDate"].dt.strftime("%b")

    total = len(enroll)
    completed = int((enroll["Status"] == "Completed").sum())
    finished = int(enroll["Status"].isin(["Completed", "Withdrawn", "Failed"]).sum())
    kpis = {
        "Enrollments": total,
        "Students": int(enroll["StudentID"].nunique()),
        "Courses": int(courses["CourseID"].nunique()),
        "CompletionRate": round(completed / total * 100, 2),
        "FinishedCompletionRate": round(completed / finished * 100, 2),
        "AttendancePct": round(float(attend["Present"].mean()) * 100, 2),
        "AvgScore": round(float(assess["Score"].mean()), 2),
        "PassRate": round(float((assess["Outcome"] == "Pass").sum() /
                                assess["Outcome"].notna().sum() * 100), 2),
        "FeesExpected": round(float(enroll["ExpectedFee"].sum()), 2),
        "FeesCollected": round(float(enroll["FeePaid"].sum()), 2),
        "CollectionRate": round(float(enroll["FeePaid"].sum() / enroll["ExpectedFee"].sum() * 100), 2),
    }

    monthly = (enroll.groupby(enroll["StartDate"].dt.to_period("M").dt.to_timestamp())
               .size().rename("Enrolments").reset_index())
    monthly["Month"] = monthly["StartDate"].dt.strftime("%b")
    monthly = monthly[["Month", "Enrolments"]]

    by_cat = enroll.merge(courses, on="CourseID").groupby("Category").agg(
        Enrolments=("EnrollmentID", "count"),
        Completed=("Status", lambda s: (s == "Completed").sum())).reset_index()
    by_cat["CompletionRate"] = (by_cat["Completed"] / by_cat["Enrolments"] * 100).round(2)
    by_cat = by_cat.sort_values("Enrolments", ascending=False)

    campus = (enroll.merge(c["students"], on="StudentID")
              .groupby("Campus").agg(Enrolments=("EnrollmentID", "count")).reset_index())

    return {"kpis": kpis, "monthly": monthly, "by_cat": by_cat, "campus": campus}


def draw_star_schema() -> None:
    fig, ax = plt.subplots(figsize=(13, 8.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_title("Northern Skills Training Centre — Star Schema", fontsize=17, color=INK,
                 fontweight="bold", pad=14)

    def box(x, y, w, h, title, fields, color, textcolor="white"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                                    linewidth=0, facecolor=color, alpha=0.95, zorder=2))
        ax.text(x + w / 2, y + h - 2.2, title, ha="center", va="top", fontsize=10.5,
                fontweight="bold", color=textcolor, zorder=3)
        ax.text(x + w / 2, y + h - 4.8, "\n".join(fields), ha="center", va="top",
                fontsize=7.6, color=textcolor, zorder=3, linespacing=1.35)

    # Dimensions
    box(3, 62, 24, 30, "DimStudents",
        ["StudentID (PK)", "Gender", "Age", "Campus", "EnrolDate"], TEAL)
    box(3, 10, 24, 30, "DimCourses",
        ["CourseID (PK)", "CourseName", "Category", "Level", "Fee"], TEAL)
    box(73, 62, 24, 30, "DimInstructors",
        ["InstructorID (PK)", "InstructorName", "Campus", "Specialism"], TEAL)
    box(73, 10, 24, 30, "DimDate",
        ["Date (PK)", "Year", "Quarter", "Month", "Weekday"], "#2f4858")

    # Facts
    box(37, 37, 26, 26, "FactEnrollments",
        ["EnrollmentID (PK)", "StudentID (FK)", "CourseID (FK)", "InstructorID (FK)",
         "StartDate (FK)", "Status", "FeePaid"], OCHRE)
    box(37, 74, 26, 18, "FactAttendance",
        ["AttendanceID (PK)", "EnrollmentID (FK)", "SessionDate", "Present"], "#7d5ba6")
    box(37, 3, 26, 18, "FactAssessments",
        ["AssessmentID (PK)", "EnrollmentID (FK)", "Score", "Outcome"], "#8a9a5b")

    def arrow(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=16,
                                     linewidth=1.6, color=MUTED, zorder=1,
                                     connectionstyle="arc3,rad=0.0"))

    arrow(27, 77, 37, 55)     # students -> enroll
    arrow(27, 25, 37, 45)     # courses -> enroll
    arrow(73, 77, 63, 55)     # instructors -> enroll
    arrow(73, 25, 63, 45)     # date -> enroll
    arrow(50, 74, 50, 63)     # attendance -> enroll
    arrow(50, 21, 50, 37)     # assessments -> enroll

    fig.tight_layout()
    out = HERE / "star_schema.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white", dpi=140)
    plt.close(fig)
    print(f"wrote {out}")


def draw_mockup(t: dict) -> None:
    k = t["kpis"]
    fig = plt.figure(figsize=(16, 9), facecolor=PAPER)
    gs = fig.add_gridspec(3, 4, height_ratios=[0.9, 2.1, 2.1], hspace=0.45, wspace=0.3,
                          left=0.04, right=0.97, top=0.86, bottom=0.07)
    fig.suptitle("Northern Skills Training Centre — Performance Dashboard",
                 x=0.04, y=0.965, ha="left", fontsize=22, fontweight="bold", color=INK)
    fig.text(0.04, 0.915, "Power BI report · target layout mockup · 2025 · filters: campus, term, course",
             ha="left", fontsize=10.5, color=MUTED)

    cards = [
        ("Enrolments", f"{k['Enrollments']:,}"),
        ("Completion rate", f"{k['CompletionRate']:.1f}%"),
        ("Attendance", f"{k['AttendancePct']:.1f}%"),
        ("Fee collection", f"{k['CollectionRate']:.1f}%"),
    ]
    for i, (label, value) in enumerate(cards):
        ax = fig.add_subplot(gs[0, i])
        ax.set_facecolor("white")
        for s in ax.spines.values():
            s.set_color(GRID)
        ax.set_xticks([]); ax.set_yticks([])
        ax.text(0.06, 0.72, label, fontsize=10, color=MUTED, transform=ax.transAxes)
        ax.text(0.06, 0.28, value, fontsize=21, fontweight="bold", color=INK,
                transform=ax.transAxes, family="DejaVu Serif")

    # Line — enrolments by month
    ax1 = fig.add_subplot(gs[1, :2]); ax1.set_facecolor("white")
    m = t["monthly"]
    ax1.plot(m["Month"], m["Enrolments"], color=TEAL, linewidth=2.6, marker="o", markersize=5)
    ax1.fill_between(m["Month"], m["Enrolments"], color=TEAL, alpha=0.08)
    ax1.set_title("Enrolments by month", loc="left", fontweight="bold")
    ax1.grid(axis="y", color=GRID); ax1.set_axisbelow(True)
    for s in ["top", "right"]:
        ax1.spines[s].set_visible(False)

    # Bar — completion by category
    ax2 = fig.add_subplot(gs[1, 2:]); ax2.set_facecolor("white")
    bc = t["by_cat"].sort_values("CompletionRate")
    ax2.barh(bc["Category"], bc["CompletionRate"], color=OCHRE)
    ax2.set_title("Completion rate by category (%)", loc="left", fontweight="bold")
    ax2.grid(axis="x", color=GRID); ax2.set_axisbelow(True)
    for s in ["top", "right"]:
        ax2.spines[s].set_visible(False)

    # Donut — campus share
    ax3 = fig.add_subplot(gs[2, :2]); ax3.set_facecolor("white")
    cam = t["campus"]
    colors = [TEAL, OCHRE, "#2f4858", "#7d5ba6", "#8a9a5b"]
    ax3.pie(cam["Enrolments"], labels=cam["Campus"], colors=colors, autopct="%1.0f%%",
            startangle=90, wedgeprops=dict(width=0.42, edgecolor="white"),
            textprops=dict(color=INK, fontsize=9))
    ax3.set_title("Enrolment share by campus", loc="left", fontweight="bold")

    # Table — summary
    ax4 = fig.add_subplot(gs[2, 2:]); ax4.set_facecolor("white")
    ax4.axis("off")
    ax4.set_title("Key metrics", loc="left", fontweight="bold")
    rows = [
        ("Students", f"{k['Students']:,}"),
        ("Courses", f"{k['Courses']}"),
        ("Average score", f"{k['AvgScore']:.1f} / 100"),
        ("Pass rate", f"{k['PassRate']:.1f}%"),
        ("Fees expected", f"NGN {k['FeesExpected']/1e6:,.1f}m"),
        ("Fees collected", f"NGN {k['FeesCollected']/1e6:,.1f}m"),
    ]
    for i, (label, value) in enumerate(rows):
        y = 0.85 - i * 0.15
        ax4.text(0, y, label, fontsize=10.5, color=MUTED, transform=ax4.transAxes)
        ax4.text(1, y, value, fontsize=10.5, color=INK, ha="right", fontweight="bold",
                 transform=ax4.transAxes)
        ax4.plot([0, 1], [y - 0.04, y - 0.04], color=GRID, linewidth=0.8, transform=ax4.transAxes)

    fig.text(0.04, 0.015, "Mockup of the intended Power BI page — actual .pbix authored in Power BI Desktop",
             fontsize=8.5, color=MUTED)
    out = HERE / "dashboard_mockup.png"
    fig.savefig(out, facecolor=fig.get_facecolor(), dpi=140)
    plt.close(fig)
    print(f"wrote {out}")


def main() -> None:
    c = load_clean()
    t = compute(c)
    draw_star_schema()
    draw_mockup(t)
    summary = {"kpis": t["kpis"],
               "monthly": t["monthly"].to_dict(orient="records"),
               "by_category": t["by_cat"].to_dict(orient="records"),
               "campus": t["campus"].to_dict(orient="records")}
    (HERE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(t["kpis"], indent=2))


if __name__ == "__main__":
    main()
