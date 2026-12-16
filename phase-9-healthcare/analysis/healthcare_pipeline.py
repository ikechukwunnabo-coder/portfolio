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
def m(df,col):
    if col in df.columns: df[col]=pd.to_numeric(df[col],errors='coerce').fillna(0.0)
def monthify(dt): return dt.dt.to_period('M').dt.to_timestamp()

def main():
    names=['DimDate','DimDepartment','DimDoctor','DimPatient','DimMedicine','FactAdmissions','FactTreatment','FactPharmacyInventory']
    d={n:pd.read_csv(DATA/f'{n}.csv') for n in names}
    d['DimDate']['FullDate']=pd.to_datetime(d['DimDate']['FullDate'],errors='coerce')
    for col in ['WaitingMinutes','LengthOfStayDays','BedDays','TreatmentCostUsd','TotalBillUsd','Readmitted30d']:
        m(d['FactAdmissions'],col)
    m(d['FactTreatment'],'TreatmentCostUsd')
    for col in ['OpeningStock','ReceivedQty','DispensedQty','ClosingStock','StockoutFlag']:
        m(d['FactPharmacyInventory'],col)
    m(d['DimMedicine'],'UnitCostUsd')
    for col in ['DateKey']:
        for n in ['DimDate','FactAdmissions','FactTreatment','FactPharmacyInventory']:
            if col in d[n].columns: d[n][col]=pd.to_numeric(d[n][col],errors='coerce')
    d['FactAdmissions']['AdmissionDateKey']=pd.to_numeric(d['FactAdmissions']['AdmissionDateKey'],errors='coerce')
    d['FactAdmissions']['DischargeDateKey']=pd.to_numeric(d['FactAdmissions']['DischargeDateKey'],errors='coerce')
    d['FactTreatment']['TreatmentDateKey']=pd.to_numeric(d['FactTreatment']['TreatmentDateKey'],errors='coerce')
    d['FactPharmacyInventory']['SnapshotDateKey']=pd.to_numeric(d['FactPharmacyInventory']['SnapshotDateKey'],errors='coerce')

    adm=d['FactAdmissions'].merge(d['DimDate'].rename(columns={'DateKey':'AdmissionDateKey','FullDate':'AdmissionDate','Year':'Year','Month':'Month'}),on='AdmissionDateKey',how='left').merge(d['DimDepartment'],on='DepartmentID',how='left').merge(d['DimDoctor'],on='DoctorID',how='left',suffixes=('','_Doc')).merge(d['DimPatient'],on='PatientID',how='left')
    adm['MonthStart']=monthify(adm['AdmissionDate'])
    tr=d['FactTreatment'].merge(d['DimDate'].rename(columns={'DateKey':'TreatmentDateKey','FullDate':'TreatmentDate','Year':'Year','Month':'Month'}),on='TreatmentDateKey',how='left')
    tr['MonthStart']=monthify(tr['TreatmentDate'])
    inv=d['FactPharmacyInventory'].merge(d['DimDate'].rename(columns={'DateKey':'SnapshotDateKey','FullDate':'SnapshotDate','Year':'Year','Month':'Month'}),on='SnapshotDateKey',how='left').merge(d['DimMedicine'],on='MedicineID',how='left').merge(d['DimDepartment'],on='DepartmentID',how='left')
    inv['MonthStart']=monthify(inv['SnapshotDate'])

    res=[]
    q1=adm.groupby(['Year','Month','MonthStart'],as_index=False).size().rename(columns={'size':'Admissions'}).sort_values(['Year','Month']); res.append(save(1,'monthly_admissions',q1))
    q2=adm.groupby(['Year','Month','MonthStart','AdmissionType'],as_index=False).size().rename(columns={'size':'Admissions'}).sort_values(['Year','Month','AdmissionType']); res.append(save(2,'monthly_admissions_by_type',q2))
    q3=adm.groupby(['Year','Month','MonthStart'],as_index=False).agg(AvgWaitMinutes=('WaitingMinutes','mean'),AvgLOS=('LengthOfStayDays','mean')).sort_values(['Year','Month']); q3['AvgWaitMinutes']=q3['AvgWaitMinutes'].round(2); q3['AvgLOS']=q3['AvgLOS'].round(2); res.append(save(3,'monthly_wait_los',q3))
    q4=adm.groupby(['Year','Month','MonthStart'],as_index=False).agg(TreatmentCostUsd=('TreatmentCostUsd','sum'),TotalBillUsd=('TotalBillUsd','sum')).sort_values(['Year','Month']).round(2); res.append(save(4,'monthly_cost_bill',q4))
    q5=adm.groupby(['Year','Month','MonthStart'],as_index=False).agg(BedDays=('BedDays','sum')).sort_values(['Year','Month']); res.append(save(5,'monthly_bed_days',q5))
    q6=adm.groupby('DepartmentName',as_index=False).agg(Admissions=('AdmissionID','count'),AvgWaitMinutes=('WaitingMinutes','mean'),TotalBillUsd=('TotalBillUsd','sum')).sort_values('Admissions',ascending=False); q6['AvgWaitMinutes']=q6['AvgWaitMinutes'].round(2); q6['TotalBillUsd']=q6['TotalBillUsd'].round(2); res.append(save(6,'admissions_by_department',q6))
    dep=adm.groupby(['DepartmentID','DepartmentName','Year','Month'],as_index=False).agg(BedDays=('BedDays','sum'))
    dep=dep.merge(d['DimDepartment'][['DepartmentID','BedCapacity']],on='DepartmentID',how='left')
    dep['DaysInMonth']=pd.to_datetime(dep[['Year','Month']].assign(DAY=1)).dt.days_in_month
    dep['BedUtilizationPct']=(dep['BedDays']*100/(dep['BedCapacity']*dep['DaysInMonth'])).round(2)
    q7=dep[['DepartmentName','Year','Month','BedUtilizationPct']].sort_values(['DepartmentName','Year','Month']); res.append(save(7,'bed_utilization_by_dept_month',q7))
    q8=adm.groupby('TriageLevel',as_index=False).agg(Admissions=('AdmissionID','count'),AvgWaitMinutes=('WaitingMinutes','mean'),MaxWaitMinutes=('WaitingMinutes','max')).sort_values('AvgWaitMinutes',ascending=False); q8['AvgWaitMinutes']=q8['AvgWaitMinutes'].round(2); res.append(save(8,'wait_by_triage',q8))
    q9=adm.groupby('AdmissionType',as_index=False).agg(Admissions=('AdmissionID','count'),AvgWaitMinutes=('WaitingMinutes','mean'),AvgLOS=('LengthOfStayDays','mean')).sort_values('AvgWaitMinutes',ascending=False); q9['AvgWaitMinutes']=q9['AvgWaitMinutes'].round(2); q9['AvgLOS']=q9['AvgLOS'].round(2); res.append(save(9,'wait_by_admission_type',q9))
    q10=adm.groupby(['DoctorName','DepartmentName'],as_index=False).agg(Admissions=('AdmissionID','count'),AvgWaitMinutes=('WaitingMinutes','mean')).sort_values('Admissions',ascending=False).head(10); q10['AvgWaitMinutes']=q10['AvgWaitMinutes'].round(2); res.append(save(10,'top_doctors_admissions',q10))
    q11=adm.groupby('Outcome',as_index=False).size().rename(columns={'size':'Admissions'}); q11['SharePct']=(q11['Admissions']/q11['Admissions'].sum()*100).round(2); q11=q11.sort_values('Admissions',ascending=False); res.append(save(11,'outcomes_distribution',q11))
    q12=adm.groupby('DepartmentName',as_index=False).agg(Admissions=('AdmissionID','count'),Readmissions30d=('Readmitted30d','sum')); q12['ReadmissionRatePct']=(q12['Readmissions30d']/q12['Admissions']*100).round(2); q12=q12.sort_values('ReadmissionRatePct',ascending=False); res.append(save(12,'readmission_by_department',q12))
    q13=adm.groupby('DepartmentName',as_index=False).agg(AvgTreatmentCostUsd=('TreatmentCostUsd','mean'),TotalTreatmentCostUsd=('TreatmentCostUsd','sum')).sort_values('TotalTreatmentCostUsd',ascending=False); q13['AvgTreatmentCostUsd']=q13['AvgTreatmentCostUsd'].round(2); q13['TotalTreatmentCostUsd']=q13['TotalTreatmentCostUsd'].round(2); res.append(save(13,'treatment_cost_by_department',q13))
    q14=tr.merge(d['FactTreatment'][['TreatmentID','TreatmentType','TreatmentCostUsd']],on='TreatmentID',how='left',suffixes=('','_x'))
    # simpler: use original
    q14=d['FactTreatment'].groupby('TreatmentType',as_index=False).agg(TreatmentCount=('TreatmentID','count'),TotalCostUsd=('TreatmentCostUsd','sum'),AvgCostUsd=('TreatmentCostUsd','mean')).sort_values('TotalCostUsd',ascending=False); q14['TotalCostUsd']=q14['TotalCostUsd'].round(2); q14['AvgCostUsd']=q14['AvgCostUsd'].round(2); res.append(save(14,'treatment_type_mix',q14))
    q15=tr.groupby(['Year','Month','MonthStart'],as_index=False).agg(TreatmentCostUsd=('TreatmentCostUsd','sum')).sort_values(['Year','Month']); q15['TreatmentCostUsd']=q15['TreatmentCostUsd'].round(2); res.append(save(15,'monthly_treatment_cost',q15))
    bins=[0,2,5,10,999]; labels=['1-2 days','3-5 days','6-10 days','11+ days']
    adm['LOSBucket']=pd.cut(adm['LengthOfStayDays'],bins=bins,labels=labels)
    q16=adm.groupby('LOSBucket',as_index=False,observed=False).size().rename(columns={'size':'Admissions'}).sort_values('Admissions',ascending=False); res.append(save(16,'los_distribution',q16))
    q17=adm.copy(); q17['Within60']= (q17['WaitingMinutes']<=60).astype(int); q17=q17.groupby(['Year','Month','MonthStart'],as_index=False).agg(Within60Min=('Within60','sum'),Admissions=('AdmissionID','count')).sort_values(['Year','Month']); q17['PctWithin60Min']=(q17['Within60Min']/q17['Admissions']*100).round(2); res.append(save(17,'wait_sla_60min',q17))
    q18=adm.groupby('InsuranceType',as_index=False).agg(Admissions=('AdmissionID','count'),TotalBillUsd=('TotalBillUsd','sum'),AvgBillUsd=('TotalBillUsd','mean')).sort_values('Admissions',ascending=False); q18['TotalBillUsd']=q18['TotalBillUsd'].round(2); q18['AvgBillUsd']=q18['AvgBillUsd'].round(2); res.append(save(18,'admissions_by_insurance',q18))
    q19=adm.copy(); q19['AgeProxy']=2025-q19['BirthYear']; q19=q19.groupby('DepartmentName',as_index=False).agg(AvgAgeProxy=('AgeProxy','mean')).sort_values('AvgAgeProxy',ascending=False); q19['AvgAgeProxy']=q19['AvgAgeProxy'].round(2); res.append(save(19,'avg_age_by_department',q19))
    q20=inv.groupby(['Year','Month','MonthStart'],as_index=False).agg(DispensedQty=('DispensedQty','sum'),StockoutEvents=('StockoutFlag','sum')).sort_values(['Year','Month']); res.append(save(20,'monthly_pharmacy_demand',q20))
    q21=inv.groupby(['MedicineName','Category'],as_index=False).agg(DispensedQty=('DispensedQty','sum'),ClosingStockSnapshotSum=('ClosingStock','sum')).sort_values('DispensedQty',ascending=False).head(10); res.append(save(21,'top_medicines_dispensed',q21))
    q22=inv.groupby(['MedicineName','Category'],as_index=False).agg(StockoutEvents=('StockoutFlag','sum'),DispensedQty=('DispensedQty','sum')).sort_values(['StockoutEvents','DispensedQty'],ascending=False).head(10); res.append(save(22,'stockouts_by_medicine',q22))
    q23=inv.groupby('DepartmentName',as_index=False).agg(StockoutEvents=('StockoutFlag','sum'),DispensedQty=('DispensedQty','sum')).sort_values('StockoutEvents',ascending=False); res.append(save(23,'stockouts_by_department',q23))
    q24=inv.groupby('Category',as_index=False).agg(DispensedQty=('DispensedQty','sum'),AvgClosingStock=('ClosingStock','mean')); q24['TurnoverProxy']=(q24['DispensedQty']/q24['AvgClosingStock'].replace(0,np.nan)).round(2); q24['AvgClosingStock']=q24['AvgClosingStock'].round(2); q24=q24.sort_values('TurnoverProxy',ascending=False); res.append(save(24,'inventory_turnover_by_category',q24))

    # 25-48
    mbed=adm.groupby(['DepartmentID','DepartmentName','Year','Month'],as_index=False).agg(BedDays=('BedDays','sum')).merge(d['DimDepartment'][['DepartmentID','BedCapacity']],on='DepartmentID')
    mbed['DaysInMonth']=pd.to_datetime(mbed[['Year','Month']].assign(DAY=1)).dt.days_in_month
    mbed['UtilizationPct']=mbed['BedDays']*100/(mbed['BedCapacity']*mbed['DaysInMonth'])
    q25=mbed.groupby(['DepartmentName','BedCapacity'],as_index=False).agg(AvgMonthlyBedDays=('BedDays','mean'),AvgUtilizationPct=('UtilizationPct','mean')).sort_values('AvgUtilizationPct',ascending=False); q25['AvgMonthlyBedDays']=q25['AvgMonthlyBedDays'].round(2); q25['AvgUtilizationPct']=q25['AvgUtilizationPct'].round(2); res.append(save(25,'capacity_utilization',q25))
    idx=mbed.sort_values('UtilizationPct',ascending=False).groupby('DepartmentName').head(1)
    q26=idx[['DepartmentName','Year','Month','BedDays','BedCapacity','UtilizationPct']].copy(); q26['UtilizationPct']=q26['UtilizationPct'].round(2); q26=q26.sort_values('UtilizationPct',ascending=False); res.append(save(26,'peak_utilization_months',q26))
    q27=pd.DataFrame([{'AvgWaitMinutes':round(adm['WaitingMinutes'].mean(),2),'ApproxP90Minutes':float(adm['WaitingMinutes'].quantile(0.9)),'MaxWaitMinutes':int(adm['WaitingMinutes'].max())}]); res.append(save(27,'wait_percentiles',q27))
    q28=adm.copy(); q28['LongWait']= (q28['WaitingMinutes']>120).astype(int); q28=q28.groupby('DepartmentName',as_index=False).agg(LongWaitAdmissions=('LongWait','sum'),Admissions=('AdmissionID','count')); q28['LongWaitPct']=(q28['LongWaitAdmissions']/q28['Admissions']*100).round(2); q28=q28.sort_values('LongWaitPct',ascending=False); res.append(save(28,'long_wait_by_department',q28))
    q29=adm.copy(); q29['LongWait']= (q29['WaitingMinutes']>120).astype(int); q29=q29.groupby(['AdmissionType','TriageLevel'],as_index=False).agg(Admissions=('AdmissionID','count'),AvgWaitMinutes=('WaitingMinutes','mean'),LongWaitAdmissions=('LongWait','sum')).sort_values('AvgWaitMinutes',ascending=False); q29['AvgWaitMinutes']=q29['AvgWaitMinutes'].round(2); res.append(save(29,'wait_by_type_triage',q29))
    q30=adm.groupby(['DoctorName','DepartmentName'],as_index=False).agg(Admissions=('AdmissionID','count'),AvgWaitMinutes=('WaitingMinutes','mean'),AvgLOS=('LengthOfStayDays','mean')).sort_values('Admissions',ascending=False).head(10); q30['AvgWaitMinutes']=q30['AvgWaitMinutes'].round(2); q30['AvgLOS']=q30['AvgLOS'].round(2); res.append(save(30,'doctor_workload_wait',q30))
    q31=adm.groupby('DepartmentName',as_index=False).agg(Admissions=('AdmissionID','count'),TreatmentCostUsd=('TreatmentCostUsd','sum'),TotalBillUsd=('TotalBillUsd','sum')); q31['CostPerAdmissionUsd']=(q31['TreatmentCostUsd']/q31['Admissions']).round(2); q31['BillPerAdmissionUsd']=(q31['TotalBillUsd']/q31['Admissions']).round(2); q31=q31[['DepartmentName','Admissions','CostPerAdmissionUsd','BillPerAdmissionUsd']].sort_values('CostPerAdmissionUsd',ascending=False); res.append(save(31,'cost_per_admission',q31))
    q32=adm.groupby('DepartmentName',as_index=False).agg(TreatmentCostUsd=('TreatmentCostUsd','sum'),BedDays=('BedDays','sum')); q32['CostPerBedDayUsd']=(q32['TreatmentCostUsd']/q32['BedDays']).round(2); q32=q32[['DepartmentName','CostPerBedDayUsd','BedDays']].sort_values('CostPerBedDayUsd',ascending=False); res.append(save(32,'cost_per_bed_day',q32))
    q33=adm[['AdmissionID','AdmissionDate','DepartmentName','InsuranceType','AdmissionType','TriageLevel','TreatmentCostUsd','TotalBillUsd','LengthOfStayDays']].sort_values('TreatmentCostUsd',ascending=False).head(15).copy(); q33['AdmissionDate']=q33['AdmissionDate'].dt.date; q33['TreatmentCostUsd']=q33['TreatmentCostUsd'].round(2); q33['TotalBillUsd']=q33['TotalBillUsd'].round(2); res.append(save(33,'top_high_cost_admissions',q33))
    q34=adm.groupby('InsuranceType',as_index=False).agg(TotalBillUsd=('TotalBillUsd','sum'),TreatmentCostUsd=('TreatmentCostUsd','sum')); q34['GrossMarginProxyUsd']=(q34['TotalBillUsd']-q34['TreatmentCostUsd']).round(2); q34['MarginPct']=((q34['TotalBillUsd']-q34['TreatmentCostUsd'])/q34['TotalBillUsd']*100).round(2); q34['TotalBillUsd']=q34['TotalBillUsd'].round(2); q34['TreatmentCostUsd']=q34['TreatmentCostUsd'].round(2); q34=q34.sort_values('GrossMarginProxyUsd',ascending=False); res.append(save(34,'margin_by_insurance',q34))
    q35=adm.groupby(['Year','Month','MonthStart'],as_index=False).agg(Admissions=('AdmissionID','count'),Readmissions30d=('Readmitted30d','sum')).sort_values(['Year','Month']); q35['ReadmissionRatePct']=(q35['Readmissions30d']/q35['Admissions']*100).round(2); res.append(save(35,'readmission_trend',q35))
    q36=adm.groupby(['TriageLevel','Outcome'],as_index=False).size().rename(columns={'size':'Admissions'}).sort_values(['TriageLevel','Admissions'],ascending=[True,False]); res.append(save(36,'outcomes_by_triage',q36))
    q37=inv.groupby(['Year','Month','MonthStart'],as_index=False).agg(StockoutEvents=('StockoutFlag','sum'),InventoryRows=('InventoryID','count')).sort_values(['Year','Month']); q37['StockoutRatePct']=(q37['StockoutEvents']/q37['InventoryRows']*100).round(2); res.append(save(37,'stockout_rate_trend',q37))
    latest=inv['SnapshotDateKey'].max(); q38=inv[inv['SnapshotDateKey']==latest].copy()
    if 'ReorderLevel' not in q38.columns: q38=q38.merge(d['DimMedicine'][['MedicineID','ReorderLevel']],on='MedicineID',how='left')
    q38=q38[q38['ClosingStock']<=q38['ReorderLevel']][['MedicineName','Category','DepartmentName','ClosingStock','ReorderLevel']].sort_values(['ClosingStock','ReorderLevel'],ascending=[True,False]); q38['ClosingStock']=q38['ClosingStock'].astype(int); res.append(save(38,'below_reorder_latest',q38))
    q39=inv.groupby(['MedicineName','Category'],as_index=False).agg(StockoutEvents=('StockoutFlag','sum'),Snapshots=('InventoryID','count')); q39=q39[q39['StockoutEvents']>0].copy(); q39['StockoutRatePct']=(q39['StockoutEvents']/q39['Snapshots']*100).round(2); q39=q39.sort_values(['StockoutRatePct','StockoutEvents'],ascending=False); res.append(save(39,'stockout_prone_medicines',q39))
    q40=inv[inv['SnapshotDateKey']==latest].copy(); q40['ClosingStockValueUsd']=q40['ClosingStock']*q40['UnitCostUsd']; q40=q40.groupby('DepartmentName',as_index=False).agg(ClosingStockValueUsd=('ClosingStockValueUsd','sum'),ClosingUnits=('ClosingStock','sum')).sort_values('ClosingStockValueUsd',ascending=False); q40['ClosingStockValueUsd']=q40['ClosingStockValueUsd'].round(2); res.append(save(40,'inventory_value_latest',q40))
    q41=inv.groupby(['DepartmentName','Category'],as_index=False).agg(DispensedQty=('DispensedQty','sum')).sort_values(['DepartmentName','DispensedQty'],ascending=[True,False]); res.append(save(41,'dispensed_by_dept_category',q41))
    admq=adm.copy(); admq['Qtr']=admq['AdmissionDate'].dt.quarter; q42=admq.groupby(['Year','Qtr'],as_index=False).agg(Admissions=('AdmissionID','count'),TreatmentCostUsd=('TreatmentCostUsd','sum'),AvgWaitMinutes=('WaitingMinutes','mean')).sort_values(['Year','Qtr']); q42['TreatmentCostUsd']=q42['TreatmentCostUsd'].round(2); q42['AvgWaitMinutes']=q42['AvgWaitMinutes'].round(2); res.append(save(42,'quarterly_summary',q42))
    q43=adm.groupby(['DepartmentName','AdmissionType'],as_index=False).agg(Admissions=('AdmissionID','count'),AvgWaitMinutes=('WaitingMinutes','mean')).sort_values('Admissions',ascending=False); q43['AvgWaitMinutes']=q43['AvgWaitMinutes'].round(2); res.append(save(43,'dept_admission_type_load',q43))
    q44=adm.groupby('City',as_index=False).agg(Admissions=('AdmissionID','count'),TotalBillUsd=('TotalBillUsd','sum')).sort_values('Admissions',ascending=False); q44['TotalBillUsd']=q44['TotalBillUsd'].round(2); res.append(save(44,'patient_city_load',q44))
    q45=pd.DataFrame([{'BadAdmissions':int(((d['FactAdmissions']['WaitingMinutes']<0)|(d['FactAdmissions']['LengthOfStayDays']<0)|(d['FactAdmissions']['TreatmentCostUsd']<0)|(d['FactAdmissions']['TotalBillUsd']<0)).sum()),'BadTreatments':int((d['FactTreatment']['TreatmentCostUsd']<0).sum()),'BadInventory':int(((d['FactPharmacyInventory']['OpeningStock']<0)|(d['FactPharmacyInventory']['ReceivedQty']<0)|(d['FactPharmacyInventory']['DispensedQty']<0)|(d['FactPharmacyInventory']['ClosingStock']<0)).sum())}]); res.append(save(45,'dq_invalid_values',q45))
    q46=pd.DataFrame([{'OrphanAdmissionPatient':int((~d['FactAdmissions']['PatientID'].isin(d['DimPatient']['PatientID'])).sum()),'OrphanAdmissionDept':int((~d['FactAdmissions']['DepartmentID'].isin(d['DimDepartment']['DepartmentID'])).sum()),'OrphanTreatmentAdmission':int((~d['FactTreatment']['AdmissionID'].isin(d['FactAdmissions']['AdmissionID'])).sum()),'OrphanInventoryMedicine':int((~d['FactPharmacyInventory']['MedicineID'].isin(d['DimMedicine']['MedicineID'])).sum())}]); res.append(save(46,'dq_orphans',q46))
    q47=pd.DataFrame([{'TableName':n,'RowCount':len(df)} for n,df in d.items()]); res.append(save(47,'audit_row_counts',q47))
    totals={'Admissions':int(len(d['FactAdmissions'])),'TotalTreatmentCostUsd':round(float(d['FactAdmissions']['TreatmentCostUsd'].sum()),2),'TotalBillUsd':round(float(d['FactAdmissions']['TotalBillUsd'].sum()),2),'TreatmentLineCostUsd':round(float(d['FactTreatment']['TreatmentCostUsd'].sum()),2),'AvgWaitMinutes':round(float(d['FactAdmissions']['WaitingMinutes'].mean()),2),'AvgLOS':round(float(d['FactAdmissions']['LengthOfStayDays'].mean()),2),'DispensedQty':int(d['FactPharmacyInventory']['DispensedQty'].sum()),'StockoutEvents':int(d['FactPharmacyInventory']['StockoutFlag'].sum())}
    q48=pd.DataFrame([totals]); res.append(save(48,'kpi_reconciliation_totals',q48))

    def sfig(name): p=CHARTS/name; plt.tight_layout(); plt.savefig(p,dpi=160); plt.close(); return str(p.relative_to(ROOT))
    fig,ax=plt.subplots(figsize=(10,4.2)); ax.plot(q1['MonthStart'],q1['Admissions'],color=OCHRE,linewidth=2); ax.grid(axis='y',color=GRID); ax.set_title('Monthly admissions'); plt.xticks(rotation=45,ha='right'); c1=sfig('monthly_admissions.png')
    fig,ax=plt.subplots(figsize=(10,4.2)); ax.plot(q3['MonthStart'],q3['AvgWaitMinutes'],color=RED,linewidth=2,label='Avg wait (min)'); ax.plot(q3['MonthStart'],q3['AvgLOS'],color=TEAL,linewidth=2,label='Avg LOS (days)'); ax.legend(frameon=False); ax.grid(axis='y',color=GRID); ax.set_title('Monthly wait time and LOS'); plt.xticks(rotation=45,ha='right'); c2=sfig('monthly_wait_los.png')
    fig,ax=plt.subplots(figsize=(10,4.2)); ax.plot(q4['MonthStart'],q4['TreatmentCostUsd'],color=OCHRE,label='Treatment cost'); ax.plot(q4['MonthStart'],q4['TotalBillUsd'],color=SLATE,label='Total bill'); ax.legend(frameon=False); ax.grid(axis='y',color=GRID); ax.set_title('Monthly treatment cost and billing'); plt.xticks(rotation=45,ha='right'); c3=sfig('monthly_costs.png')
    fig,ax=plt.subplots(figsize=(8.5,4)); ax.bar(q6['DepartmentName'],q6['Admissions'],color=TEAL); ax.grid(axis='y',color=GRID); ax.set_title('Admissions by department'); plt.xticks(rotation=25,ha='right'); c4=sfig('admissions_by_department.png')
    fig,ax=plt.subplots(figsize=(8.5,4)); t=q25.sort_values('AvgUtilizationPct',ascending=False); ax.bar(t['DepartmentName'],t['AvgUtilizationPct'],color=OCHRE); ax.grid(axis='y',color=GRID); ax.set_title('Average bed utilization by department'); plt.xticks(rotation=25,ha='right'); c5=sfig('bed_utilization.png')
    fig,ax=plt.subplots(figsize=(8.5,4)); ax.bar(q20['MonthStart'].dt.strftime('%Y-%m'),q20['StockoutEvents'],color=RED); ax.grid(axis='y',color=GRID); ax.set_title('Monthly pharmacy stockout events'); plt.xticks(rotation=45,ha='right'); c6=sfig('stockout_trend.png')

    dq=int(q45.iloc[0].sum()+q46.iloc[0].sum())
    summary={**totals,'dq_issues':dq,'tables':{k:int(len(v)) for k,v in d.items()},'results_index':{str(r['step']):r['name'] for r in res},'results':res,
        'chart_monthly_admissions':c1,'chart_monthly_wait_los':c2,'chart_monthly_costs':c3,'chart_admissions_by_department':c4,'chart_bed_utilization':c5,'chart_stockout_trend':c6}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2,default=str),encoding='utf-8')
    print('rows',len(res),'admissions',totals['Admissions'],'dq',dq)

if __name__=='__main__': main()
