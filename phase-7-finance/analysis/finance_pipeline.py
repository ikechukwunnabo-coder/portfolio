from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; OUT=ROOT/'outputs'; RES=OUT/'results'; CHARTS=OUT/'charts'
for d in (RES,CHARTS): d.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'figure.facecolor':'#FBF8F2','axes.facecolor':'#FBF8F2','axes.edgecolor':'#DDD6C8','axes.labelcolor':'#2B2620','text.color':'#2B2620','xtick.color':'#5A534A','ytick.color':'#5A534A','font.family':'DejaVu Sans','axes.titlesize':12,'axes.titleweight':'bold'})
OCHRE='#B86B3A'; TEAL='#1F6F66'; SLATE='#4C6472'; RED='#B4554A'; GRID='#E7E1D6'

def save(step,name,df):
    path=RES/f'q{step:02d}_{name}.csv'; df.to_csv(path,index=False)
    return {'step':step,'name':name,'file':str(path.relative_to(ROOT)),'rows':int(len(df))}

def m(df, col):
    if col in df.columns: df[col]=pd.to_numeric(df[col], errors='coerce').fillna(0.0)

def load_data():
    d={n:pd.read_csv(DATA/f'{n}.csv') for n in ['DimDate','DimAccount','DimDepartment','DimVendor','DimCustomer','FactJournalEntry','FactInvoice','FactPayment','FactVendorInvoice','FactVendorPayment','FactBankTransaction','FactBudget']}
    for n,c in [('FactJournalEntry','Debit'),('FactJournalEntry','Credit'),('FactInvoice','InvoiceAmount'),('FactInvoice','PaidAmount'),('FactPayment','Amount'),('FactVendorInvoice','InvoiceAmount'),('FactVendorInvoice','PaidAmount'),('FactVendorPayment','Amount'),('FactBankTransaction','Amount'),('FactBudget','BudgetAmount')]: m(d[n],c)
    for n,c in [('DimDate','FullDate'),('FactInvoice','InvoiceDate'),('FactInvoice','DueDate'),('FactPayment','PaymentDate'),('FactVendorInvoice','InvoiceDate'),('FactVendorInvoice','DueDate'),('FactVendorPayment','PaymentDate'),('FactBankTransaction','TransactionDate'),('FactBudget','PeriodStart')]:
        d[n][c]=pd.to_datetime(d[n][c], errors='coerce')
    d['DimDate']['DateKey']=pd.to_numeric(d['DimDate']['DateKey'],errors='coerce').astype('Int64')
    d['FactJournalEntry']['DateKey']=pd.to_numeric(d['FactJournalEntry']['DateKey'],errors='coerce').astype('Int64')
    return d

def monthify(dt): return dt.dt.to_period('M').dt.to_timestamp()

def main():
    d=load_data(); res=[]
    je=d['FactJournalEntry'].merge(d['DimDate'][['DateKey','FullDate','CalendarYear','CalendarMonth']],on='DateKey',how='left')
    je=je.merge(d['DimAccount'][['AccountID','AccountName','AccountType']],on='AccountID',how='left')
    je=je.merge(d['DimDepartment'][['DepartmentID','DepartmentName']],on='DepartmentID',how='left')
    je=je.merge(d['DimCustomer'][['CustomerID','CustomerName','CustomerSegment']],on='CustomerID',how='left')
    je=je.merge(d['DimVendor'][['VendorID','VendorName','VendorCategory']],on='VendorID',how='left')
    je['MonthStart']=monthify(je['FullDate']); je['Signed']=np.where(je['AccountType']=='Revenue', je['Credit']-je['Debit'], np.where(je['AccountType']=='Expense', je['Debit']-je['Credit'], je['Debit']-je['Credit']))
    rev=je[je['AccountType']=='Revenue'].copy(); exp=je[je['AccountType']=='Expense'].copy()
    # 1 monthly revenue
    q1=rev.groupby(['CalendarYear','CalendarMonth','MonthStart'],as_index=False).agg(Revenue=('Signed','sum')); q1['Revenue']=q1['Revenue'].round(2); res.append(save(1,'monthly_revenue',q1))
    # 2 monthly expense
    q2=exp.groupby(['CalendarYear','CalendarMonth','MonthStart'],as_index=False).agg(Expenses=('Signed','sum')); q2['Expenses']=q2['Expenses'].round(2); res.append(save(2,'monthly_expenses',q2))
    # 3 net income
    q3=q1.merge(q2[['CalendarYear','CalendarMonth','Expenses']],on=['CalendarYear','CalendarMonth'],how='outer').fillna(0)
    q3['NetIncome']=(q3['Revenue']-q3['Expenses']).round(2); q3=q3.sort_values(['CalendarYear','CalendarMonth']); res.append(save(3,'monthly_net_income',q3))
    # 4 monthly cash movement
    bt=d['FactBankTransaction'].copy(); bt['MonthStart']=monthify(bt['TransactionDate'])
    q4=bt.groupby('MonthStart',as_index=False).agg(CashIn=('Amount',lambda s:s[s>0].sum()),CashOut=('Amount',lambda s:(-s[s<0]).sum()),NetCash=('Amount','sum'))
    for c in ['CashIn','CashOut','NetCash']: q4[c]=q4[c].round(2)
    q4=q4.sort_values('MonthStart'); res.append(save(4,'monthly_cash_movement',q4))
    # 5 revenue by department
    q5=rev.groupby('DepartmentName',as_index=False).agg(Revenue=('Signed','sum')).sort_values('Revenue',ascending=False); q5['Revenue']=q5['Revenue'].round(2); res.append(save(5,'revenue_by_department',q5))
    # 6 expense by department
    q6=exp.groupby('DepartmentName',as_index=False).agg(Expenses=('Signed','sum')).sort_values('Expenses',ascending=False); q6['Expenses']=q6['Expenses'].round(2); res.append(save(6,'expense_by_department',q6))
    # 7 net income by department
    q7=q5.merge(q6,on='DepartmentName',how='outer').fillna(0); q7['NetIncome']=(q7['Revenue']-q7['Expenses']).round(2); q7['MarginPct']=np.where(q7['Revenue']==0,0,(q7['NetIncome']/q7['Revenue']*100)).round(2); q7=q7.sort_values('NetIncome',ascending=False); res.append(save(7,'net_income_by_department',q7))
    # 8 revenue by account
    q8=rev.groupby(['AccountName','AccountType'],as_index=False).agg(Revenue=('Signed','sum')).sort_values('Revenue',ascending=False); q8['Revenue']=q8['Revenue'].round(2); res.append(save(8,'revenue_by_account',q8[['AccountName','Revenue']]))
    # 9 expense by account
    q9=exp.groupby(['AccountName'],as_index=False).agg(Expenses=('Signed','sum')).sort_values('Expenses',ascending=False); q9['Expenses']=q9['Expenses'].round(2); res.append(save(9,'expense_by_account',q9))
    # 10 AR aging
    inv=d['FactInvoice'].copy(); asof=inv['DueDate'].max(); inv['Outstanding']=inv['InvoiceAmount']-inv['PaidAmount']; inv=inv[inv['Outstanding']>0]
    inv['DaysPast']= (asof - inv['DueDate']).dt.days
    bins=[-999999,0,30,60,90,999999]; labels=['Current','1-30','31-60','61-90','90+']
    inv['AgingBucket']=pd.cut(inv['DaysPast'],bins=bins,labels=labels)
    q10=inv.groupby('AgingBucket',observed=True).agg(InvoiceCount=('InvoiceID','count'),Outstanding=('Outstanding','sum')).reset_index(); q10['Outstanding']=q10['Outstanding'].round(2); res.append(save(10,'ar_aging',q10))
    # 11 top customers outstanding
    ar=inv.merge(d['DimCustomer'][['CustomerID','CustomerName','CustomerSegment']],on='CustomerID',how='left')
    q11=ar.groupby(['CustomerName','CustomerSegment'],as_index=False).agg(Outstanding=('Outstanding','sum'),OpenInvoices=('InvoiceID','count')).sort_values('Outstanding',ascending=False).head(15); q11['Outstanding']=q11['Outstanding'].round(2); res.append(save(11,'top_customers_outstanding',q11))
    # 12 AP aging
    vinv=d['FactVendorInvoice'].copy(); asof2=vinv['DueDate'].max(); vinv['Outstanding']=vinv['InvoiceAmount']-vinv['PaidAmount']; ap=vinv[vinv['Outstanding']>0].copy(); ap['DaysPast']=(asof2-ap['DueDate']).dt.days
    ap['AgingBucket']=pd.cut(ap['DaysPast'],bins=bins,labels=labels)
    q12=ap.groupby('AgingBucket',observed=True).agg(InvoiceCount=('VendorInvoiceID','count'),Outstanding=('Outstanding','sum')).reset_index(); q12['Outstanding']=q12['Outstanding'].round(2); res.append(save(12,'ap_aging',q12))
    # 13 top vendors outstanding
    ap2=ap.merge(d['DimVendor'][['VendorID','VendorName','VendorCategory']],on='VendorID',how='left')
    q13=ap2.groupby(['VendorName','VendorCategory'],as_index=False).agg(Outstanding=('Outstanding','sum'),OpenInvoices=('VendorInvoiceID','count')).sort_values('Outstanding',ascending=False).head(15); q13['Outstanding']=q13['Outstanding'].round(2); res.append(save(13,'top_vendors_outstanding',q13))
    # 14 collection rate by segment
    ar0=d['FactInvoice'].merge(d['DimCustomer'][['CustomerID','CustomerSegment']],on='CustomerID',how='left')
    q14=ar0.groupby('CustomerSegment',as_index=False).agg(Invoiced=('InvoiceAmount','sum'),Collected=('PaidAmount','sum')); q14['CollectionRatePct']=np.where(q14['Invoiced']==0,0,q14['Collected']/q14['Invoiced']*100).round(2); q14[['Invoiced','Collected']]=q14[['Invoiced','Collected']].round(2); res.append(save(14,'collection_rate_by_segment',q14))
    # 15 vendor payment rate
    ap0=d['FactVendorInvoice'].merge(d['DimVendor'][['VendorID','VendorCategory']],on='VendorID',how='left')
    q15=ap0.groupby('VendorCategory',as_index=False).agg(Invoiced=('InvoiceAmount','sum'),Paid=('PaidAmount','sum')); q15['PaymentRatePct']=np.where(q15['Invoiced']==0,0,q15['Paid']/q15['Invoiced']*100).round(2); q15[['Invoiced','Paid']]=q15[['Invoiced','Paid']].round(2); res.append(save(15,'vendor_payment_rate',q15))
    # budget actual prep
    bud=d['FactBudget'].merge(d['DimAccount'][['AccountID','AccountName','AccountType']],on='AccountID',how='left').merge(d['DimDepartment'][['DepartmentID','DepartmentName']],on='DepartmentID',how='left')
    exp['PeriodStart']=exp['MonthStart']
    actual=exp.groupby(['AccountID','DepartmentID','PeriodStart'],as_index=False).agg(Actual=('Signed','sum'))
    b=bud.merge(actual,on=['AccountID','DepartmentID','PeriodStart'],how='left'); b['Actual']=b['Actual'].fillna(0)
    # 16 budget vs actual by account
    q16=b[b['AccountType']=='Expense'].groupby('AccountName',as_index=False).agg(Budget=('BudgetAmount','sum'),Actual=('Actual','sum')); q16['Variance']=(q16['Actual']-q16['Budget']).round(2); q16['VariancePct']=np.where(q16['Budget']==0,0,(q16['Variance']/q16['Budget']*100)).round(2); q16[['Budget','Actual']]=q16[['Budget','Actual']].round(2); q16=q16.sort_values('Variance',ascending=False); res.append(save(16,'budget_vs_actual_account',q16))
    # 17 by department
    q17=b[b['AccountType']=='Expense'].groupby('DepartmentName',as_index=False).agg(Budget=('BudgetAmount','sum'),Actual=('Actual','sum')); q17['Variance']=(q17['Actual']-q17['Budget']).round(2); q17[['Budget','Actual']]=q17[['Budget','Actual']].round(2); q17=q17.sort_values('Variance',ascending=False); res.append(save(17,'budget_vs_actual_department',q17))
    # 18 monthly budget vs actual
    q18=b[b['AccountType']=='Expense'].groupby('PeriodStart',as_index=False).agg(Budget=('BudgetAmount','sum'),Actual=('Actual','sum')); q18[['Budget','Actual']]=q18[['Budget','Actual']].round(2); q18=q18.sort_values('PeriodStart'); res.append(save(18,'monthly_budget_vs_actual',q18))
    # 19 bank reconciliation status
    q19=bt.copy(); q19['Status']=np.where(q19['Reconciled']==1,'Reconciled','Unreconciled')
    q19=q19.groupby('Status',as_index=False).agg(TxnCount=('BankTransactionID','count'),Inflows=('Amount',lambda s:s[s>0].sum()),Outflows=('Amount',lambda s:(-s[s<0]).sum()),NetAmount=('Amount','sum'))
    for c in ['Inflows','Outflows','NetAmount']: q19[c]=q19[c].round(2)
    res.append(save(19,'bank_recon_status',q19))
    # 20 unreconciled top 20
    q20=bt[bt['Reconciled']==0][['BankTransactionID','TransactionDate','TransactionType','Description','Amount']].copy(); q20['AbsAmount']=q20['Amount'].abs(); q20=q20.sort_values('AbsAmount',ascending=False).head(20).drop(columns=['AbsAmount']); res.append(save(20,'unreconciled_top20',q20))
    # 21 cash by transaction type
    q21=bt.groupby('TransactionType',as_index=False).agg(TxnCount=('BankTransactionID','count'),Inflows=('Amount',lambda s:s[s>0].sum()),Outflows=('Amount',lambda s:(-s[s<0]).sum()),NetAmount=('Amount','sum')); 
    for c in ['Inflows','Outflows','NetAmount']: q21[c]=q21[c].round(2)
    q21=q21.sort_values('NetAmount',ascending=False); res.append(save(21,'cash_by_transaction_type',q21))
    # 22 monthly reconciled vs unreconciled
    q22=bt.copy(); q22['Yr']=q22['TransactionDate'].dt.year; q22['Mo']=q22['TransactionDate'].dt.month
    q22=q22.groupby(['Yr','Mo'],as_index=False).agg(ReconciledCount=('Reconciled',lambda s:(s==1).sum()),UnreconciledCount=('Reconciled',lambda s:(s==0).sum())).sort_values(['Yr','Mo']); res.append(save(22,'monthly_recon_counts',q22))
    # 23 revenue by customer segment
    q23=rev.groupby('CustomerSegment',as_index=False).agg(Revenue=('Signed','sum')).sort_values('Revenue',ascending=False); q23['Revenue']=q23['Revenue'].round(2); res.append(save(23,'revenue_by_customer_segment',q23))
    # 24 expense by vendor category
    q24=exp.groupby('VendorCategory',as_index=False).agg(Expenses=('Signed','sum')).sort_values('Expenses',ascending=False); q24['Expenses']=q24['Expenses'].round(2); res.append(save(24,'expense_by_vendor_category',q24))
    # 25 quarterly pnl
    q25=q3.copy(); q25['Qtr']=((q25['CalendarMonth']-1)//3+1); q25=q25.groupby(['CalendarYear','Qtr'],as_index=False).agg(Revenue=('Revenue','sum'),Expenses=('Expenses','sum'),NetIncome=('NetIncome','sum')); res.append(save(25,'quarterly_pnl',q25))
    # 26 running cash balance (sampled monthly for display) but keep full in csv? big; save monthly end points plus full
    q26=bt.sort_values(['TransactionDate','BankTransactionID'])[['TransactionDate','BankTransactionID','Amount']].copy(); q26['RunningBalance']=q26['Amount'].cumsum().round(2); res.append(save(26,'running_cash_balance',q26))
    # 27 month end cash balance
    q27=q26.copy(); q27['MonthStart']=monthify(q27['TransactionDate']); q27=q27.sort_values(['TransactionDate','BankTransactionID']).groupby('MonthStart',as_index=False).tail(1)[['MonthStart','RunningBalance']]; res.append(save(27,'month_end_cash_balance',q27))
    # 28 top expense months
    q28=exp.groupby(['CalendarYear','CalendarMonth'],as_index=False).agg(Expenses=('Signed','sum')).sort_values('Expenses',ascending=False).head(10); q28['Expenses']=q28['Expenses'].round(2); res.append(save(28,'top_expense_months',q28))
    # 29 top revenue customers
    q29=rev.groupby('CustomerName',as_index=False).agg(Revenue=('Signed','sum')).sort_values('Revenue',ascending=False).head(10); q29['Revenue']=q29['Revenue'].round(2); res.append(save(29,'top_revenue_customers',q29))
    # 30 top expense vendors
    q30=exp.groupby('VendorName',as_index=False).agg(Expenses=('Signed','sum')).sort_values('Expenses',ascending=False).head(10); q30['Expenses']=q30['Expenses'].round(2); res.append(save(30,'top_expense_vendors',q30))
    # 31 AR distribution (same as 10)
    res.append(save(31,'ar_days_past_due',q10.copy()))
    # 32 AP distribution
    res.append(save(32,'ap_days_past_due',q12.copy()))
    # 33 AR status mix
    q33=d['FactInvoice'].groupby('Status',as_index=False).agg(InvoiceCount=('InvoiceID','count'),Amount=('InvoiceAmount','sum')).sort_values('Amount',ascending=False); q33['Amount']=q33['Amount'].round(2); res.append(save(33,'ar_status_mix',q33))
    # 34 AP status mix
    q34=d['FactVendorInvoice'].groupby('Status',as_index=False).agg(InvoiceCount=('VendorInvoiceID','count'),Amount=('InvoiceAmount','sum')).sort_values('Amount',ascending=False); q34['Amount']=q34['Amount'].round(2); res.append(save(34,'ap_status_mix',q34))
    # 35 customer payment method
    q35=d['FactPayment'].groupby('PaymentMethod',as_index=False).agg(Payments=('PaymentID','count'),Amount=('Amount','sum')).sort_values('Amount',ascending=False); q35['Amount']=q35['Amount'].round(2); res.append(save(35,'customer_payment_methods',q35))
    # 36 vendor payment method
    q36=d['FactVendorPayment'].groupby('PaymentMethod',as_index=False).agg(Payments=('VendorPaymentID','count'),Amount=('Amount','sum')).sort_values('Amount',ascending=False); q36['Amount']=q36['Amount'].round(2); res.append(save(36,'vendor_payment_methods',q36))
    # 37 expense ratio by department
    q37=q7[['DepartmentName','Revenue','Expenses']].copy(); q37['ExpenseRatioPct']=np.where(q37['Revenue']==0,0,(q37['Expenses']/q37['Revenue']*100)).round(2); q37=q37.sort_values('ExpenseRatioPct',ascending=False); res.append(save(37,'expense_ratio_by_department',q37))
    # 38 monthly operating margin
    q38=q3[['CalendarYear','CalendarMonth','Revenue','NetIncome']].copy(); q38['MarginPct']=np.where(q38['Revenue']==0,0,(q38['NetIncome']/q38['Revenue']*100)).round(2); res.append(save(38,'monthly_operating_margin',q38))
    # 39 budget variance hotspots
    q39=b[b['AccountType']=='Expense'].copy(); q39['OverBudget']=(q39['Actual']-q39['BudgetAmount']).round(2); q39=q39[['AccountName','DepartmentName','PeriodStart','BudgetAmount','Actual','OverBudget']].sort_values('OverBudget',ascending=False).head(15); q39=q39.rename(columns={'BudgetAmount':'Budget'}); q39[['Budget','Actual']]=q39[['Budget','Actual']].round(2); res.append(save(39,'budget_variance_hotspots',q39))
    # 40 customer concentration
    q40=q29.copy(); total=q40['Revenue'].sum(); q40['SharePct']=(q40['Revenue']/total*100).round(2) if total else 0; res.append(save(40,'customer_concentration',q40))
    # 41 vendor concentration
    q41=q30.copy(); total=q41['Expenses'].sum(); q41['SharePct']=(q41['Expenses']/total*100).round(2) if total else 0; res.append(save(41,'vendor_concentration',q41))
    # 42 unreconciled amount by month
    q42=bt.copy(); q42['Yr']=q42['TransactionDate'].dt.year; q42['Mo']=q42['TransactionDate'].dt.month
    q42u=q42[q42['Reconciled']==0].groupby(['Yr','Mo'],as_index=False).agg(UnreconciledNet=('Amount','sum'),UnreconciledCount=('BankTransactionID','count'))
    q42u['UnreconciledNet']=q42u['UnreconciledNet'].round(2); res.append(save(42,'unreconciled_by_month',q42u))
    # 43 P&L summary
    revenue_total=rev['Signed'].sum(); expense_total=exp['Signed'].sum(); net= revenue_total-expense_total
    q43=pd.DataFrame([{'Revenue':round(revenue_total,2),'Expenses':round(expense_total,2),'NetIncome':round(net,2),'MarginPct':round((net/revenue_total*100) if revenue_total else 0,2)}]); res.append(save(43,'pnl_summary',q43))
    # 44 balance by account type
    q44=je.groupby('AccountType',as_index=False).agg(Debits=('Debit','sum'),Credits=('Credit','sum')); q44['NetDebit']=(q44['Debits']-q44['Credits']).round(2); q44[['Debits','Credits']]=q44[['Debits','Credits']].round(2); res.append(save(44,'balance_by_account_type',q44))
    # 45 dq orphan accounts
    q45=pd.DataFrame([{'OrphanJournalAccountRows':int(je['AccountType'].isna().sum())}]); res.append(save(45,'dq_orphan_accounts',q45))
    # 46 dq negative/invalid
    q46=pd.DataFrame([{'BadARInvoices':int(((d['FactInvoice']['InvoiceAmount']<0)|(d['FactInvoice']['PaidAmount']<0)).sum()),'BadAPInvoices':int(((d['FactVendorInvoice']['InvoiceAmount']<0)|(d['FactVendorInvoice']['PaidAmount']<0)).sum()),'BadPayments':int((d['FactPayment']['Amount']<0).sum()),'BadVendorPayments':int((d['FactVendorPayment']['Amount']<0).sum())}]); res.append(save(46,'dq_invalid_amounts',q46))
    # 47 AR recon
    ar_sub=(d['FactInvoice']['InvoiceAmount']-d['FactInvoice']['PaidAmount']).sum(); ar_gl=je[je['AccountName']=='Accounts Receivable']
    ar_gl_bal=(ar_gl['Debit']-ar_gl['Credit']).sum()
    q47=pd.DataFrame([{'AR_Subledger_Outstanding':round(ar_sub,2),'AR_GL_Balance':round(ar_gl_bal,2),'Difference':round(ar_sub-ar_gl_bal,2)}]); res.append(save(47,'ar_reconciliation',q47))
    # 48 AP recon
    ap_sub=(d['FactVendorInvoice']['InvoiceAmount']-d['FactVendorInvoice']['PaidAmount']).sum(); ap_gl=je[je['AccountName']=='Accounts Payable']
    ap_gl_bal=(ap_gl['Credit']-ap_gl['Debit']).sum() # liability
    q48=pd.DataFrame([{'AP_Subledger_Outstanding':round(ap_sub,2),'AP_GL_Balance':round(ap_gl_bal,2),'Difference':round(ap_sub-ap_gl_bal,2)}]); res.append(save(48,'ap_reconciliation',q48))

    # charts
    def sfig(name): p=CHARTS/name; plt.tight_layout(); plt.savefig(p,dpi=160); plt.close(); return str(p.relative_to(ROOT))
    fig,ax=plt.subplots(figsize=(10,4.2)); ax.plot(q3['MonthStart'],q3['Revenue'],color=OCHRE,label='Revenue',linewidth=2); ax.plot(q3['MonthStart'],q3['Expenses'],color=SLATE,label='Expenses',linewidth=2); ax.plot(q3['MonthStart'],q3['NetIncome'],color=TEAL,label='Net income',linewidth=2); ax.legend(frameon=False); ax.grid(axis='y',color=GRID); ax.set_title('Monthly revenue, expenses, net income'); plt.xticks(rotation=45,ha='right'); c1=sfig('monthly_pnl.png')
    fig,ax=plt.subplots(figsize=(10,4.2)); ax.bar(q4['MonthStart'],q4['CashIn'],color=TEAL,label='Cash in'); ax.bar(q4['MonthStart'],-q4['CashOut'],color=OCHRE,label='Cash out'); ax.plot(q4['MonthStart'],q4['NetCash'],color=SLATE,label='Net cash',linewidth=2); ax.legend(frameon=False); ax.grid(axis='y',color=GRID); ax.set_title('Monthly cash movement'); plt.xticks(rotation=45,ha='right'); c2=sfig('cash_movement.png')
    fig,ax=plt.subplots(figsize=(10,4.2)); ax.plot(q27['MonthStart'],q27['RunningBalance'],color=TEAL,linewidth=2); ax.grid(axis='y',color=GRID); ax.set_title('Month-end cash balance'); plt.xticks(rotation=45,ha='right'); c3=sfig('cash_balance.png')
    fig,ax=plt.subplots(figsize=(8.5,4)); ax.bar(q7['DepartmentName'],q7['NetIncome'],color=OCHRE); ax.grid(axis='y',color=GRID); ax.set_title('Net income by department'); plt.xticks(rotation=20,ha='right'); c4=sfig('dept_net_income.png')
    fig,ax=plt.subplots(figsize=(8.5,4)); ax.bar(q10['AgingBucket'].astype(str),q10['Outstanding'],color=RED); ax.grid(axis='y',color=GRID); ax.set_title('AR aging outstanding'); c5=sfig('ar_aging.png')
    fig,ax=plt.subplots(figsize=(8.5,4)); ax.bar(q12['AgingBucket'].astype(str),q12['Outstanding'],color=SLATE); ax.grid(axis='y',color=GRID); ax.set_title('AP aging outstanding'); c6=sfig('ap_aging.png')

    summary={'revenue':round(revenue_total,2),'expenses':round(expense_total,2),'net_income':round(net,2),'margin_pct':round((net/revenue_total*100) if revenue_total else 0,2),
        'cash_in':round(float(bt[bt['Amount']>0]['Amount'].sum()),2),'cash_out':round(float((-bt[bt['Amount']<0]['Amount']).sum()),2),'net_cash':round(float(bt['Amount'].sum()),2),
        'ar_outstanding':round(ar_sub,2),'ap_outstanding':round(ap_sub,2),'ar_overdue_count':int(len(inv[inv['DaysPast']>0])),'ap_overdue_count':int(len(ap[ap['DaysPast']>0])),
        'dq_issues':int(q45.iloc[0,0]+q46.iloc[0].sum()),'ar_recon_diff':round(ar_sub-ar_gl_bal,2),'ap_recon_diff':round(ap_sub-ap_gl_bal,2),
        'tables':{k:int(len(v)) for k,v in d.items()},
        'results_index':{str(r['step']):r['name'] for r in res}, 'results':res,
        'chart_monthly_pnl':c1,'chart_cash_movement':c2,'chart_cash_balance':c3,'chart_dept_net_income':c4,'chart_ar_aging':c5,'chart_ap_aging':c6}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2,default=str),encoding='utf-8')
    print('rows',len(res),'revenue',summary['revenue'],'net',summary['net_income'],'dq',summary['dq_issues'])

if __name__=='__main__': main()
