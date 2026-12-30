from __future__ import annotations
import json
import pandas as pd
from pathlib import Path
from dq_framework import make_check, write_dq_log, summarize, utc_now

ROOT = Path(__file__).resolve().parents[1]


def load_csv(p):
    return pd.read_csv(p)


def check_unique(df, col, phase, cid, desc):
    dup = int(df[col].duplicated().sum())
    return make_check(cid, phase, f"{col}_unique", desc or f"{col} unique", "0 duplicates", f"duplicates={dup}", dup)


def check_non_null(df, cols, phase, cid, name, desc):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        return make_check(cid, phase, name, desc, "columns exist", f"missing={missing} (check skipped)", 0, "SKIP")
    nulls = int(df[cols].isna().sum().sum())
    return make_check(cid, phase, name, desc, "0 null cells", f"null_cells={nulls}", nulls)


def check_non_negative(df, cols, phase, cid, name, desc):
    present = [c for c in cols if c in df.columns]
    if not present:
        return make_check(cid, phase, name, desc, "columns exist", f"none of {cols} present (check skipped)", 0, "SKIP")
    bad = int(sum((pd.to_numeric(df[c], errors="coerce") < 0).sum() for c in present))
    return make_check(cid, phase, name, desc, "0 negative values", f"negative_values={bad} (columns={present})", bad)


def check_fk(child, child_col, parent, parent_col, phase, cid, name, desc):
    keys = set(parent[parent_col].dropna().astype(str))
    vals = child[child_col].dropna().astype(str)
    orphans = int((~vals.isin(keys)).sum())
    return make_check(cid, phase, name, desc, "0 orphan keys", f"orphans={orphans}", orphans)


def check_dates(df, cols, phase, cid, name, desc):
    bad = 0
    for c in cols:
        orig = df[c].notna() & (df[c].astype(str).str.strip() != "")
        s = pd.to_datetime(df[c], format="mixed", dayfirst=True, errors="coerce")
        bad += int((orig & s.isna()).sum())
    return make_check(cid, phase, name, desc, "0 unparseable non-empty dates", f"unparseable={bad} (columns={cols})", bad)


def check_domain(df, col, allowed, phase, cid, name, desc):
    vals = set(df[col].dropna().astype(str).unique())
    bad = sorted(vals - set(map(str, allowed)))
    return make_check(cid, phase, name, desc, f"subset of {sorted(map(str, allowed))}", f"unexpected={bad}", len(bad))


def run_phase_phase5(base: Path):
    phase = "Phase 5"
    rows = []
    data = base / "data"
    clean = base / "outputs" / "cleaned"
    star = base / "powerbi" / "data"
    clients = load_csv(data / "Clients.csv")
    contracts = load_csv(data / "Contracts.csv")
    inv_raw = load_csv(data / "Invoices.csv")
    ts = utc_now()

    # Raw-source cleaning checks: documented planted defects removed by ETL (WARN, not clean-layer failure)
    n_neg = int((pd.to_numeric(inv_raw["Amount"], errors="coerce") < 0).sum())
    rows.append(make_check("P5-RAW-001", phase, "raw_negative_invoices_flagged", "[RAW SOURCE] Planted negative invoices present in raw input and removed by ETL (expected raw defect, not clean-layer failure)", "planted defects present in raw (expected >0; removed in ETL)", f"raw_negative_invoices={n_neg} (also tracked by pipeline ETL log)", 0, "WARN", ts))
    dup_biz = int(inv_raw.duplicated(subset=["ContractID", "InvoiceDate", "Amount", "Status"]).sum())
    rows.append(make_check("P5-RAW-002", phase, "raw_duplicate_business_keys_flagged", "[RAW SOURCE] Planted duplicate business-key invoices in raw input and removed by ETL (expected raw defect, not clean-layer failure)", "planted duplicates present in raw (expected >0; deduplicated in ETL)", f"raw_duplicate_business_keys={dup_biz} (expected 15 raw rows removed incl. duplicates)", 0, "WARN", ts))

    # Clean-layer checks on pipeline cleaned export
    inv_cl = load_csv(clean / "Invoices_Clean.csv")
    rows.append(check_unique(inv_cl, "InvoiceID", phase, "P5-CLN-001", "[CLEAN LAYER] InvoiceID unique after ETL"))
    rows.append(check_non_negative(inv_cl, ["Amount"], phase, "P5-CLN-002", "clean_invoice_amount_non_negative", "[CLEAN LAYER] Clean invoice amounts non-negative"))
    rows.append(check_dates(inv_cl, ["InvoiceDate", "PaidDate"], phase, "P5-CLN-003", "clean_invoice_dates_parseable", "[CLEAN LAYER] Clean invoice dates parseable"))
    rows.append(check_fk(inv_cl, "ContractID", contracts, "ContractID", phase, "P5-CLN-004", "clean_invoice_contract_fk", "[CLEAN LAYER] Clean invoices reference valid ContractID"))
    rows.append(check_fk(contracts, "ClientID", clients, "ClientID", phase, "P5-CLN-005", "contract_client_fk", "Contracts reference valid ClientID"))

    # Python equivalents of sql/03_post_etl_audit.sql blocks 1-16 executed on committed star-schema CSV exports.
    # Live T-SQL execution on SQL Server is UNVERIFIED here; descriptions carry [SQL-AUDIT CSV EQUIV].
    s_clients = load_csv(star / "DimClients.csv")
    s_contracts = load_csv(star / "DimContracts.csv")
    s_inv = load_csv(star / "FactInvoices.csv")
    s_costs = load_csv(star / "FactContractCosts.csv")
    s_opex = load_csv(star / "FactOpex.csv")
    s_budget = load_csv(star / "FactBudget.csv")
    s_market = load_csv(base / "outputs" / "results" / "market_share.csv")
    s_comp = load_csv(star / "DimCompetitor.csv")
    kpis = json.loads((base / "outputs" / "summary.json").read_text(encoding="utf-8"))["kpis"]

    counts_map = [
        ("DimClients", len(s_clients)),
        ("DimContracts", len(s_contracts)),
        ("FactInvoices", len(s_inv)),
        ("FactContractCosts", len(s_costs)),
        ("FactOpex", len(s_opex)),
        ("FactBudget", len(s_budget)),
        ("market_share", len(s_market)),
        ("DimCompetitor", len(s_comp)),
    ]
    empty_tables = sum(1 for _, n in counts_map if n == 0)
    rows.append(make_check("P5-SQL-01", phase, "post_etl_row_counts_nonzero", "[SQL-AUDIT CSV EQUIV] Block 1 row counts non-zero across 8 mapped star-schema/result exports", "0 empty tables", f"empty={empty_tables}; " + ", ".join(f"{k}={v}" for k, v in counts_map), empty_tables, ts=ts))

    dup_res = int(s_inv.duplicated(subset=["ContractID", "InvoiceDate", "Amount", "Status"]).sum())
    rows.append(make_check("P5-SQL-02", phase, "post_etl_duplicate_business_invoices", "[SQL-AUDIT CSV EQUIV] Block 2 residual duplicate business invoices (ContractID,InvoiceDate,Amount,Status) in FactInvoices", "0", f"{dup_res}", dup_res, ts=ts))
    neg_res = int((s_inv["Amount"] < 0).sum())
    rows.append(make_check("P5-SQL-03", phase, "post_etl_negative_amounts", "[SQL-AUDIT CSV EQUIV] Block 3 negative invoice amounts in FactInvoices", "0", f"{neg_res}", neg_res, ts=ts))
    orphan_inv = int((~s_inv["ContractID"].astype(str).isin(set(s_contracts["ContractID"].astype(str)))).sum())
    rows.append(make_check("P5-SQL-04", phase, "post_etl_orphan_invoices", "[SQL-AUDIT CSV EQUIV] Block 4 FactInvoices.ContractID orphan vs DimContracts.ContractID", "0", f"{orphan_inv}", orphan_inv, ts=ts))
    orphan_cost = int((~s_costs["ContractID"].astype(str).isin(set(s_contracts["ContractID"].astype(str)))).sum())
    rows.append(make_check("P5-SQL-05", phase, "post_etl_orphan_costs", "[SQL-AUDIT CSV EQUIV] Block 5 FactContractCosts.ContractID orphan vs DimContracts.ContractID", "0", f"{orphan_cost}", orphan_cost, ts=ts))

    inv_d = pd.to_datetime(s_inv["InvoiceDate"], format="mixed", errors="coerce")
    opex_d = pd.to_datetime(s_opex["MonthDate"], format="mixed", errors="coerce")
    cov_bad = int(inv_d.isna().sum() + opex_d.isna().sum())
    cov_act = f"inv={inv_d.min().date()}..{inv_d.max().date()}, opex={opex_d.min().date()}..{opex_d.max().date()}"
    rows.append(make_check("P5-SQL-06", phase, "post_etl_date_coverage", "[SQL-AUDIT CSV EQUIV] Block 6 date coverage parseable on FactInvoices.InvoiceDate and FactOpex.MonthDate", "0 unparseable dates", f"{cov_act}; unparseable={cov_bad}", cov_bad, ts=ts))

    n_ind = int(s_clients["Industry"].nunique())
    rows.append(make_check("P5-SQL-07", phase, "post_etl_industry_hygiene", "[SQL-AUDIT CSV EQUIV] Block 7 clean industry category count in DimClients (SQL comment: expect 6)", "6 distinct industries", f"{n_ind} ({sorted(s_clients['Industry'].unique())})", abs(n_ind - 6), ts=ts))

    inval = int((~s_contracts["IsValid"].astype(str).isin(["True", "1"])).sum())
    rows.append(make_check("P5-SQL-08", phase, "post_etl_invalid_contracts_flagged", "[SQL-AUDIT CSV EQUIV] Block 8 zero-value contracts flagged IsValid=False (SQL comment: expect 2)", "2 flagged invalid", f"{inval}", abs(inval - 2), ts=ts))

    outl_mask = pd.to_numeric(s_costs["CostOutlier"], errors="coerce") == 1
    outliers = int(outl_mask.sum())
    rows.append(make_check("P5-SQL-09", phase, "post_etl_cost_outliers_flagged", "[SQL-AUDIT CSV EQUIV] Block 9 cost outliers flagged CostOutlier=1 (SQL comment: expect 3)", "3 flagged outliers", f"{outliers}", abs(outliers - 3), ts=ts))

    status_dist = {k: int(v) for k, v in s_inv["Status"].value_counts().to_dict().items()}
    bad_status = int((~s_inv["Status"].isin(["Paid", "Outstanding", "WrittenOff"])).sum())
    rows.append(make_check("P5-SQL-10", phase, "post_etl_invoice_status_distribution", "[SQL-AUDIT CSV EQUIV] Block 10 invoice statuses within expected domain (Paid/Outstanding/WrittenOff)", "0 unexpected statuses", f"unexpected={bad_status}; dist={status_dist}", bad_status, ts=ts))

    yr_rev = s_inv.assign(Yr=inv_d.dt.year).groupby("Yr")["Amount"].sum()
    neg_yr = int((yr_rev < 0).sum())
    rows.append(make_check("P5-SQL-11", phase, "post_etl_revenue_by_year_non_negative", "[SQL-AUDIT CSV EQUIV] Block 11 annual invoice revenue non-negative across years", "0 negative-revenue years", f"negative_years={neg_yr}; years={ {int(k): round(float(v), 2) for k, v in yr_rev.items()} }", neg_yr, ts=ts))

    contract_net = float(s_contracts.loc[s_contracts["IsValid"].astype(str).isin(["True", "1"]), "NetValue"].sum())
    inv_total = float(s_inv.loc[s_inv["Amount"] >= 0, "Amount"].sum())
    var_ci = round(contract_net - inv_total, 2)
    rows.append(make_check("P5-SQL-12", phase, "post_etl_contract_vs_invoiced_variance", "[SQL-AUDIT CSV EQUIV] Block 12 valid contract NetValue vs invoiced value variance (SQL reports variance, does not assert zero)", "reported variance (context metric; tolerance 0.01 NGN only for exact equality claims)", f"contract_net={contract_net:.2f}, invoiced={inv_total:.2f}, variance={var_ci:.2f}", 0, "WARN", ts))

    cost_sum = float(s_costs.loc[~outl_mask, "TotalDirectCost"].sum())
    gp = inv_total - cost_sum
    rows.append(make_check("P5-SQL-13", phase, "post_etl_direct_cost_profit_non_negative", "[SQL-AUDIT CSV EQUIV] Block 13 non-outlier direct cost vs revenue (gross profit sanity >= 0)", "gross_profit >= 0", f"revenue={inv_total:.2f}, non_outlier_cost={cost_sum:.2f}, gp={gp:.2f}", 1 if gp < 0 else 0, ts=ts))

    paid_d = pd.to_datetime(s_inv["PaidDate"], format="mixed", errors="coerce")
    ar_mask = (inv_d <= pd.Timestamp("2025-12-31")) & (s_inv["Status"] != "WrittenOff") & (paid_d.isna() | (paid_d > pd.Timestamp("2025-12-31")))
    ar_cnt = int(ar_mask.sum())
    ar_sum = float(s_inv.loc[ar_mask, "Amount"].sum())
    ar_diff = abs(ar_sum - float(kpis["ARTOTAL"]))
    rows.append(make_check("P5-SQL-14", phase, "post_etl_ar_reconciles_to_summary", "[SQL-AUDIT CSV EQUIV] Block 14 open AR at 2025-12-31 reconciles to summary kpis.ARTOTAL", "abs(diff) <= 0.01 NGN", f"open={ar_cnt}, csv_ar={ar_sum:.2f}, summary_ARTOTAL={kpis['ARTOTAL']:.2f}, diff={ar_diff:.2f}", 1 if ar_diff > 0.01 else 0, ts=ts))

    paid_mask = (s_inv["Status"] == "Paid") & s_inv["PaidDate"].notna()
    dso = float((paid_d[paid_mask] - inv_d[paid_mask]).dt.days.clip(lower=0).mean())
    dso_diff = abs(dso - float(kpis["DSO"]))
    rows.append(make_check("P5-SQL-15", phase, "post_etl_dso_reconciles_to_summary", "[SQL-AUDIT CSV EQUIV] Block 15 average DSO on paid invoices reconciles to summary kpis.DSO", "abs(diff) <= 0.01 days", f"csv_dso={dso:.6f}, summary_DSO={float(kpis['DSO']):.6f}, diff={dso_diff:.6f}", 1 if dso_diff > 0.01 else 0, ts=ts))

    months = pd.to_datetime(s_budget["MonthDate"], format="mixed", errors="coerce")
    n_months = int(months.nunique())
    n_years = int(months.dt.year.nunique())
    rows.append(make_check("P5-SQL-16", phase, "post_etl_budget_coverage_24m", "[SQL-AUDIT CSV EQUIV] Block 16 budget covers 24 distinct months across 2 years (SQL comment: expect 24 / both years)", "24 months and 2 years", f"{n_months} months, {n_years} years", abs(n_months - 24) + abs(n_years - 2), ts=ts))

    # Prior SQL/Python KPI parity artifact (live T-SQL re-run UNVERIFIED without SQL Server)
    parity = base / "outputs" / "validation" / "sql_kpi_parity.csv"
    if parity.exists():
        p = pd.read_csv(parity)
        failed = int((p["Status"].astype(str).str.upper() != "PASS").sum())
        rows.append(make_check("P5-PAR-001", phase, "sql_kpi_parity_artifact", "Prior SQL/Python KPI parity artifact rows all PASS (live T-SQL re-run UNVERIFIED without SQL Server session)", "0 failed in recorded parity CSV", f"failed={failed} total={len(p)}", failed, ts=ts))
    else:
        rows.append(make_check("P5-PAR-001", phase, "sql_kpi_parity_artifact", "SQL/Python KPI parity artifact exists", "present", "missing (check skipped)", 0, "SKIP", ts))
    return rows


def main():
    all_rows = []
    summary_rows = []

    # Phase 1
    phase = "Phase 1"; rows = []; base = ROOT / "phase-1-sql-retail"
    raw = base / "data" / "raw"; clean = base / "outputs" / "cleaned"
    ts = utc_now()
    req = ["Branches.csv", "Categories.csv", "Customers_Raw.csv", "OrderDetails_Raw.csv", "Orders_Raw.csv", "Products.csv"]
    missing = [f for f in req if not (raw / f).exists()]
    rows.append(make_check("P1-DQ-001", phase, "raw_files_packaged", "Required 6 raw CSVs packaged in data/raw", "all present", f"missing={missing}", len(missing), ts=ts))
    sumf = raw / "SHA256SUMS.txt"
    rows.append(make_check("P1-DQ-002", phase, "checksum_file_present", "SHA256SUMS.txt exists for packaged raw data", "present", "present" if sumf.exists() else "missing", 0 if sumf.exists() else 1, ts=ts))
    cust = load_csv(clean / "Customers.csv"); prod = load_csv(clean / "Products.csv"); orders = load_csv(clean / "Orders.csv")
    od = load_csv(clean / "OrderDetails.csv")
    rows.append(check_unique(cust, "CustomerID", phase, "P1-DQ-003", "Customers PK unique"))
    rows.append(check_unique(orders, "OrderID", phase, "P1-DQ-004", "Orders PK unique"))
    rows.append(check_unique(od, "OrderDetailID", phase, "P1-DQ-005", "OrderDetails PK unique"))
    rows.append(check_fk(orders, "CustomerID", cust, "CustomerID", phase, "P1-DQ-006", "orders_customer_fk", "Orders.CustomerID in Customers"))
    rows.append(check_fk(od, "OrderID", orders, "OrderID", phase, "P1-DQ-007", "orderdetails_order_fk", "OrderDetails.OrderID in Orders"))
    rows.append(check_fk(od, "ProductID", prod, "ProductID", phase, "P1-DQ-008", "orderdetails_product_fk", "OrderDetails.ProductID in Products"))
    rows.append(check_dates(orders, ["OrderDate"], phase, "P1-DQ-009", "order_dates_parseable", "OrderDate parseable"))
    rows.append(check_domain(orders, "OrderStatus", ["Completed", "Pending", "Cancelled", "Returned"], phase, "P1-DQ-010", "order_status_domain", "OrderStatus in allowed set"))
    summ = json.loads((base / "outputs" / "summary.json").read_text())
    c = summ["completed"]
    diff = abs(c["gross_revenue"] - c["discounts"] - c["net_revenue"])
    rows.append(make_check("P1-DQ-011", phase, "revenue_reconciliation", "gross - discounts = net revenue", "diff == 0", f"diff={diff:.6f}", 0 if diff < 0.01 else 1, ts=ts))
    write_dq_log(rows, base / "outputs" / "dq_audit_log.csv"); all_rows += rows; summary_rows.append({"phase": phase, **summarize(rows)})

    # Phase 2
    phase = "Phase 2"; rows = []; base = ROOT / "phase-2-excel-hospitality"; data = base / "data"
    bookings = load_csv(data / "Bookings_Raw.csv"); guests = load_csv(data / "Guests_Raw.csv"); rooms = load_csv(data / "Rooms.csv")
    rows.append(check_unique(bookings, "BookingID", phase, "P2-DQ-001", "BookingID unique in raw bookings"))
    rows.append(check_non_null(bookings, ["BookingID", "GuestID", "RoomID", "CheckInDate", "CheckOutDate"], phase, "P2-DQ-002", "booking_required_fields", "Required booking fields non-null"))
    rows.append(check_dates(bookings, ["CheckInDate", "CheckOutDate"], phase, "P2-DQ-003", "booking_dates_parseable", "Booking dates parseable"))
    rows.append(check_fk(bookings, "RoomID", rooms, "RoomID", phase, "P2-DQ-004", "booking_room_fk", "Booking RoomID exists in Rooms"))
    rows.append(check_fk(bookings, "GuestID", guests, "GuestID", phase, "P2-DQ-005", "booking_guest_fk", "Booking GuestID exists in Guests"))
    # note about raw->clean row count
    raw_n = len(bookings)
    rows.append(make_check("P2-DQ-006", phase, "raw_row_count_expected", "Raw bookings include planted issues (raw count = 1015)", "1015", str(raw_n), 0 if raw_n == 1015 else 1, ts=utc_now()))
    write_dq_log(rows, base / "outputs" / "dq_audit_log.csv"); all_rows += rows; summary_rows.append({"phase": phase, **summarize(rows)})

    # Phase 3
    phase = "Phase 3"; rows = []; base = ROOT / "phase-3-powerbi-training"; data = base / "data"
    st = load_csv(data / "DimStudents.csv"); co = load_csv(data / "DimCourses.csv"); ins = load_csv(data / "DimInstructors.csv")
    fe = load_csv(data / "FactEnrollments.csv")
    rows.append(check_unique(st, "StudentID", phase, "P3-DQ-001", "DimStudents PK unique"))
    rows.append(check_unique(co, "CourseID", phase, "P3-DQ-002", "DimCourses PK unique"))
    rows.append(check_unique(ins, "InstructorID", phase, "P3-DQ-003", "DimInstructors PK unique"))
    rows.append(check_unique(fe, "EnrollmentID", phase, "P3-DQ-004", "FactEnrollments PK unique"))
    rows.append(check_fk(fe, "StudentID", st, "StudentID", phase, "P3-DQ-005", "enrollment_student_fk", "Enrollment StudentID exists"))
    rows.append(check_fk(fe, "CourseID", co, "CourseID", phase, "P3-DQ-006", "enrollment_course_fk", "Enrollment CourseID exists"))
    rows.append(check_fk(fe, "InstructorID", ins, "InstructorID", phase, "P3-DQ-007", "enrollment_instructor_fk", "Enrollment InstructorID exists"))
    rows.append(check_non_negative(fe, ["FeePaid"], phase, "P3-DQ-008", "fee_paid_non_negative", "FeePaid non-negative"))
    write_dq_log(rows, base / "outputs" / "dq_audit_log.csv"); all_rows += rows; summary_rows.append({"phase": phase, **summarize(rows)})

    # Phase 4
    phase = "Phase 4"; rows = []; base = ROOT / "phase-4-portfolio"; docs = base / "docs"
    req_docs = ["CASE_STUDY_PHASE1.md", "CASE_STUDY_PHASE2.md", "CASE_STUDY_PHASE3.md", "CV_BULLETS.md", "LINKEDIN_PROFILE.md", "DEMO_SCRIPT.md"]
    missing = [f for f in req_docs if not (docs / f).exists()]
    rows.append(make_check("P4-DQ-001", phase, "presentation_docs_present", "Required presentation docs exist", "all present", f"missing={missing}", len(missing), ts=utc_now()))
    write_dq_log(rows, base / "outputs" / "dq_audit_log.csv"); all_rows += rows; summary_rows.append({"phase": phase, **summarize(rows)})

    # Phase 5
    rows = run_phase_phase5(ROOT / "phase-5-financial-modelling")
    write_dq_log(rows, ROOT / "phase-5-financial-modelling" / "outputs" / "dq_audit_log.csv"); all_rows += rows; summary_rows.append({"phase": "Phase 5", **summarize(rows)})

    # Phases 6-16 accurate schemas
    configs = {
        6: {'name':'Phase 6','folder':'phase-6-real-estate','dims':[('DimDate.csv','DateKey'),('DimLocation.csv','LocationID'),('DimAgent.csv','AgentID'),('DimProperty.csv','PropertyID')],'facts':[('FactListing.csv','ListingID'),('FactSale.csv','SaleID'),('FactExpense.csv','ExpenseID'),('FactTransactionCost.csv','TransactionCostID')],'fks':[('FactListing.csv','PropertyID','DimProperty.csv','PropertyID'),('FactListing.csv','AgentID','DimAgent.csv','AgentID'),('FactSale.csv','ListingID','FactListing.csv','ListingID'),('FactExpense.csv','PropertyID','DimProperty.csv','PropertyID'),('FactTransactionCost.csv','SaleID','FactSale.csv','SaleID'),('DimProperty.csv','LocationID','DimLocation.csv','LocationID')],'nonnull':{'FactListing.csv':['ListingID','PropertyID','AgentID','ListDate'],'FactSale.csv':['SaleID','ListingID','CloseDate']},'nonneg':{'FactListing.csv':['ListPrice','DaysOnMarket'],'FactSale.csv':['SalePrice'],'FactExpense.csv':['Amount'],'FactTransactionCost.csv':['Amount']},'dates':{'FactListing.csv':['ListDate'],'FactSale.csv':['CloseDate','ContractDate'],'FactExpense.csv':['ExpenseDate'],'FactTransactionCost.csv':['CostDate'],'DimAgent.csv':['HireDate']},'domain':[('FactListing.csv','Status',['Sold','Active','Withdrawn'])]},
        7: {'name':'Phase 7','folder':'phase-7-finance','dims':[('DimDate.csv','DateKey'),('DimAccount.csv','AccountID'),('DimDepartment.csv','DepartmentID'),('DimVendor.csv','VendorID'),('DimCustomer.csv','CustomerID')],'facts':[('FactJournalEntry.csv','JournalLineID'),('FactInvoice.csv','InvoiceID'),('FactPayment.csv','PaymentID'),('FactVendorInvoice.csv','VendorInvoiceID'),('FactVendorPayment.csv','VendorPaymentID'),('FactBankTransaction.csv','BankTransactionID'),('FactBudget.csv','BudgetID')],'fks':[('FactJournalEntry.csv','AccountID','DimAccount.csv','AccountID'),('FactJournalEntry.csv','DepartmentID','DimDepartment.csv','DepartmentID'),('FactInvoice.csv','CustomerID','DimCustomer.csv','CustomerID'),('FactPayment.csv','InvoiceID','FactInvoice.csv','InvoiceID'),('FactVendorInvoice.csv','VendorID','DimVendor.csv','VendorID'),('FactVendorPayment.csv','VendorInvoiceID','FactVendorInvoice.csv','VendorInvoiceID'),('FactBudget.csv','AccountID','DimAccount.csv','AccountID')],'nonnull':{'FactJournalEntry.csv':['JournalLineID','DateKey','AccountID'],'FactInvoice.csv':['InvoiceID','CustomerID','InvoiceDate']},'nonneg':{'FactInvoice.csv':['InvoiceAmount','PaidAmount'],'FactPayment.csv':['Amount'],'FactVendorInvoice.csv':['InvoiceAmount','PaidAmount'],'FactVendorPayment.csv':['Amount'],'FactBudget.csv':['BudgetAmount'],'FactJournalEntry.csv':['Debit','Credit']},'dates':{'FactInvoice.csv':['InvoiceDate','DueDate'],'FactPayment.csv':['PaymentDate'],'FactVendorInvoice.csv':['InvoiceDate','DueDate'],'FactVendorPayment.csv':['PaymentDate'],'FactBankTransaction.csv':['TransactionDate'],'FactBudget.csv':['PeriodStart']},'domain':[('FactBankTransaction.csv','Reconciled',['True','False'])]},
        8: {'name':'Phase 8','folder':'phase-8-oil-gas','dims':[('DimDate.csv','DateKey'),('DimField.csv','FieldID'),('DimWell.csv','WellID'),('DimEquipment.csv','EquipmentID')],'facts':[('FactProduction.csv','ProductionID'),('FactDowntime.csv','DowntimeID'),('FactMaintenance.csv','MaintenanceID'),('FactEnergyConsumption.csv','EnergyID')],'fks':[('FactProduction.csv','WellID','DimWell.csv','WellID'),('FactDowntime.csv','WellID','DimWell.csv','WellID'),('FactDowntime.csv','EquipmentID','DimEquipment.csv','EquipmentID'),('FactMaintenance.csv','EquipmentID','DimEquipment.csv','EquipmentID'),('FactEnergyConsumption.csv','FieldID','DimField.csv','FieldID'),('DimWell.csv','FieldID','DimField.csv','FieldID'),('DimEquipment.csv','FieldID','DimField.csv','FieldID')],'nonnull':{'FactProduction.csv':['ProductionID','DateKey','WellID'],'FactDowntime.csv':['DowntimeID','WellID']},'nonneg':{'FactProduction.csv':['OilBbl','GasMcf','WaterBbl','OperatingHours','OpexUsd'],'FactDowntime.csv':['DowntimeHours','ProductionLossBbl','CostImpactUsd'],'FactMaintenance.csv':['TotalCostUsd']},'dates':{'DimDate.csv':['FullDate']},'domain':[]},
        9: {'name':'Phase 9','folder':'phase-9-healthcare','dims':[('DimDate.csv','DateKey'),('DimDepartment.csv','DepartmentID'),('DimDoctor.csv','DoctorID'),('DimMedicine.csv','MedicineID'),('DimPatient.csv','PatientID')],'facts':[('FactAdmissions.csv','AdmissionID'),('FactPharmacyInventory.csv','InventoryID'),('FactTreatment.csv','TreatmentID')],'fks':[('FactAdmissions.csv','PatientID','DimPatient.csv','PatientID'),('FactAdmissions.csv','DoctorID','DimDoctor.csv','DoctorID'),('FactAdmissions.csv','DepartmentID','DimDepartment.csv','DepartmentID'),('FactTreatment.csv','AdmissionID','FactAdmissions.csv','AdmissionID'),('FactPharmacyInventory.csv','MedicineID','DimMedicine.csv','MedicineID'),('FactPharmacyInventory.csv','DepartmentID','DimDepartment.csv','DepartmentID')],'nonnull':{'FactAdmissions.csv':['AdmissionID','PatientID','AdmissionDateKey']},'nonneg':{'FactAdmissions.csv':['WaitingMinutes','LengthOfStayDays','BedDays','TreatmentCostUsd','TotalBillUsd'],'FactTreatment.csv':['TreatmentCostUsd'],'FactPharmacyInventory.csv':['OpeningStock','ReceivedQty','DispensedQty']},'dates':{'DimDate.csv':['FullDate']},'domain':[]},
        10:{'name':'Phase 10','folder':'phase-10-logistics','dims':[('DimDate.csv','DateKey'),('DimWarehouse.csv','WarehouseID'),('DimVehicle.csv','VehicleID'),('DimDriver.csv','DriverID'),('DimRoute.csv','RouteID'),('DimCustomer.csv','CustomerID')],'facts':[('FactDeliveries.csv','DeliveryID'),('FactWarehouseOps.csv','WarehouseOpID')],'fks':[('FactDeliveries.csv','WarehouseID','DimWarehouse.csv','WarehouseID'),('FactDeliveries.csv','VehicleID','DimVehicle.csv','VehicleID'),('FactDeliveries.csv','DriverID','DimDriver.csv','DriverID'),('FactDeliveries.csv','RouteID','DimRoute.csv','RouteID'),('FactDeliveries.csv','CustomerID','DimCustomer.csv','CustomerID'),('FactWarehouseOps.csv','WarehouseID','DimWarehouse.csv','WarehouseID')],'nonnull':{'FactDeliveries.csv':['DeliveryID','ShipDate','PlannedDelivery']},'nonneg':{'FactDeliveries.csv':['DistanceKm','FuelCostUsd','MaintenanceCostUsd','TollCostUsd','RevenueUsd']},'dates':{'FactDeliveries.csv':['ShipDate','PlannedDelivery','ActualDelivery'],'FactWarehouseOps.csv':['Date']},'domain':[('FactDeliveries.csv','OnTime',[0,1])]},
        11:{'name':'Phase 11','folder':'phase-11-telecom','dims':[('DimDate.csv','DateKey'),('DimSubscriber.csv','SubscriberID'),('DimPlan.csv','PlanID'),('DimRegion.csv','RegionID')],'facts':[('FactSubscriberMonthly.csv','SubscriberMonthID'),('FactNetworkDaily.csv','NetworkDayID')],'fks':[('FactSubscriberMonthly.csv','SubscriberID','DimSubscriber.csv','SubscriberID'),('FactSubscriberMonthly.csv','PlanID','DimPlan.csv','PlanID'),('FactSubscriberMonthly.csv','RegionID','DimRegion.csv','RegionID'),('FactNetworkDaily.csv','RegionID','DimRegion.csv','RegionID'),('DimSubscriber.csv','PlanID','DimPlan.csv','PlanID'),('DimSubscriber.csv','RegionID','DimRegion.csv','RegionID')],'nonnull':{'FactSubscriberMonthly.csv':['SubscriberMonthID','SubscriberID','PlanID']},'nonneg':{'FactSubscriberMonthly.csv':['DataUsageGb','VoiceMins','RevenueUsd'],'FactNetworkDaily.csv':['DroppedCalls']},'dates':{'FactSubscriberMonthly.csv':['MonthStart'],'DimSubscriber.csv':['JoinDate']},'domain':[('FactSubscriberMonthly.csv','ChurnFlag',[0,1])]},
        12:{'name':'Phase 12','folder':'phase-12-education','dims':[('DimDate.csv','DateKey'),('DimStudent.csv','StudentID'),('DimClass.csv','ClassID'),('DimSubject.csv','SubjectID'),('DimTeacher.csv','TeacherID')],'facts':[('FactEnrollment.csv','EnrollmentID'),('FactAttendance.csv','AttendanceID'),('FactAssessment.csv','AssessmentID'),('FactFeePayment.csv','FeePaymentID')],'fks':[('FactEnrollment.csv','StudentID','DimStudent.csv','StudentID'),('FactEnrollment.csv','ClassID','DimClass.csv','ClassID'),('FactAttendance.csv','StudentID','DimStudent.csv','StudentID'),('FactAssessment.csv','StudentID','DimStudent.csv','StudentID'),('FactFeePayment.csv','StudentID','DimStudent.csv','StudentID'),('DimClass.csv','SubjectID','DimSubject.csv','SubjectID')],'nonnull':{'FactEnrollment.csv':['EnrollmentID','StudentID','ClassID']},'nonneg':{'FactFeePayment.csv':['FeeAmountUsd','DiscountUsd','AmountDueUsd','AmountPaidUsd'],'FactAssessment.csv':['Score']},'dates':{'DimDate.csv':['FullDate'],'DimStudent.csv':['JoinDate']},'domain':[('FactAttendance.csv','PresentFlag',[0,1])]},
        13:{'name':'Phase 13','folder':'phase-13-agriculture','dims':[('DimDate.csv','DateKey'),('DimFarm.csv','FarmID'),('DimCrop.csv','CropID')],'facts':[('FactProduction.csv','ProductionID'),('FactExpense.csv','ExpenseID'),('FactSale.csv','SaleID')],'fks':[('FactProduction.csv','FarmID','DimFarm.csv','FarmID'),('FactProduction.csv','CropID','DimCrop.csv','CropID'),('FactExpense.csv','FarmID','DimFarm.csv','FarmID'),('FactExpense.csv','ProductionID','FactProduction.csv','ProductionID'),('FactSale.csv','FarmID','DimFarm.csv','FarmID'),('FactSale.csv','ProductionID','FactProduction.csv','ProductionID')],'nonnull':{'FactProduction.csv':['ProductionID','FarmID','CropID']},'nonneg':{'FactProduction.csv':['AreaHa','YieldTonnes'],'FactExpense.csv':['AmountUsd'],'FactSale.csv':['QuantityTonnes','RevenueUsd']},'dates':{'FactProduction.csv':['HarvestDate'],'FactSale.csv':['SaleDate'],'DimDate.csv':['FullDate']},'domain':[]},
        14:{'name':'Phase 14','folder':'phase-14-marketing','dims':[('DimDate.csv','DateKey'),('DimCampaign.csv','CampaignID'),('DimChannel.csv','ChannelID'),('DimCustomer.csv','CustomerID')],'facts':[('FactAdSpend.csv','AdSpendID'),('FactCustomerMonthly.csv','CustMonthID')],'fks':[('FactAdSpend.csv','CampaignID','DimCampaign.csv','CampaignID'),('DimCampaign.csv','ChannelID','DimChannel.csv','ChannelID')],'nonnull':{'FactAdSpend.csv':['AdSpendID','DateKey','CampaignID']},'nonneg':{'FactAdSpend.csv':['SpendUsd','Impressions','Clicks']},'dates':{'DimDate.csv':['FullDate'],'DimCampaign.csv':['StartDate']},'domain':[]},
        15:{'name':'Phase 15','folder':'phase-15-hr','dims':[('DimDate.csv','DateKey'),('DimEmployee.csv','EmployeeID'),('DimDepartment.csv','DepartmentID'),('DimPosition.csv','PositionID')],'facts':[('FactApplication.csv','ApplicationID'),('FactAttendance.csv','AttendanceID'),('FactExit.csv','ExitID'),('FactPayroll.csv','PayrollID'),('FactProductivity.csv','ProductivityID')],'fks':[('FactAttendance.csv','EmployeeID','DimEmployee.csv','EmployeeID'),('FactPayroll.csv','EmployeeID','DimEmployee.csv','EmployeeID'),('FactExit.csv','EmployeeID','DimEmployee.csv','EmployeeID'),('FactProductivity.csv','EmployeeID','DimEmployee.csv','EmployeeID'),('FactApplication.csv','DepartmentID','DimDepartment.csv','DepartmentID'),('DimEmployee.csv','DepartmentID','DimDepartment.csv','DepartmentID')],'nonnull':{'FactPayroll.csv':['PayrollID','EmployeeID','DateKey']},'nonneg':{'FactPayroll.csv':['BasePayUsd','BenefitsUsd','TotalCostUsd'],'FactAttendance.csv':['WorkingDays','PresentDays']},'dates':{'DimEmployee.csv':['HireDate','ExitDate'],'FactExit.csv':['ExitDate'],'FactApplication.csv':['AppliedDate']},'domain':[]},
        16:{'name':'Phase 16','folder':'phase-16-government','dims':[('DimDate.csv','DateKey'),('DimDepartment.csv','DepartmentID'),('DimRegion.csv','RegionID'),('DimRevenueSource.csv','SourceID'),('DimService.csv','ServiceID')],'facts':[('FactBudget.csv','BudgetID'),('FactExpenditure.csv','ExpenditureID'),('FactRevenueCollection.csv','RevenueID'),('FactServiceDelivery.csv','ServiceDeliveryID')],'fks':[('FactBudget.csv','DepartmentID','DimDepartment.csv','DepartmentID'),('FactExpenditure.csv','DepartmentID','DimDepartment.csv','DepartmentID'),('FactExpenditure.csv','RegionID','DimRegion.csv','RegionID'),('FactRevenueCollection.csv','RegionID','DimRegion.csv','RegionID'),('FactRevenueCollection.csv','SourceID','DimRevenueSource.csv','SourceID'),('FactServiceDelivery.csv','ServiceID','DimService.csv','ServiceID')],'nonnull':{'FactBudget.csv':['BudgetID','DepartmentID']},'nonneg':{'FactBudget.csv':['OriginalBudgetUsd','RevisedBudgetUsd'],'FactExpenditure.csv':['AmountUsd'],'FactRevenueCollection.csv':['AssessedUsd','CollectedUsd']},'dates':{'DimDate.csv':['FullDate']},'domain':[]},
    }

    for num, cfg in configs.items():
        phase = cfg["name"]; rows = []; base = ROOT / cfg["folder"]; data = base / "data"; ts = utc_now()
        cache = {}
        def get(fname):
            if fname not in cache:
                cache[fname] = load_csv(data / fname) if (data / fname).exists() else None
            return cache[fname]
        i = 2
        for fname, pk in cfg["dims"]:
            df = get(fname)
            if df is None:
                rows.append(make_check(f"P{num}-DQ-{i:03d}", phase, f"{fname}_missing", f"{fname} presence", "present", "missing (check skipped)", 0, "SKIP", ts=ts))
            else:
                rows.append(check_unique(df, pk, phase, f"P{num}-DQ-{i:03d}", f"{pk} unique in {fname}"))
            i += 1
        for fname, pk in cfg["facts"]:
            df = get(fname)
            if df is None:
                rows.append(make_check(f"P{num}-DQ-{i:03d}", phase, f"{fname}_missing", f"{fname} presence", "present", "missing (check skipped)", 0, "SKIP", ts=ts))
            else:
                rows.append(check_unique(df, pk, phase, f"P{num}-DQ-{i:03d}", f"{pk} unique in {fname}"))
            i += 1
        for child, ck, parent, pk in cfg["fks"]:
            cdf, pdf = get(child), get(parent)
            if cdf is None or pdf is None:
                rows.append(make_check(f"P{num}-DQ-{i:03d}", phase, f"fk_{child}_{ck}", f"{child}.{ck} FK", "0 orphans", "missing table (check skipped)", 0, "SKIP", ts=ts))
            else:
                rows.append(check_fk(cdf, ck, pdf, pk, phase, f"P{num}-DQ-{i:03d}", f"fk_{child.lower()}_{ck.lower()}", f"{child}.{ck} -> {parent}.{pk}"))
            i += 1
        for fname, cols in cfg.get("nonnull", {}).items():
            df = get(fname)
            if df is not None:
                rows.append(check_non_null(df, cols, phase, f"P{num}-DQ-{i:03d}", f"nonnull_{fname.lower()}", f"Required non-null columns in {fname}"))
            i += 1
        for fname, cols in cfg.get("nonneg", {}).items():
            df = get(fname)
            if df is not None:
                rows.append(check_non_negative(df, cols, phase, f"P{num}-DQ-{i:03d}", f"nonneg_{fname.lower()}", f"Non-negative values in {fname}"))
            i += 1
        for fname, cols in cfg.get("dates", {}).items():
            df = get(fname)
            if df is not None:
                rows.append(check_dates(df, cols, phase, f"P{num}-DQ-{i:03d}", f"dates_{fname.lower()}", f"Dates parseable in {fname}"))
            i += 1
        for fname, col, allowed in cfg.get("domain", []):
            df = get(fname)
            if df is not None and col in df.columns:
                rows.append(check_domain(df, col, allowed, phase, f"P{num}-DQ-{i:03d}", f"domain_{col.lower()}", f"{col} domain check"))
            i += 1

        # Cross-check pipeline summary dq_issues and known Phase 7 recon diffs
        sp = base / "outputs" / "summary.json"
        if sp.exists():
            s = json.loads(sp.read_text())
            dq = s.get("dq_issues")
            if dq is None and isinstance(s.get("summary"), dict):
                dq = s["summary"].get("dq_issues")
            if dq is not None:
                rows.append(make_check(f"P{num}-DQ-{i:03d}", phase, "pipeline_dq_issues_zero", "Pipeline summary.dq_issues equals 0 (cross-check)", "0", str(dq), 0 if int(dq) == 0 else int(dq), "PASS" if int(dq) == 0 else "FAIL", ts=ts))
                i += 1
            if num == 7:
                for k in ["ar_recon_diff", "ap_recon_diff"]:
                    v = float(s.get(k, 0))
                    # Reconciliation check between AR/AP subledger and GL is a business-reconciliation metric; report honestly as WARN when non-zero and dq_issues is 0
                    rows.append(make_check(f"P{num}-DQ-{i:03d}", phase, f"{k}_reconciliation", f"{k} (subledger minus GL; summary dq_issues sums Step 45 orphan journal accounts + Step 46 negative amounts only, NOT Step 47/48 GL reconciliation variance)", "0 (or documented definition)", f"{k}={v}", 0 if abs(v) < 0.01 else 1, "WARN" if abs(v) >= 0.01 else "PASS", ts=ts))
                    i += 1

        write_dq_log(rows, base / "outputs" / "dq_audit_log.csv")
        all_rows += rows
        summary_rows.append({"phase": phase, **summarize(rows)})

    out = ROOT / "outputs" / "dq_audit_log_consolidated.csv"
    write_dq_log(all_rows, out)
    lines = [
        "# Consolidated DQ Audit Report",
        "",
        f"Generated: {utc_now()}",
        "",
        "> Scope: real executed checks on committed raw and cleaned CSV datasets and pipeline summary artifacts. No synthetic pass results are inserted. WARN/FAIL entries are reported as observed.",
        "> Raw-source cleaning pipelines (Phases 1, 2, 5) intentionally contain source defects removed by ETL; checks explicitly label `[RAW SOURCE]` vs `[CLEAN LAYER]` where applicable. Curated warehouse audits (Phases 6-16) validate exported star-schema snapshots.",
        "",
        "| Phase | Total | PASS | FAIL | WARN | SKIP |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in summary_rows:
        lines.append(f"| {r['phase']} | {r['total_checks']} | {r['passed']} | {r['failed']} | {r['warn']} | {r['skipped']} |")
    t = len(all_rows)
    agg = summarize(all_rows)
    lines += [
        "",
        f"**Totals:** {t} checks - PASS {agg['passed']}, FAIL {agg['failed']}, WARN {agg['warn']}, SKIP {agg['skipped']}.",
        "",
        "## Non-PASS / Non-Fail Attention Items (WARN/FAIL)",
        "",
    ]
    for r in all_rows:
        if r["status"] in ("WARN", "FAIL"):
            lines.append(f"- `{r['project_phase']}` `{r['check_id']}` ({r['status']}): {r['check_description']} -> {r['actual_result']}")
    lines += [
        "",
        "## Existing SQL Audit Inspection vs Python DQ Execution",
        "",
        "Inspection of `sql/` scripts found real T-SQL validation logic, separate from Python `dq_audit_log.csv` execution:",
        "- **Phase 1:** `sql/04_kpi_and_trends.sql` and `sql/05_advanced_analytics.sql` define 48 analysis/DQ steps; Python equivalents on packaged raw/cleaned CSVs are checks `P1-DQ-*` (11 executed). Prior `sql_python_parity.csv` (48/48 PASS) is a recorded SQL Server artifact; live SQL Server parity re-run is UNVERIFIED in this environment.",
        "- **Phase 5:** `sql/03_post_etl_audit.sql` contains 16 SQL blocks. Rows `P5-SQL-01` to `P5-SQL-16` execute Python equivalents on committed star-schema exports in `powerbi/data/` (table mapping: Clients->DimClients.csv, Contracts->DimContracts.csv, Invoices->FactInvoices.csv, ContractCosts->FactContractCosts.csv, Opex->FactOpex.csv, BudgetRevenue->FactBudget.csv, Market->outputs/results/market_share.csv, Competitors->DimCompetitor.csv). They are labelled `[SQL-AUDIT CSV EQUIV]` and do NOT claim live SQL Server execution. Prior `sql_kpi_parity.csv` (36/36 PASS) is reported via `P5-PAR-001`.",
        "- **Phases 6-16:** `sql/02_advanced_analytics.sql` places DQ and reconciliation queries near the end of the 48 steps (Step 46 data quality in Phase 6; Steps 45-46 DQ + Steps 47-48 AR/AP GL reconciliation in Phase 7; Steps 45-46 or 46-47 DQ + Steps 47-48 audit row-count/KPI reconciliation in Phases 8-9; Steps 46-47 DQ + Step 48 KPI control totals in Phases 10-15; Steps 44-45 DQ + Step 46 revenue/expenditure reconciliation in Phase 16).",
        "- **`dq_issues=0` scope (Phases 6-16):** `summary.json` `dq_issues` sums only the narrow defect queries mapped in each pipeline (for Phase 7, `finance_pipeline.py` line 184 sets `dq_issues = q45 + q46`, i.e. orphan journal account rows + negative/invalid amounts). It does NOT include Step 47/48 subledger-vs-GL variances. That is why Phase 7 can truthfully report `dq_issues=0` while `ar_recon_diff=-1455656.25` (AR subledger 1,984,593.75 vs GL 3,440,250.00) and `ap_recon_diff=-14031102.5` (AP subledger 2,976,937.50 vs GL 17,008,040.00) are non-zero. These variances are surfaced as WARN checks `P7-DQ-*` rather than silently hidden or reclassified as PASS.",
        "",
        "## Data Lifecycle Position (Raw Cleaning vs Curated Warehouse)",
        "",
        "- **Raw-source cleaning pipelines (Phases 1, 2, 5):** committed raw CSVs intentionally contain planted defects (duplicates, negative amounts, mixed case labels, mixed date formats). Non-zero raw anomalies are documented and labelled `[RAW SOURCE]`; clean-layer checks (`[CLEAN LAYER]`) verify post-ETL outputs have 0 residual duplicates/negatives/orphans. WARN on raw layers is expected design evidence, not a failed clean dataset.",
        "- **Curated warehouse post-ETL snapshots (Phases 6-16):** CSVs under `data/Dim*.csv` and `data/Fact*.csv` are exported star-schema tables representing post-ETL warehouse output. Zero-violation assertions here apply to exported snapshot integrity (PK uniqueness, FK referential integrity, non-null, non-negative, date parseability, domain values), not to interactive SQL Server runtime state.",
    ]
    (ROOT / "outputs" / "DQ_CONSOLIDATED_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("phases=", len(summary_rows), "total_checks=", len(all_rows), "summary=", agg)


if __name__ == "__main__":
    main()

