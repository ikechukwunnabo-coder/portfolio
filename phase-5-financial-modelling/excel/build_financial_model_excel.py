#!/usr/bin/env python3
"""
Phase 5 — Meridian Advisory Partners
build_financial_model_excel.py

Builds Financial_Model.xlsx: a driver-based FP&A workbook with a live
assumptions sheet, monthly P&L, cash flow, budget variance, 2026 scenario
forecast, contract/client profitability, break-even & investment appraisal,
market analysis, dashboard and documentation.

All inputs come from ../data via ../analysis/finance_pipeline.py, so the
workbook reconciles to outputs/summary.json exactly.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT / "analysis"))
import finance_pipeline as fp

XLSX = HERE / "Financial_Model.xlsx"

INK, TEAL, OCHRE, MUTED, LIGHT, RED, GREEN = (
    "1D232B", "0D7A6F", "B26A1F", "5B6672", "F2EFE7", "B23B3B", "2F7D4F")
CURRENCY = '"₦"#,##0'
PCT = "0.0%"
MULT = "0.00"
THIN = Side(style="thin", color="D9D3C6")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def header(ws, row, values, fill=TEAL):
    for j, v in enumerate(values, start=1):
        c = ws.cell(row=row, column=j, value=v)
        c.font = Font(bold=True, color="FFFFFF", size=9)
        c.fill = PatternFill("solid", fgColor=fill)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[row].height = 28


def widths(ws, mapping):
    for col, w in mapping.items():
        ws.column_dimensions[col].width = w


def section(ws, row, text):
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(bold=True, size=11, color=TEAL)


def money(ws, row, col, value):
    c = ws.cell(row=row, column=col, value=value)
    c.number_format = CURRENCY
    return c


def pct(ws, row, col, value):
    c = ws.cell(row=row, column=col, value=value)
    c.number_format = PCT
    return c


def build_assumptions(wb, drivers, pnl):
    ws = wb.create_sheet("Assumptions")
    ws["A1"] = "Meridian Advisory Partners — assumptions & drivers"
    ws["A1"].font = Font(size=16, bold=True, color=INK)
    ws["A2"] = "Blue cells are inputs; change them and every model sheet recalculates."
    ws["A2"].font = Font(size=10, italic=True, color=MUTED)

    section(ws, 4, "Model inputs")
    header(ws, 5, ["Input", "Value", "Note"])
    inputs = [
        ("Opening cash (1 Jan 2024)", 650_000_000, CURRENCY, "Seed for the cash-flow roll-forward"),
        ("Transformation investment", fp.INVESTMENT, CURRENCY, "Programme capex / one-off spend"),
        ("Incremental revenue from investment", fp.INCREMENTAL_REVENUE, CURRENCY, "Annual uplift once live"),
        ("Incremental gross margin", fp.INCREMENTAL_GM, PCT, "Margin on incremental revenue"),
        ("Discount rate (NPV)", 0.18, PCT, "Cost of capital"),
        ("Base case monthly growth", 0.007, PCT, "2026 forecast"),
        ("Best case monthly growth", 0.013, PCT, "2026 forecast"),
        ("Worst case monthly growth", -0.004, PCT, "2026 forecast"),
        ("Base collection rate", 0.92, PCT, "Cash collected as % of billings"),
        ("Best collection rate", 0.95, PCT, "Cash collected as % of billings"),
        ("Worst collection rate", 0.85, PCT, "Cash collected as % of billings"),
        ("Monthly opex inflation", 0.004, PCT, "2026 cost growth"),
        ("Low-margin threshold", 0.15, PCT, "Contracts below this are flagged"),
    ]
    for i, (label, val, fmt, note) in enumerate(inputs, start=6):
        ws.cell(row=i, column=1, value=label).border = BOX
        c = ws.cell(row=i, column=2, value=val)
        c.fill = PatternFill("solid", fgColor="DCE9F5")
        c.font = Font(bold=True)
        c.number_format = fmt
        c.border = BOX
        ws.cell(row=i, column=3, value=note).font = Font(size=9, color=MUTED)

    section(ws, 20, "Derived forecast drivers (from 2025 actuals)")
    header(ws, 21, ["Driver", "Value", "Calculation"])
    derived = [
        ("Last 3-month average revenue", drivers["last3_revenue"], CURRENCY, "Oct-Dec 2025 average"),
        ("Direct-cost ratio (last 6m)", drivers["dc_ratio"], PCT, "Direct cost / revenue"),
        ("Bad-debt rate (last 6m)", drivers["bad_rate"], PCT, "Written-off / revenue"),
        ("December 2025 OpEx", drivers["opex_last"], CURRENCY, "Run-rate fixed cost"),
        ("Starting cash for 2026", drivers["start_cash"], CURRENCY, "Dec 2025 closing balance"),
    ]
    for i, (label, val, fmt, note) in enumerate(derived, start=22):
        ws.cell(row=i, column=1, value=label).border = BOX
        c = ws.cell(row=i, column=2, value=float(val))
        c.number_format = fmt
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor=LIGHT)
        c.border = BOX
        ws.cell(row=i, column=3, value=note).font = Font(size=9, color=MUTED)

    section(ws, 29, "2025 seasonality index")
    header(ws, 30, ["Month", "Index", "", "Month", "Index"])
    y2025 = pnl.loc[pnl.index.year == 2025, "Revenue"]
    seasonal = (y2025 / y2025.mean()).reindex(pd.period_range("2025-01", "2025-12", freq="M"))
    seasonal = seasonal / seasonal.mean()
    for i in range(12):
        r = 31 + i
        ws.cell(row=r, column=1, value=pd.Period(f"2025-{i+1:02d}", freq="M").strftime("%b"))
        c = ws.cell(row=r, column=2, value=float(seasonal.iloc[i]))
        c.number_format = MULT
        if i < 6:
            ws.cell(row=r, column=4, value=pd.Period(f"2025-{i+7:02d}", freq="M").strftime("%b"))
            c2 = ws.cell(row=r, column=5, value=float(seasonal.iloc[i + 6]))
            c2.number_format = MULT

    ws["G3"] = "Month"
    ws["H3"] = "Index"
    for j in (7, 8):
        c = ws.cell(row=3, column=j)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=OCHRE)
        c.alignment = Alignment(horizontal="center")
    for i in range(12):
        ws.cell(row=4 + i, column=7, value=pd.Period(f"2025-{i+1:02d}", freq="M").strftime("%b"))
        c = ws.cell(row=4 + i, column=8, value=float(seasonal.iloc[i]))
        c.number_format = MULT

    widths(ws, {"A": 38, "B": 18, "C": 34, "D": 10, "E": 12, "G": 10, "H": 10})
    ws.freeze_panes = "A6"
    return ws


def build_pnl(wb, pnl):
    ws = wb.create_sheet("PnL")
    header(ws, 1, ["Month", "Revenue", "Direct cost", "Gross profit", "OpEx",
                   "Bad debt", "EBITDA", "Gross margin", "EBITDA margin"])
    for i, (period, row) in enumerate(pnl.iterrows(), start=2):
        ws.cell(row=i, column=1, value=str(period))
        money(ws, i, 2, float(row["Revenue"]))
        money(ws, i, 3, float(row["DirectCost"]))
        ws.cell(row=i, column=4, value=f"=B{i}-C{i}").number_format = CURRENCY
        money(ws, i, 5, float(row["OpEx"]))
        money(ws, i, 6, float(row["BadDebt"]))
        ws.cell(row=i, column=7, value=f"=D{i}-E{i}-F{i}").number_format = CURRENCY
        ws.cell(row=i, column=8, value=f'=IF(B{i}>0,D{i}/B{i},"")').number_format = PCT
        ws.cell(row=i, column=9, value=f'=IF(B{i}>0,G{i}/B{i},"")').number_format = PCT
    total = 26
    ws.cell(row=total, column=1, value="FY total").font = Font(bold=True)
    for col in (2, 3, 4, 5, 6, 7):
        L = get_column_letter(col)
        c = ws.cell(row=total, column=col, value=f"=SUM({L}2:{L}25)")
        c.number_format = CURRENCY
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor=LIGHT)
    c = ws.cell(row=total, column=8, value=f'=IF(B{total}>0,D{total}/B{total},"")')
    c.number_format = PCT
    c.font = Font(bold=True)
    c.fill = PatternFill("solid", fgColor=LIGHT)
    c = ws.cell(row=total, column=9, value=f'=IF(B{total}>0,G{total}/B{total},"")')
    c.number_format = PCT
    c.font = Font(bold=True)
    c.fill = PatternFill("solid", fgColor=LIGHT)
    widths(ws, {"A": 11, "B": 16, "C": 15, "D": 15, "E": 14, "F": 13, "G": 15, "H": 13, "I": 13})
    ws.freeze_panes = "B2"
    return ws


def build_cash(wb, cash):
    ws = wb.create_sheet("Cash_Flow")
    header(ws, 1, ["Month", "Collections", "Direct cost paid", "OpEx paid",
                   "Net cash flow", "Cash balance"])
    for i, (period, row) in enumerate(cash.iterrows(), start=2):
        ws.cell(row=i, column=1, value=str(period))
        money(ws, i, 2, float(row["Collections"]))
        money(ws, i, 3, float(row["DirectCostPaid"]))
        money(ws, i, 4, float(row["OpExPaid"]))
        ws.cell(row=i, column=5, value=f"=B{i}-C{i}-D{i}").number_format = CURRENCY
        ref = "Assumptions!$B$6" if i == 2 else f"F{i-1}"
        ws.cell(row=i, column=6, value=f"={ref}+E{i}").number_format = CURRENCY
    total = 26
    ws.cell(row=total, column=1, value="FY total").font = Font(bold=True)
    for col in (2, 3, 4, 5):
        L = get_column_letter(col)
        c = ws.cell(row=total, column=col, value=f"=SUM({L}2:{L}25)")
        c.number_format = CURRENCY
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor=LIGHT)
    c = ws.cell(row=total, column=6, value="=F25")
    c.number_format = CURRENCY
    c.font = Font(bold=True)
    c.fill = PatternFill("solid", fgColor=LIGHT)
    widths(ws, {"A": 11, "B": 16, "C": 17, "D": 14, "E": 16, "F": 16})
    ws.freeze_panes = "B2"
    return ws


def build_budget(wb, pnl, budget):
    ws = wb.create_sheet("Budget_vs_Actual")
    header(ws, 1, ["Month", "Actual billings", "Budget", "Variance", "Variance %"])
    b = budget.set_index("Month")["BudgetRevenue"].reindex(pnl.index.to_timestamp(), fill_value=0)
    for i, (period, row) in enumerate(pnl.iterrows(), start=2):
        ws.cell(row=i, column=1, value=str(period))
        money(ws, i, 2, float(row["Revenue"]))
        money(ws, i, 3, float(b.iloc[i - 2]))
        ws.cell(row=i, column=4, value=f"=B{i}-C{i}").number_format = CURRENCY
        ws.cell(row=i, column=5, value=f'=IF(C{i}>0,D{i}/C{i},"")').number_format = PCT
    total = 26
    ws.cell(row=total, column=1, value="FY total").font = Font(bold=True)
    for col in (2, 3, 4):
        L = get_column_letter(col)
        c = ws.cell(row=total, column=col, value=f"=SUM({L}2:{L}25)")
        c.number_format = CURRENCY
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor=LIGHT)
    c = ws.cell(row=total, column=5, value=f'=IF(C{total}>0,D{total}/C{total},"")')
    c.number_format = PCT
    c.font = Font(bold=True)
    c.fill = PatternFill("solid", fgColor=LIGHT)
    widths(ws, {"A": 11, "B": 16, "C": 15, "D": 15, "E": 12})
    ws.freeze_panes = "B2"
    return ws


def build_opex(wb, opex_var):
    ws = wb.create_sheet("Opex_Variance")
    header(ws, 1, ["Category", "Actual", "Budget", "Variance", "Variance %", "Status"])
    for i, row in enumerate(opex_var.itertuples(index=False), start=2):
        ws.cell(row=i, column=1, value=row.Category).border = BOX
        money(ws, i, 2, float(row.Actual)).border = BOX
        money(ws, i, 3, float(row.Budget)).border = BOX
        ws.cell(row=i, column=4, value=f"=B{i}-C{i}").number_format = CURRENCY
        ws.cell(row=i, column=5, value=f'=IF(C{i}>0,D{i}/C{i},"")').number_format = PCT
        ws.cell(row=i, column=6, value=f'=IF(D{i}<=0,"Favourable","Unfavourable")')
    last = 1 + len(opex_var)
    rng = f"F2:F{last}"
    ws.conditional_formatting.add(rng, FormulaRule(formula=['F2="Unfavourable"'],
                                  fill=PatternFill("solid", fgColor="F4D6D6")))
    ws.conditional_formatting.add(rng, FormulaRule(formula=['F2="Favourable"'],
                                  fill=PatternFill("solid", fgColor="E2EFDA")))
    total = last + 1
    ws.cell(row=total, column=1, value="Total").font = Font(bold=True)
    for col in (2, 3, 4):
        L = get_column_letter(col)
        c = ws.cell(row=total, column=col, value=f"=SUM({L}2:{L}{last})")
        c.number_format = CURRENCY
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor=LIGHT)
    c = ws.cell(row=total, column=5, value=f'=IF(C{total}>0,D{total}/C{total},"")')
    c.number_format = PCT
    c.font = Font(bold=True)
    c.fill = PatternFill("solid", fgColor=LIGHT)
    widths(ws, {"A": 28, "B": 16, "C": 15, "D": 15, "E": 12, "F": 14})
    ws.freeze_panes = "A2"
    return ws


def build_forecast(wb, scenarios):
    ws = wb.create_sheet("Forecast")
    header(ws, 1, ["Scenario", "Month", "Revenue", "Direct cost", "Gross profit",
                   "OpEx", "Bad debt", "EBITDA", "Collections", "Net cash flow", "Cash balance"])
    growth_ref = {"Base": "Assumptions!$B$11", "Best": "Assumptions!$B$12", "Worst": "Assumptions!$B$13"}
    coll_ref = {"Base": "Assumptions!$B$14", "Best": "Assumptions!$B$15", "Worst": "Assumptions!$B$16"}
    r = 2
    for scenario in ("Base", "Best", "Worst"):
        df = scenarios[scenarios["Scenario"] == scenario].reset_index(drop=True)
        for m in range(1, 13):
            ws.cell(row=r, column=1, value=scenario)
            ws.cell(row=r, column=2, value=f"2026-{m:02d}")
            ws.cell(row=r, column=3,
                    value=f"=Assumptions!$B$22*(1+{growth_ref[scenario]})^{m}*Assumptions!$H${3 + m}")
            ws.cell(row=r, column=4, value=f"=C{r}*Assumptions!$B$23")
            ws.cell(row=r, column=5, value=f"=C{r}-D{r}")
            ws.cell(row=r, column=6, value=f"=Assumptions!$B$25*(1+Assumptions!$B$17)^{m}")
            ws.cell(row=r, column=7, value=f"=C{r}*Assumptions!$B$24")
            ws.cell(row=r, column=8, value=f"=E{r}-F{r}-G{r}")
            ws.cell(row=r, column=9, value=f"=C{r}*{coll_ref[scenario]}")
            ws.cell(row=r, column=10, value=f"=I{r}-D{r}-F{r}")
            base_ref = "Assumptions!$B$26" if m == 1 else f"K{r-1}"
            ws.cell(row=r, column=11, value=f"={base_ref}+J{r}")
            for col in (3, 4, 5, 6, 7, 8, 9, 10, 11):
                ws.cell(row=r, column=col).number_format = CURRENCY
            r += 1
    widths(ws, {"A": 10, "B": 10, "C": 15, "D": 14, "E": 14, "F": 13, "G": 12, "H": 14,
                "I": 14, "J": 14, "K": 15})
    ws.freeze_panes = "C2"
    return ws


def build_scenarios(wb, scenarios, drivers):
    ws = wb.create_sheet("Scenarios")
    ws["A1"] = "2026 scenario forecast"
    ws["A1"].font = Font(size=16, bold=True, color=INK)
    ws["A2"] = "Driver-based: last-3-month run-rate × growth × 2025 seasonality."
    ws["A2"].font = Font(size=10, italic=True, color=MUTED)
    header(ws, 3, ["Scenario", "Monthly growth", "Collection rate", "Revenue 2026",
                   "Gross profit 2026", "EBITDA 2026", "Net cash flow 2026", "Cash Dec 2026"])
    grows = {"Base": "Assumptions!$B$11", "Best": "Assumptions!$B$12", "Worst": "Assumptions!$B$13"}
    colls = {"Base": "Assumptions!$B$14", "Best": "Assumptions!$B$15", "Worst": "Assumptions!$B$16"}
    for i, name in enumerate(("Base", "Best", "Worst"), start=4):
        ws.cell(row=i, column=1, value=name).font = Font(bold=True)
        ws.cell(row=i, column=2, value=f"={grows[name]}").number_format = PCT
        ws.cell(row=i, column=3, value=f"={colls[name]}").number_format = PCT
        ws.cell(row=i, column=4, value=f'=SUMIF(Forecast!$A$2:$A$37,$A{i},Forecast!$C$2:$C$37)').number_format = CURRENCY
        ws.cell(row=i, column=5, value=f'=SUMIF(Forecast!$A$2:$A$37,$A{i},Forecast!$E$2:$E$37)').number_format = CURRENCY
        ws.cell(row=i, column=6, value=f'=SUMIF(Forecast!$A$2:$A$37,$A{i},Forecast!$H$2:$H$37)').number_format = CURRENCY
        ws.cell(row=i, column=7, value=f'=SUMIF(Forecast!$A$2:$A$37,$A{i},Forecast!$J$2:$J$37)').number_format = CURRENCY
        ws.cell(row=i, column=8, value=f'=SUMIFS(Forecast!$K$2:$K$37,Forecast!$A$2:$A$37,$A{i},Forecast!$B$2:$B$37,"2026-12")').number_format = CURRENCY

    section(ws, 8, "Monthly revenue by scenario")
    header(ws, 9, ["Month", "Base", "Best", "Worst"])
    for m in range(1, 13):
        r = 9 + m
        ws.cell(row=r, column=1, value=f"2026-{m:02d}")
        ws.cell(row=r, column=2, value=f'=SUMIFS(Forecast!$C$2:$C$37,Forecast!$A$2:$A$37,"Base",Forecast!$B$2:$B$37,$A{r})').number_format = CURRENCY
        ws.cell(row=r, column=3, value=f'=SUMIFS(Forecast!$C$2:$C$37,Forecast!$A$2:$A$37,"Best",Forecast!$B$2:$B$37,$A{r})').number_format = CURRENCY
        ws.cell(row=r, column=4, value=f'=SUMIFS(Forecast!$C$2:$C$37,Forecast!$A$2:$A$37,"Worst",Forecast!$B$2:$B$37,$A{r})').number_format = CURRENCY

    section(ws, 24, "Driver inputs used")
    labels = [("Last 3-month average revenue", drivers["last3_revenue"], CURRENCY),
              ("Direct-cost ratio", drivers["dc_ratio"], PCT),
              ("Bad-debt rate", drivers["bad_rate"], PCT),
              ("December 2025 OpEx", drivers["opex_last"], CURRENCY),
              ("Opening cash", drivers["start_cash"], CURRENCY)]
    for i, (label, val, fmt) in enumerate(labels, start=25):
        ws.cell(row=i, column=1, value=label)
        c = ws.cell(row=i, column=2, value=float(val))
        c.number_format = fmt

    widths(ws, {"A": 36, "B": 16, "C": 16, "D": 16, "E": 16, "F": 16, "G": 18, "H": 17})
    return ws


def build_contracts(wb, cp):
    ws = wb.create_sheet("Contract_Profitability")
    header(ws, 1, ["Rank", "Contract ID", "Client", "Service line", "Segment", "Region",
                   "Billing model", "Status", "Revenue (life)", "Direct cost", "Gross profit",
                   "Margin", "ROI on cost", "Low margin"])
    for i, row in enumerate(cp.itertuples(index=False), start=2):
        ws.cell(row=i, column=1, value=int(row.Rank))
        ws.cell(row=i, column=2, value=row.ContractID)
        ws.cell(row=i, column=3, value=row.ClientName)
        ws.cell(row=i, column=4, value=row.ServiceLine)
        ws.cell(row=i, column=5, value=row.Segment)
        ws.cell(row=i, column=6, value=row.Region)
        ws.cell(row=i, column=7, value=row.BillingModel)
        ws.cell(row=i, column=8, value=row.Status)
        money(ws, i, 9, float(row.Revenue))
        money(ws, i, 10, float(row.DirectCost))
        ws.cell(row=i, column=11, value=f"=I{i}-J{i}").number_format = CURRENCY
        ws.cell(row=i, column=12, value=f'=IF(I{i}>0,K{i}/I{i},"")').number_format = PCT
        ws.cell(row=i, column=13, value=f'=IF(J{i}>0,K{i}/J{i},"")').number_format = MULT
        ws.cell(row=i, column=14, value=f'=IF(AND(I{i}>0,L{i}<Assumptions!$B$18),"Yes","No")')
    last = 1 + len(cp)
    ws.conditional_formatting.add(f"N2:N{last}", FormulaRule(formula=['N2="Yes"'],
                                  fill=PatternFill("solid", fgColor="F4D6D6"),
                                  font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"L2:L{last}", FormulaRule(formula=['AND(ISNUMBER(L2),L2<0)'],
                                  font=Font(color=RED)))

    ws.cell(row=1, column=16, value="Margin bucket")
    ws.cell(row=1, column=17, value="Contracts")
    for j in (16, 17):
        c = ws.cell(row=1, column=j)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=OCHRE)
    margins = cp["Margin"].dropna() * 100
    buckets = [(-1e9, 0, "< 0%"), (0, 10, "0-10%"), (10, 15, "10-15%"),
               (15, 25, "15-25%"), (25, 35, "25-35%"), (35, 1e9, "35%+")]
    for i, (lo, hi, label) in enumerate(buckets, start=2):
        ws.cell(row=i, column=16, value=label)
        c = ws.cell(row=i, column=17, value=int(((margins > lo) & (margins <= hi)).sum()))
        c.number_format = "#,##0"

    widths(ws, {"A": 6, "B": 12, "C": 34, "D": 24, "E": 12, "F": 14, "G": 20,
                "H": 12, "I": 15, "J": 14, "K": 14, "L": 10, "M": 11, "N": 10,
                "O": 3, "P": 14, "Q": 10})
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:N{last}"
    return ws


def build_clients(wb, cl):
    ws = wb.create_sheet("Client_Profitability")
    header(ws, 1, ["Rank", "Client ID", "Client", "Industry", "Segment", "Region",
                   "Contracts", "Revenue (life)", "Direct cost", "Gross profit", "Margin",
                   "AR outstanding", "Revenue share", "Cumulative share"])
    n = len(cl)
    for i, row in enumerate(cl.itertuples(index=False), start=2):
        ws.cell(row=i, column=1, value=int(row.Rank))
        ws.cell(row=i, column=2, value=row.ClientID)
        ws.cell(row=i, column=3, value=row.ClientName)
        ws.cell(row=i, column=4, value=row.Industry)
        ws.cell(row=i, column=5, value=row.Segment)
        ws.cell(row=i, column=6, value=row.Region)
        ws.cell(row=i, column=7, value=int(row.Contracts))
        money(ws, i, 8, float(row.Revenue))
        money(ws, i, 9, float(row.DirectCost))
        ws.cell(row=i, column=10, value=f"=H{i}-I{i}").number_format = CURRENCY
        ws.cell(row=i, column=11, value=f'=IF(H{i}>0,J{i}/H{i},"")').number_format = PCT
        money(ws, i, 12, float(row.AROutstanding))
        ws.cell(row=i, column=13, value=f"=H{i}/SUM($H$2:$H${n+1})").number_format = PCT
        ws.cell(row=i, column=14, value=f"=SUM($M$2:M{i})").number_format = PCT
    total = n + 2
    ws.cell(row=total, column=1, value="Total").font = Font(bold=True)
    for col in (7, 8, 9, 10, 12):
        L = get_column_letter(col)
        c = ws.cell(row=total, column=col, value=f"=SUM({L}2:{L}{n+1})")
        c.number_format = CURRENCY if col != 7 else "#,##0"
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor=LIGHT)
    ws.conditional_formatting.add(f"K2:K{n+1}", FormulaRule(formula=['AND(ISNUMBER(K2),K2<0.15)'],
                                  font=Font(color=RED)))
    widths(ws, {"A": 6, "B": 10, "C": 34, "D": 22, "E": 12, "F": 14, "G": 10,
                "H": 15, "I": 14, "J": 14, "K": 9, "L": 14, "M": 12, "N": 13})
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:N{n+1}"
    return ws


def build_dimension(wb, name, df, label):
    ws = wb.create_sheet(name)
    header(ws, 1, [label, "Contracts", "Revenue (life)", "Direct cost", "Gross profit",
                   "Margin", "Revenue share"])
    n = len(df)
    for i, row in enumerate(df.itertuples(index=False), start=2):
        ws.cell(row=i, column=1, value=getattr(row, df.columns[0]))
        ws.cell(row=i, column=2, value=int(row.Contracts))
        money(ws, i, 3, float(row.Revenue))
        money(ws, i, 4, float(row.DirectCost))
        ws.cell(row=i, column=5, value=f"=C{i}-D{i}").number_format = CURRENCY
        ws.cell(row=i, column=6, value=f'=IF(C{i}>0,E{i}/C{i},"")').number_format = PCT
        ws.cell(row=i, column=7, value=f"=C{i}/SUM($C$2:$C${n+1})").number_format = PCT
    total = n + 2
    ws.cell(row=total, column=1, value="Total").font = Font(bold=True)
    for col in (2, 3, 4, 5):
        L = get_column_letter(col)
        c = ws.cell(row=total, column=col, value=f"=SUM({L}2:{L}{n+1})")
        c.number_format = CURRENCY if col > 2 else "#,##0"
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor=LIGHT)
    c = ws.cell(row=total, column=6, value=f'=IF(C{total}>0,E{total}/C{total},"")')
    c.number_format = PCT
    c.font = Font(bold=True)
    c.fill = PatternFill("solid", fgColor=LIGHT)
    widths(ws, {"A": 30, "B": 11, "C": 16, "D": 15, "E": 15, "F": 10, "G": 13})
    ws.freeze_panes = "A2"
    return ws


def build_breakeven(wb, ar, fm, drivers):
    ws = wb.create_sheet("BreakEven_ROI")
    ws["A1"] = "Break-even & investment appraisal"
    ws["A1"].font = Font(size=16, bold=True, color=INK)
    ws["A2"] = "2025 actuals drive break-even; the transformation case uses the assumptions sheet."
    ws["A2"].font = Font(size=10, italic=True, color=MUTED)

    section(ws, 4, "Break-even — 2025 actuals")
    header(ws, 5, ["Metric", "Value", "Formula / note"])
    rows = [
        ("Annual fixed costs", '=SUMIF(PnL!$A$2:$A$25,"2025*",PnL!$E$2:$E$25)+SUMIF(PnL!$A$2:$A$25,"2025*",PnL!$F$2:$F$25)', CURRENCY, "OpEx + bad debt"),
        ("Gross margin", '=SUMIF(PnL!$A$2:$A$25,"2025*",PnL!$D$2:$D$25)/SUMIF(PnL!$A$2:$A$25,"2025*",PnL!$B$2:$B$25)', PCT, "Gross profit / revenue"),
        ("Break-even revenue (annual)", "=B6/B7", CURRENCY, "Fixed costs / gross margin"),
        ("Break-even revenue (monthly)", "=B8/12", CURRENCY, "Annual / 12"),
        ("2025 actual revenue", '=SUMIF(PnL!$A$2:$A$25,"2025*",PnL!$B$2:$B$25)', CURRENCY, "Invoiced revenue"),
        ("Margin of safety", "=(B10-B8)/B10", PCT, "(Actual - break-even) / actual"),
        ("Forecast 2026 fixed costs", '=SUMIF(Forecast!$A$2:$A$37,"Base",Forecast!$F$2:$F$37)+SUMIF(Forecast!$A$2:$A$37,"Base",Forecast!$G$2:$G$37)', CURRENCY, "Base-case OpEx + bad debt"),
        ("Forecast 2026 break-even revenue", "=B12/B7", CURRENCY, "Forecast fixed costs / margin"),
    ]
    for i, (label, formula, fmt, note) in enumerate(rows, start=6):
        ws.cell(row=i, column=1, value=label).border = BOX
        c = ws.cell(row=i, column=2, value=formula)
        c.number_format = fmt
        c.font = Font(bold=True)
        c.border = BOX
        ws.cell(row=i, column=3, value=note).font = Font(size=9, color=MUTED)

    section(ws, 16, "Transformation investment")
    header(ws, 17, ["Metric", "Value", "Note"])
    inv_rows = [
        ("Investment", "=Assumptions!$B$7", CURRENCY, "One-off programme cost"),
        ("Incremental annual revenue", "=Assumptions!$B$8", CURRENCY, "Uplift once live"),
        ("Incremental gross margin", "=Assumptions!$B$9", PCT, "Margin on uplift"),
        ("Annual incremental gross profit", "=B19*B20", CURRENCY, "Revenue × margin"),
        ("Payback (months)", "=B18/B21*12", MULT, "Investment / annual GP × 12"),
        ("3-year ROI", "=(3*B21-B18)/B18", PCT, "Cumulative GP vs investment"),
        ("Discount rate", "=Assumptions!$B$10", PCT, "Cost of capital"),
        ("NPV @ discount rate", "=-B18+B21/(1+B24)+B21/(1+B24)^2+B21/(1+B24)^3", CURRENCY, "Three-year cash flows"),
        ("IRR", "=IRR(F19:F22)", PCT, "From cash-flow row"),
    ]
    for i, (label, formula, fmt, note) in enumerate(inv_rows, start=18):
        ws.cell(row=i, column=1, value=label).border = BOX
        c = ws.cell(row=i, column=2, value=formula)
        c.number_format = fmt
        c.font = Font(bold=True)
        c.border = BOX
        ws.cell(row=i, column=3, value=note).font = Font(size=9, color=MUTED)

    ws.cell(row=18, column=5, value="Year").font = Font(bold=True)
    ws.cell(row=18, column=6, value="Cash flow").font = Font(bold=True)
    for j, (year, formula) in enumerate([(0, "=-B18"), (1, "=B21"), (2, "=B21"), (3, "=B21")], start=19):
        ws.cell(row=j, column=5, value=year)
        c = ws.cell(row=j, column=6, value=formula)
        c.number_format = CURRENCY

    section(ws, 27, "NPV sensitivity")
    header(ws, 28, ["Discount rate", "NPV", "Decision"])
    for i, rate in enumerate([0.10, 0.15, 0.18, 0.25, 0.30, 0.40], start=29):
        c = ws.cell(row=i, column=1, value=rate)
        c.number_format = PCT
        ws.cell(row=i, column=2,
                value=f"=-$B$18+$B$21/(1+A{i})+$B$21/(1+A{i})^2+$B$21/(1+A{i})^3").number_format = CURRENCY
        ws.cell(row=i, column=3, value=f'=IF(B{i}>0,"Accept","Reject")')
    ws.conditional_formatting.add("C29:C34", FormulaRule(formula=['C29="Reject"'],
                                  fill=PatternFill("solid", fgColor="F4D6D6")))

    widths(ws, {"A": 34, "B": 18, "C": 34, "D": 3, "E": 8, "F": 16})
    return ws


def build_market(wb, market, comp, mk):
    ws = wb.create_sheet("Market")
    ws["A1"] = "Market & competitor analysis (2025)"
    ws["A1"].font = Font(size=16, bold=True, color=INK)
    ws["A2"] = "TAM by service line, our share, weighted growth and concentration."
    ws["A2"].font = Font(size=10, italic=True, color=MUTED)
    header(ws, 3, ["Service line", "TAM 2025", "Growth", "Our revenue 2025", "Share"])
    for i, row in enumerate(market.itertuples(index=False), start=4):
        ws.cell(row=i, column=1, value=row.ServiceLine).border = BOX
        money(ws, i, 2, float(row.MarketSize2025)).border = BOX
        c = ws.cell(row=i, column=3, value=float(row.GrowthPct))
        c.number_format = PCT
        c.border = BOX
        money(ws, i, 4, float(row.OurRevenue2025)).border = BOX
        c = ws.cell(row=i, column=5, value=f"=D{i}/B{i}")
        c.number_format = PCT
        c.border = BOX
    n = len(market)
    total = 3 + n + 1
    ws.cell(row=total, column=1, value="Total").font = Font(bold=True)
    for col in (2, 4):
        L = get_column_letter(col)
        c = ws.cell(row=total, column=col, value=f"=SUM({L}4:{L}{3+n})")
        c.number_format = CURRENCY
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor=LIGHT)
    c = ws.cell(row=total, column=5, value=f"=D{total}/B{total}")
    c.number_format = PCT
    c.font = Font(bold=True)
    c.fill = PatternFill("solid", fgColor=LIGHT)

    section(ws, total + 2, "Overall position")
    metrics = [
        ("TAM 2025", f"=B{total}", CURRENCY),
        ("Our revenue 2025", f"=D{total}", CURRENCY),
        ("Overall market share", f"=B{total+4}/B{total+3}", PCT),
        ("Weighted market growth", f"=SUMPRODUCT(B4:B{3+n},C4:C{3+n})/B{total}", PCT),
        ("HHI (0-10,000)", None, MULT),
    ]
    start = total + 3
    for i, (label, formula, fmt) in enumerate(metrics):
        r = start + i
        ws.cell(row=r, column=1, value=label).font = Font(bold=True)
        if label.startswith("HHI"):
            continue
        c = ws.cell(row=r, column=2, value=formula)
        c.number_format = fmt

    comp_start = start + len(metrics) + 2
    section(ws, comp_start, "Competitor benchmark")
    header(ws, comp_start + 1, ["Rank", "Competitor", "Share %", "Pricing index",
                               "Positioning", "Strength", "Weakness"])
    for i, row in enumerate(comp.itertuples(index=False), start=comp_start + 2):
        ws.cell(row=i, column=1, value=int(row.Rank))
        ws.cell(row=i, column=2, value=row.Competitor)
        c = ws.cell(row=i, column=3, value=float(row.MarketSharePct))
        c.number_format = "0.00"
        ws.cell(row=i, column=4, value=int(row.PricingIndex))
        ws.cell(row=i, column=5, value=row.Positioning)
        ws.cell(row=i, column=6, value=row.Strength)
        ws.cell(row=i, column=7, value=row.Weakness)
    first_comp = comp_start + 2
    last_comp = first_comp + len(comp) - 1
    hhi_row = start + 4
    c = ws.cell(row=hhi_row, column=2, value=f"=SUMPRODUCT(C{first_comp}:C{last_comp},C{first_comp}:C{last_comp})")
    c.number_format = MULT
    c.font = Font(bold=True)

    widths(ws, {"A": 30, "B": 18, "C": 12, "D": 18, "E": 22, "F": 26, "G": 24})
    ws.freeze_panes = "A4"
    return ws


def build_docs(wb, c, kpis):
    ws = wb.create_sheet("Documentation")
    ws["A1"] = "Documentation — Financial_Model.xlsx"
    ws["A1"].font = Font(size=16, bold=True, color=INK)
    ws["A3"] = "Purpose"
    ws["A3"].font = Font(bold=True, size=11, color=TEAL)
    ws["A4"] = ("Driver-based FP&A model for Meridian Advisory Partners (2024-2025 actuals, "
                "2026 forecast). Built as the Excel companion to the T-SQL model in ../sql/ "
                "and the Python harness in ../analysis/finance_pipeline.py.")
    ws["A4"].alignment = Alignment(wrap_text=True)
    ws.merge_cells("A4:F4")
    ws.row_dimensions[4].height = 40

    ws["A5"] = ("Scope: PnL, Cash_Flow and Budget_vs_Actual cover Jan 2024 - Dec 2025. "
                "Contract, Client, Service_Lines, Segments and Regions cover full contract life "
                "(billings run into 2026), so their revenue totals are higher than the 24-month P&L.")
    ws["A5"].font = Font(size=9, italic=True, color=MUTED)
    ws["A5"].alignment = Alignment(wrap_text=True)
    ws.merge_cells("A5:F5")
    ws.row_dimensions[5].height = 40

    ws["A6"] = "Sheet guide"
    ws["A6"].font = Font(bold=True, size=11, color=TEAL)
    header(ws, 7, ["Sheet", "Contents"])
    guide = [
        ("Assumptions", "All model inputs and drivers; change these to recalculate."),
        ("PnL", "Monthly revenue, direct cost, gross profit, OpEx, bad debt and EBITDA."),
        ("Cash_Flow", "Collections, payments and the cash-balance roll-forward."),
        ("Budget_vs_Actual", "Monthly revenue vs budget."),
        ("Opex_Variance", "OPEX actual vs budget by category with favourability."),
        ("Forecast", "Driver-based 2026 monthly forecast for Base, Best and Worst."),
        ("Scenarios", "Scenario summary and monthly revenue pivot for charting."),
        ("Contract_Profitability", "138 valid contracts ranked by gross profit."),
        ("Client_Profitability", "56 clients, margin, AR and Pareto concentration."),
        ("Service_Lines / Segments / Regions", "Dimensional profitability cuts."),
        ("BreakEven_ROI", "Break-even, payback, 3-year ROI, NPV and IRR."),
        ("Market", "TAM, market share, weighted growth, HHI and competitors."),
        ("Dashboard", "Executive KPI view and native Excel charts."),
    ]
    for i, (a, b) in enumerate(guide, start=8):
        ws.cell(row=i, column=1, value=a).font = Font(bold=True)
        ws.cell(row=i, column=2, value=b).alignment = Alignment(wrap_text=True)

    r = 8 + len(guide) + 2
    ws.cell(row=r, column=1, value="Definitions").font = Font(bold=True, size=11, color=TEAL)
    defs = [
        ("Revenue (P&L)", "Invoiced value for 2024-2025 (accrual), excluding negative/credit-note errors."),
        ("Revenue (life)", "Invoiced value across the full contract life, including 2026 billings."),
        ("Collections", "Invoices with Status = Paid, grouped by PaidDate."),
        ("Direct cost", "Labor + subcontractor + expenses; 3 outliers excluded."),
        ("Gross profit", "Revenue − direct cost."),
        ("EBITDA", "Gross profit − OpEx − bad debt."),
        ("AR", "InvoiceDate ≤ 2025-12-31 and (PaidDate is null or > cutoff), not written off."),
        ("DSO", "Average days between InvoiceDate and PaidDate on paid invoices."),
        ("Break-even", "Fixed costs (OpEx + bad debt) ÷ gross margin %."),
    ]
    r += 1
    for a, b in defs:
        ws.cell(row=r, column=1, value=a).font = Font(bold=True)
        ws.cell(row=r, column=2, value=b)
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="Cleaning log").font = Font(bold=True, size=11, color=TEAL)
    header(ws, r + 1, ["Step", "Count"])
    log_rows = [
        ("Invoices loaded (raw)", c["log"]["invoices_raw"]),
        ("Duplicate invoices removed", c["log"]["duplicate_invoices_removed"]),
        ("Negative invoices removed", c["log"]["negative_invoices_removed"]),
        ("Invoices after cleaning", c["log"]["invoices_clean"]),
        ("Cost rows loaded", c["log"]["costs_raw"]),
        ("Cost outliers flagged", c["log"]["cost_outliers_flagged"]),
        ("Zero-value contracts excluded", c["log"]["zero_value_contracts"]),
    ]
    rr = r + 2
    for a, b in log_rows:
        ws.cell(row=rr, column=1, value=a)
        ws.cell(row=rr, column=2, value=b)
        rr += 1

    rr += 1
    ws.cell(row=rr, column=1, value="Reconciliation").font = Font(bold=True, size=11, color=TEAL)
    header(ws, rr + 1, ["KPI", "Value"])
    recon = [
        ("Revenue 2025", kpis["Revenue2025"]),
        ("Gross margin TTM", kpis["GrossMarginTTM"]),
        ("EBITDA TTM", kpis["EBITDATTM"]),
        ("Cash Dec 2025", kpis["CashBalanceDec2025"]),
        ("DSO (days)", kpis["DSO"]),
        ("AR total", kpis["ARTOTAL"]),
        ("Break-even revenue", kpis["BreakEvenAnnual"]),
        ("NPV @ 18%", kpis["InvestmentNPV"]),
        ("IRR", kpis["InvestmentIRR"]),
    ]
    rr += 2
    for a, b in recon:
        ws.cell(row=rr, column=1, value=a)
        cell = ws.cell(row=rr, column=2, value=float(b))
        cell.number_format = PCT if a in ("Gross margin TTM", "IRR") else (
            MULT if a == "DSO (days)" else CURRENCY)
        rr += 1

    widths(ws, {"A": 34, "B": 90, "C": 14, "D": 14, "E": 14, "F": 14})
    return ws


def charts(wb):
    dash = wb["Dashboard"]

    def line(anchor, sheet, title, min_col, max_col, header_row, last_row, cat_col, cat_start):
        ch = LineChart()
        ch.title = title
        ch.style = 12
        ch.height, ch.width = 16, 8
        data = Reference(wb[sheet], min_col=min_col, max_col=max_col,
                         min_row=header_row, max_row=last_row)
        cats = Reference(wb[sheet], min_col=cat_col, min_row=cat_start, max_row=last_row)
        ch.add_data(data, titles_from_data=True)
        ch.set_categories(cats)
        ch.x_axis.delete = False
        ch.y_axis.delete = False
        dash.add_chart(ch, anchor)

    def bar(anchor, sheet, title, col, header_row, last_row, cat_col, cat_start, horizontal=True):
        ch = BarChart()
        ch.type = "bar" if horizontal else "col"
        ch.style = 10
        ch.height, ch.width = 16, 8
        data = Reference(wb[sheet], min_col=col, min_row=header_row, max_row=last_row)
        cats = Reference(wb[sheet], min_col=cat_col, min_row=cat_start, max_row=last_row)
        ch.add_data(data, titles_from_data=True)
        ch.set_categories(cats)
        if horizontal:
            ch.legend = None
        ch.x_axis.delete = False
        ch.y_axis.delete = False
        dash.add_chart(ch, anchor)

    line("D4", "Budget_vs_Actual", "Monthly billings vs budget (₦)", 2, 3, 1, 25, 1, 2)
    line("D22", "PnL", "Margin trend (%)", 8, 9, 1, 25, 1, 2)

    combo = BarChart()
    combo.type = "col"
    combo.title = "Net cash flow (bars) vs cash balance (line, ₦)"
    combo.style = 10
    combo.height, combo.width = 16, 8
    combo.add_data(Reference(wb["Cash_Flow"], min_col=5, min_row=1, max_row=25),
                   titles_from_data=True)
    combo.set_categories(Reference(wb["Cash_Flow"], min_col=1, min_row=2, max_row=25))
    combo.y_axis.title = "Net cash flow"
    combo.y_axis.crosses = "max"
    ln = LineChart()
    ln.add_data(Reference(wb["Cash_Flow"], min_col=6, min_row=1, max_row=25),
                titles_from_data=True)
    ln.y_axis.axId = 200
    ln.y_axis.title = "Cash balance"
    combo += ln
    dash.add_chart(combo, "D40")

    line("N4", "Scenarios", "2026 revenue by scenario (₦)", 2, 4, 9, 21, 1, 10)
    bar("N22", "Opex_Variance", "OPEX variance vs budget (₦)", 4, 1, 7, 1, 2)
    bar("N40", "Client_Profitability", "Top-10 clients by revenue (₦)", 8, 1, 11, 3, 2)
    bar("N58", "Market", "Our market share by service line (%)", 5, 3, 9, 1, 4)
    bar("D76", "Contract_Profitability", "Contract margin distribution", 17, 1, 7, 16, 2)

    pie = PieChart()
    pie.title = "Revenue mix by service line"
    pie.height, pie.width = 8, 8
    pie.add_data(Reference(wb["Service_Lines"], min_col=3, min_row=1, max_row=7),
                 titles_from_data=True)
    pie.set_categories(Reference(wb["Service_Lines"], min_col=1, min_row=2, max_row=7))
    pie.dataLabels = DataLabelList()
    pie.dataLabels.showPercent = True
    dash.add_chart(pie, "D58")


def dashboard(wb, kpis):
    dash = wb.create_sheet("Dashboard")
    dash["A1"] = "Meridian Advisory Partners — FP&A dashboard"
    dash["A1"].font = Font(size=18, bold=True, color=INK)
    dash["A2"] = "2024-2025 actuals · 2026 forecast · NGN · driver-based model"
    dash["A2"].font = Font(size=10, italic=True, color=MUTED)
    dash.sheet_view.showGridLines = False

    blocks = [
        ("Profitability", [
            ("Revenue 2025", kpis["Revenue2025"], CURRENCY),
            ("Revenue 2024", kpis["Revenue2024"], CURRENCY),
            ("Gross profit TTM", kpis["GrossProfitTTM"], CURRENCY),
            ("Gross margin", kpis["GrossMarginTTM"], PCT),
            ("EBITDA TTM", kpis["EBITDATTM"], CURRENCY),
            ("EBITDA margin", kpis["EBITDAMarginTTM"], PCT),
        ]),
        ("Cash & working capital", [
            ("Cash, Dec 2025", kpis["CashBalanceDec2025"], CURRENCY),
            ("DSO (days)", kpis["DSO"], MULT),
            ("Accounts receivable", kpis["ARTOTAL"], CURRENCY),
            ("Overdue AR", kpis["OverdueTotal"], CURRENCY),
            ("Bad debt TTM", kpis["BadDebtTTM"], CURRENCY),
        ]),
        ("Portfolio", [
            ("Valid contracts", kpis["Contracts"], "#,##0"),
            ("Active clients", kpis["Clients"], "#,##0"),
            ("Low-margin contracts", kpis["LowMarginContracts"], "#,##0"),
            ("Top-20% client revenue share", kpis["Top20PctClientRevenueShare"], PCT),
            ("Clients covering 80%", kpis["ClientCount80Pct"], "#,##0"),
        ]),
        ("Budget & forecast", [
            ("2025 revenue vs budget", kpis["RevenueBudgetVariance"], CURRENCY),
            ("Break-even revenue", kpis["BreakEvenAnnual"], CURRENCY),
            ("Margin of safety", kpis["MarginOfSafety"], PCT),
            ("Forecast 2026 revenue", kpis["Forecast2026RevenueBase"], CURRENCY),
            ("Forecast 2026 EBITDA", kpis["Forecast2026EBITDABase"], CURRENCY),
            ("Forecast 2026 cash", kpis["Forecast2026CashBase"], CURRENCY),
        ]),
        ("Investment", [
            ("Payback (months)", kpis["InvestmentPaybackMonths"], MULT),
            ("3-year ROI", kpis["InvestmentROI3yr"], PCT),
            ("NPV @ 18%", kpis["InvestmentNPV"], CURRENCY),
            ("IRR", kpis["InvestmentIRR"], PCT),
        ]),
        ("Market", [
            ("TAM 2025", kpis["TAM"], CURRENCY),
            ("Our market share", kpis["OverallMarketShare"], PCT),
            ("HHI", kpis["HHI"], MULT),
        ]),
    ]

    r = 4
    for title, items in blocks:
        section(dash, r, title)
        r += 1
        for label, val, fmt in items:
            dash.cell(row=r, column=1, value=label).font = Font(size=10, color=INK)
            c = dash.cell(row=r, column=2, value=float(val) if isinstance(val, (int, float, np.floating)) else val)
            c.number_format = fmt
            c.font = Font(size=10, bold=True)
            c.alignment = Alignment(horizontal="right")
            dash.cell(row=r, column=1).border = BOX
            c.border = BOX
            r += 1
        r += 1

    widths(dash, {"A": 30, "B": 20, "C": 3, "D": 2})
    dash.freeze_panes = "A4"
    return dash


def main():
    c = fp.load_clean()
    m = fp.monthly_model(c)
    cm = fp.contract_models(c)
    ar = fp.ar_dso(c, m["pnl"])
    bm = fp.budget_models(c, m["pnl"])
    fm = fp.forecast_models(c, m)
    br = fp.breakeven_roi(m, fm)
    mk = fp.market_model(c, cm)

    pnl, cash = m["pnl"], m["cash"]
    ttm = pnl.tail(12)

    kpis = {
        "Revenue2024": float(pnl.loc[pnl.index.year == 2024, "Revenue"].sum()),
        "Revenue2025": float(pnl.loc[pnl.index.year == 2025, "Revenue"].sum()),
        "RevenueTTM": float(ttm["Revenue"].sum()),
        "GrossProfitTTM": float(ttm["GrossProfit"].sum()),
        "GrossMarginTTM": float(ttm["GrossProfit"].sum() / ttm["Revenue"].sum()),
        "EBITDATTM": float(ttm["EBITDA"].sum()),
        "EBITDAMarginTTM": float(ttm["EBITDA"].sum() / ttm["Revenue"].sum()),
        "OpExTTM": float(ttm["OpEx"].sum()),
        "BadDebtTTM": float(ttm["BadDebt"].sum()),
        "CashBalanceDec2025": float(cash["CashBalance"].iloc[-1]),
        "DSO": ar["dso"],
        "ARTOTAL": ar["ar_total"],
        "ARDays": ar["ar_days"],
        "OverdueTotal": ar["overdue_total"],
        "Contracts": int(c["contracts"]["IsValid"].sum()),
        "Clients": int(cm["client_pnl"]["ClientID"].nunique()),
        "AvgContractMargin": float(cm["contract_pnl"]["Margin"].mean()),
        "LowMarginContracts": int(cm["contract_pnl"]["LowMargin"].sum()),
        "Top20PctClientRevenueShare": float(cm["client_pnl"]["RevenueShare"].head(int(np.ceil(len(cm["client_pnl"]) * 0.2))).sum()),
        "ClientCount80Pct": int((cm["client_pnl"]["CumulativeShare"] < 0.8).sum() + 1),
        "RevenueBudgetVariance": float(bm["revenue_budget"]["Variance"].sum()),
        "OpExBudgetVariance": float(bm["opex_variance"]["Variance"].sum()),
        "BreakEvenAnnual": br["be_annual"],
        "MarginOfSafety": br["safety"],
        "InvestmentPaybackMonths": br["payback"],
        "InvestmentROI3yr": br["roi3"],
        "InvestmentNPV": br["npv"],
        "InvestmentIRR": br["irr"],
        "Forecast2026RevenueBase": float(fm["base"]["Revenue"].sum()),
        "Forecast2026EBITDABase": float(fm["base"]["EBITDA"].sum()),
        "Forecast2026CashBase": float(fm["base"]["CashBalance"].iloc[-1]),
        "TAM": mk["total_tam"],
        "OurRevenue2025": mk["our_total"],
        "OverallMarketShare": mk["overall_share"],
        "WeightedMarketGrowth": mk["weighted_growth"],
        "HHI": mk["hhi"],
    }

    wb = Workbook()
    wb.remove(wb.active)
    build_assumptions(wb, fm["drivers"], pnl)
    build_pnl(wb, pnl)
    build_cash(wb, cash)
    build_budget(wb, pnl, c["budget"])
    build_opex(wb, bm["opex_variance"])
    build_forecast(wb, fm["scenarios"])
    build_scenarios(wb, fm["scenarios"], fm["drivers"])
    build_contracts(wb, cm["contract_pnl"])
    build_clients(wb, cm["client_pnl"])
    build_dimension(wb, "Service_Lines", cm["service_pnl"], "Service line")
    build_dimension(wb, "Segments", cm["segment_pnl"], "Segment")
    build_dimension(wb, "Regions", cm["region_pnl"], "Region")
    build_breakeven(wb, ar, fm, fm["drivers"])
    build_market(wb, mk["market"], mk["competitors"], mk)
    build_docs(wb, c, kpis)
    dashboard(wb, kpis)
    charts(wb)
    wb.move_sheet("Dashboard", offset=-(len(wb.sheetnames) - 1))
    wb.active = 0
    wb.calculation.fullCalcOnLoad = True
    wb.properties.title = "Meridian Advisory Partners — Financial Model"
    wb.properties.creator = "DataAnalyst_MS portfolio"
    wb.save(XLSX)

    summary = {"kpis": kpis, "log": c["log"], "drivers": fm["drivers"]}
    (HERE / "summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")

    print(f"wrote {XLSX} ({len(wb.sheetnames)} sheets)")
    for name in wb.sheetnames:
        print(f"  - {name}")
    print(f"revenue 2025 = {kpis['Revenue2025']:,.2f}")
    print(f"EBITDA TTM   = {kpis['EBITDATTM']:,.2f}")
    print(f"IRR          = {kpis['InvestmentIRR']:.4%}")


if __name__ == "__main__":
    main()
