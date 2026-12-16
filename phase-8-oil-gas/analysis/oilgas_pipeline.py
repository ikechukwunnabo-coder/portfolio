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

def load_data():
    names=['DimDate','DimField','DimWell','DimEquipment','FactProduction','FactDowntime','FactMaintenance','FactEnergyConsumption']
    d={n:pd.read_csv(DATA/f'{n}.csv') for n in names}
    d['DimDate']['FullDate']=pd.to_datetime(d['DimDate']['FullDate'],errors='coerce')
    for c in ['OilBbl','GasMcf','WaterBbl','OperatingHours','OpexUsd']: m(d['FactProduction'],c)
    for c in ['DowntimeHours','ProductionLossBbl','CostImpactUsd']: m(d['FactDowntime'],c)
    for c in ['LaborHours','PartsCostUsd','LaborCostUsd','TotalCostUsd','DowntimeHours']: m(d['FactMaintenance'],c)
    for c in ['FuelGasMcf','DieselGallons','ElectricityKwh','EnergyCostUsd']: m(d['FactEnergyConsumption'],c)
    for col in ['DateKey']:
        for n in ['DimDate','FactProduction','FactDowntime','FactMaintenance','FactEnergyConsumption']:
            if col in d[n].columns: d[n][col]=pd.to_numeric(d[n][col],errors='coerce')
    return d

def main():
    d=load_data(); res=[]
    prod=d['FactProduction'].merge(d['DimDate'][['DateKey','FullDate','Year','Month']],on='DateKey',how='left').merge(d['DimWell'],on='WellID',how='left').merge(d['DimField'],on='FieldID',how='left')
    prod['MonthStart']=monthify(prod['FullDate']); prod['BOE']=prod['OilBbl']+prod['GasMcf']/6.0
    dt=d['FactDowntime'].merge(d['DimDate'][['DateKey','FullDate','Year','Month']],on='DateKey',how='left').merge(d['DimEquipment'],on='EquipmentID',how='left').merge(d['DimField'],on='FieldID',how='left')
    dt['MonthStart']=monthify(dt['FullDate'])
    mnt=d['FactMaintenance'].merge(d['DimDate'][['DateKey','FullDate','Year','Month']],on='DateKey',how='left').merge(d['DimEquipment'],on='EquipmentID',how='left').merge(d['DimField'],on='FieldID',how='left')
    mnt['MonthStart']=monthify(mnt['FullDate'])
    en=d['FactEnergyConsumption'].merge(d['DimDate'][['DateKey','FullDate','Year','Month']],on='DateKey',how='left').merge(d['DimField'],on='FieldID',how='left')
    en['MonthStart']=monthify(en['FullDate'])

    q1=prod.groupby(['Year','Month','MonthStart'],as_index=False).agg(OilBbl=('OilBbl','sum'),GasMcf=('GasMcf','sum'),BOE=('BOE','sum')).sort_values(['Year','Month']); [q1.__setitem__(c,q1[c].round(2)) for c in ['OilBbl','GasMcf','BOE']]; res.append(save(1,'monthly_oil_gas_boe',q1))
    q2=prod.groupby(['Year','Month','MonthStart'],as_index=False).agg(GasMcf=('GasMcf','sum'),WaterBbl=('WaterBbl','sum'),OilBbl=('OilBbl','sum')); q2['WaterCutPct']=np.where((q2['OilBbl']+q2['WaterBbl'])==0,0,q2['WaterBbl']/(q2['OilBbl']+q2['WaterBbl'])*100).round(2); q2=q2.drop(columns=['OilBbl']); [q2.__setitem__(c,q2[c].round(2)) for c in ['GasMcf','WaterBbl']]; q2=q2.sort_values(['Year','Month']); res.append(save(2,'monthly_gas_water_watercut',q2))
    q3=prod.groupby(['Year','Month','MonthStart'],as_index=False).agg(OpexUsd=('OpexUsd','sum')).sort_values(['Year','Month']); q3['OpexUsd']=q3['OpexUsd'].round(2); res.append(save(3,'monthly_opex',q3))
    q4=en.groupby(['Year','Month','MonthStart'],as_index=False).agg(EnergyCostUsd=('EnergyCostUsd','sum'),ElectricityKwh=('ElectricityKwh','sum'),FuelGasMcf=('FuelGasMcf','sum'),DieselGallons=('DieselGallons','sum')); q4['FuelUnits']=(q4['FuelGasMcf']+q4['DieselGallons']/42.0).round(2); q4=q4[['Year','Month','MonthStart','EnergyCostUsd','ElectricityKwh','FuelUnits']].sort_values(['Year','Month']);
    for c in ['EnergyCostUsd','ElectricityKwh']:
        q4[c]=q4[c].round(2)
    res.append(save(4,'monthly_energy_cost',q4))
    q5=dt.groupby(['Year','Month','MonthStart'],as_index=False).agg(DowntimeHours=('DowntimeHours','sum'),ProductionLossBbl=('ProductionLossBbl','sum'),DowntimeCostImpactUsd=('CostImpactUsd','sum')).sort_values(['Year','Month']); [q5.__setitem__(c,q5[c].round(2)) for c in ['DowntimeHours','ProductionLossBbl','DowntimeCostImpactUsd']]; res.append(save(5,'monthly_downtime_impact',q5))
    q6=mnt.groupby(['Year','Month','MonthStart'],as_index=False).agg(MaintenanceCostUsd=('TotalCostUsd','sum'),LaborCostUsd=('LaborCostUsd','sum'),PartsCostUsd=('PartsCostUsd','sum')).sort_values(['Year','Month']); [q6.__setitem__(c,q6[c].round(2)) for c in ['MaintenanceCostUsd','LaborCostUsd','PartsCostUsd']]; res.append(save(6,'monthly_maintenance_cost',q6))
    q7=prod.groupby(['FieldName','Region'],as_index=False).agg(OilBbl=('OilBbl','sum'),GasMcf=('GasMcf','sum'),BOE=('BOE','sum'),OpexUsd=('OpexUsd','sum')).sort_values('BOE',ascending=False); [q7.__setitem__(c,q7[c].round(2)) for c in ['OilBbl','GasMcf','BOE','OpexUsd']]; res.append(save(7,'production_by_field',q7))
    q8=prod.groupby(['WellName','FieldName','WellType'],as_index=False).agg(BOE=('BOE','sum'),OilBbl=('OilBbl','sum'),GasMcf=('GasMcf','sum')).sort_values('BOE',ascending=False).head(10); [q8.__setitem__(c,q8[c].round(2)) for c in ['BOE','OilBbl','GasMcf']]; res.append(save(8,'top10_wells_boe',q8))
    q9=prod.groupby('WellType',as_index=False).agg(Wells=('WellID','nunique'),OilBbl=('OilBbl','sum'),GasMcf=('GasMcf','sum'),BOE=('BOE','sum')).sort_values('BOE',ascending=False); [q9.__setitem__(c,q9[c].round(2)) for c in ['OilBbl','GasMcf','BOE']]; res.append(save(9,'production_by_well_type',q9))
    q10=prod.groupby('LiftMethod',as_index=False).agg(Wells=('WellID','nunique'),BOE=('BOE','sum'),AvgOperatingHours=('OperatingHours','mean')).sort_values('BOE',ascending=False); q10['BOE']=q10['BOE'].round(2); q10['AvgOperatingHours']=q10['AvgOperatingHours'].round(2); res.append(save(10,'production_by_lift_method',q10))
    daily=prod.groupby(['FieldName','DateKey'],as_index=False).agg(DailyBOE=('BOE','sum')); q11=daily.groupby('FieldName',as_index=False).agg(AvgDailyBOE=('DailyBOE','mean')).sort_values('AvgDailyBOE',ascending=False); q11['AvgDailyBOE']=q11['AvgDailyBOE'].round(2); res.append(save(11,'avg_daily_boe_by_field',q11))
    q12=prod.groupby('FieldName',as_index=False).agg(OilBbl=('OilBbl','sum'),WaterBbl=('WaterBbl','sum')); q12['WaterCutPct']=(q12['WaterBbl']/(q12['OilBbl']+q12['WaterBbl'])*100).round(2); q12[['OilBbl','WaterBbl']]=q12[['OilBbl','WaterBbl']].round(2); q12=q12.sort_values('WaterCutPct',ascending=False); res.append(save(12,'water_cut_by_field',q12))
    q13=dt.groupby('CauseCategory',as_index=False).agg(Events=('DowntimeID','count'),DowntimeHours=('DowntimeHours','sum'),ProductionLossBbl=('ProductionLossBbl','sum'),CostImpactUsd=('CostImpactUsd','sum')).sort_values('DowntimeHours',ascending=False); [q13.__setitem__(c,q13[c].round(2)) for c in ['DowntimeHours','ProductionLossBbl','CostImpactUsd']]; res.append(save(13,'downtime_by_cause',q13))
    q14=dt.groupby('EquipmentType',as_index=False).agg(Events=('DowntimeID','count'),DowntimeHours=('DowntimeHours','sum'),CostImpactUsd=('CostImpactUsd','sum')).sort_values('DowntimeHours',ascending=False); [q14.__setitem__(c,q14[c].round(2)) for c in ['DowntimeHours','CostImpactUsd']]; res.append(save(14,'downtime_by_equipment_type',q14))
    q15=dt.groupby('FieldName',as_index=False).agg(DowntimeHours=('DowntimeHours','sum'),ProductionLossBbl=('ProductionLossBbl','sum'),CostImpactUsd=('CostImpactUsd','sum')).sort_values('DowntimeHours',ascending=False); [q15.__setitem__(c,q15[c].round(2)) for c in ['DowntimeHours','ProductionLossBbl','CostImpactUsd']]; res.append(save(15,'downtime_by_field',q15))
    q16=dt.groupby(['EquipmentName','EquipmentType','FieldName'],as_index=False).agg(DowntimeHours=('DowntimeHours','sum'),Events=('DowntimeID','count'),CostImpactUsd=('CostImpactUsd','sum')).sort_values('DowntimeHours',ascending=False).head(10); [q16.__setitem__(c,q16[c].round(2)) for c in ['DowntimeHours','CostImpactUsd']]; res.append(save(16,'top10_equipment_downtime',q16))
    q17=dt.groupby(['Year','Month','MonthStart'],as_index=False).agg(DowntimeHours=('DowntimeHours','sum'),Events=('DowntimeID','count')).sort_values(['Year','Month']); q17['DowntimeHours']=q17['DowntimeHours'].round(2); res.append(save(17,'monthly_downtime_trend',q17))
    q18=dt.groupby(['CauseCategory','CauseDetail'],as_index=False).agg(Events=('DowntimeID','count'),DowntimeHours=('DowntimeHours','sum'),CostImpactUsd=('CostImpactUsd','sum')).sort_values('DowntimeHours',ascending=False).head(10); [q18.__setitem__(c,q18[c].round(2)) for c in ['DowntimeHours','CostImpactUsd']]; res.append(save(18,'top_downtime_causes',q18))
    eq=dt.groupby('EquipmentID',as_index=False).agg(DowntimeHours=('DowntimeHours','sum'))
    q19=d['DimEquipment'].merge(d['DimField'],on='FieldID',how='left').merge(eq,on='EquipmentID',how='left'); q19['DowntimeHours']=q19['DowntimeHours'].fillna(0); q19['AvailableHoursProxy']=(8760-q19['DowntimeHours']).round(2); q19['AvailabilityPct']=((1-q19['DowntimeHours']/8760.0)*100).round(2); q19=q19[['EquipmentName','EquipmentType','FieldName','AvailableHoursProxy','AvailabilityPct']].sort_values('AvailabilityPct'); res.append(save(19,'equipment_availability',q19))
    q20=prod.groupby('FieldName',as_index=False).agg(AvgOperatingAvailabilityPct=('OperatingHours',lambda x:(x/24*100).mean()),OperatingHours=('OperatingHours','sum')); q20['AvgOperatingAvailabilityPct']=q20['AvgOperatingAvailabilityPct'].round(2); q20['OperatingHours']=q20['OperatingHours'].round(2); q20=q20.sort_values('AvgOperatingAvailabilityPct'); res.append(save(20,'field_operating_availability',q20))
    q21=mnt.groupby('MaintenanceType',as_index=False).agg(WorkOrders=('MaintenanceID','count'),TotalCostUsd=('TotalCostUsd','sum'),AvgCostUsd=('TotalCostUsd','mean'),DowntimeHours=('DowntimeHours','sum')).sort_values('TotalCostUsd',ascending=False); [q21.__setitem__(c,q21[c].round(2)) for c in ['TotalCostUsd','AvgCostUsd','DowntimeHours']]; res.append(save(21,'maintenance_by_type',q21))
    q22=mnt.groupby('Priority',as_index=False).agg(WorkOrders=('MaintenanceID','count'),TotalCostUsd=('TotalCostUsd','sum'),AvgLaborHours=('LaborHours','mean')).sort_values('TotalCostUsd',ascending=False); q22['TotalCostUsd']=q22['TotalCostUsd'].round(2); q22['AvgLaborHours']=q22['AvgLaborHours'].round(2); res.append(save(22,'maintenance_by_priority',q22))
    q23=mnt.groupby('FieldName',as_index=False).agg(MaintenanceCostUsd=('TotalCostUsd','sum'),WorkOrders=('MaintenanceID','count'),MaintenanceDowntimeHours=('DowntimeHours','sum')).sort_values('MaintenanceCostUsd',ascending=False); [q23.__setitem__(c,q23[c].round(2)) for c in ['MaintenanceCostUsd','MaintenanceDowntimeHours']]; res.append(save(23,'maintenance_cost_by_field',q23))
    q24=mnt.groupby('EquipmentType',as_index=False).agg(WorkOrders=('MaintenanceID','count'),TotalCostUsd=('TotalCostUsd','sum'),PartsCostUsd=('PartsCostUsd','sum'),LaborCostUsd=('LaborCostUsd','sum')).sort_values('TotalCostUsd',ascending=False); [q24.__setitem__(c,q24[c].round(2)) for c in ['TotalCostUsd','PartsCostUsd','LaborCostUsd']]; res.append(save(24,'maintenance_cost_by_equipment_type',q24))

    prod_month=prod.groupby(['Year','Month','MonthStart'],as_index=False).agg(BOE=('BOE','sum'),OpexUsd=('OpexUsd','sum')); q25=prod_month.copy(); q25['OpexPerBOE']=(q25['OpexUsd']/q25['BOE']).round(2); [q25.__setitem__(c,q25[c].round(2)) for c in ['BOE','OpexUsd']]; q25=q25.sort_values(['Year','Month']); res.append(save(25,'monthly_opex_per_boe',q25))
    en_month=en.groupby(['Year','Month'],as_index=False).agg(EnergyCostUsd=('EnergyCostUsd','sum')); q26=prod_month[['Year','Month','BOE']].merge(en_month,on=['Year','Month'],how='left'); q26['EnergyCostUsd']=q26['EnergyCostUsd'].fillna(0); q26['EnergyCostPerBOE']=(q26['EnergyCostUsd']/q26['BOE']).round(2); [q26.__setitem__(c,q26[c].round(2)) for c in ['BOE','EnergyCostUsd']]; q26=q26.sort_values(['Year','Month']); res.append(save(26,'monthly_energy_cost_per_boe',q26))
    prod_field=prod.groupby(['FieldID','FieldName'],as_index=False).agg(BOE=('BOE','sum'),OpexUsd=('OpexUsd','sum'))
    dt_field=dt.groupby('FieldID',as_index=False).agg(DowntimeCost=('CostImpactUsd','sum'))
    m_field=mnt.groupby('FieldID',as_index=False).agg(MaintCost=('TotalCostUsd','sum'))
    en_field=en.groupby('FieldID',as_index=False).agg(EnergyCost=('EnergyCostUsd','sum'))
    q27=prod_field.merge(dt_field,on='FieldID',how='left').merge(m_field,on='FieldID',how='left').merge(en_field,on='FieldID',how='left').fillna(0)
    q27['TotalCostUsd']=q27['OpexUsd']+q27['DowntimeCost']+q27['MaintCost']+q27['EnergyCost']; q27['CostPerBOE']=(q27['TotalCostUsd']/q27['BOE']).round(2); q27=q27[['FieldName','BOE','TotalCostUsd','CostPerBOE']].sort_values('CostPerBOE',ascending=False); [q27.__setitem__(c,q27[c].round(2)) for c in ['BOE','TotalCostUsd']]; res.append(save(27,'total_cost_per_boe_by_field',q27))
    q28=prod.groupby('FieldName',as_index=False).agg(OpexUsd=('OpexUsd','sum'),BOE=('BOE','sum')); q28['OpexPerBOE']=(q28['OpexUsd']/q28['BOE']).round(2); [q28.__setitem__(c,q28[c].round(2)) for c in ['OpexUsd','BOE']]; q28=q28.sort_values('OpexPerBOE',ascending=False); res.append(save(28,'opex_per_boe_by_field',q28))
    q29=en.groupby('FieldName',as_index=False).agg(FuelGasMcf=('FuelGasMcf','sum'),DieselGallons=('DieselGallons','sum'),ElectricityKwh=('ElectricityKwh','sum'),EnergyCostUsd=('EnergyCostUsd','sum')).sort_values('EnergyCostUsd',ascending=False); [q29.__setitem__(c,q29[c].round(2)) for c in ['FuelGasMcf','DieselGallons','ElectricityKwh','EnergyCostUsd']]; res.append(save(29,'energy_by_field',q29))
    q30=prod.groupby(['FieldID','FieldName'],as_index=False).agg(BOE=('BOE','sum')).merge(en.groupby('FieldID',as_index=False).agg(ElectricityKwh=('ElectricityKwh','sum')),on='FieldID',how='left')
    q30['KwhPerBOE']=(q30['ElectricityKwh']/q30['BOE']).round(4); q30=q30[['FieldName','ElectricityKwh','BOE','KwhPerBOE']].sort_values('KwhPerBOE',ascending=False); [q30.__setitem__(c,q30[c].round(2)) for c in ['ElectricityKwh','BOE']]; res.append(save(30,'energy_intensity_by_field',q30))
    q31=prod.groupby(['WellName','FieldName'],as_index=False).agg(OpexUsd=('OpexUsd','sum'),BOE=('BOE','sum')); q31=q31[q31['BOE']>0].copy(); q31['OpexPerBOE']=(q31['OpexUsd']/q31['BOE']).round(2); q31=q31.sort_values('OpexPerBOE',ascending=False).head(10); [q31.__setitem__(c,q31[c].round(2)) for c in ['OpexUsd','BOE']]; res.append(save(31,'top10_wells_opex_per_boe',q31))
    q32=prod.groupby(['WellName','FieldName','WellType'],as_index=False).agg(BOE=('BOE','sum'),OpexUsd=('OpexUsd','sum')).sort_values('BOE').head(10); [q32.__setitem__(c,q32[c].round(2)) for c in ['BOE','OpexUsd']]; res.append(save(32,'bottom10_wells_boe',q32))
    q33=mnt.groupby(['Year','Month','MonthStart'],as_index=False).agg(TotalCostUsd=('TotalCostUsd','sum'),WorkOrders=('MaintenanceID','count')).sort_values(['Year','Month']); q33['TotalCostUsd']=q33['TotalCostUsd'].round(2); res.append(save(33,'monthly_maintenance_trend',q33))
    q34=mnt.groupby('MaintenanceType',as_index=False).agg(WorkOrders=('MaintenanceID','count'),TotalCostUsd=('TotalCostUsd','sum')); q34['CostSharePct']=(q34['TotalCostUsd']/q34['TotalCostUsd'].sum()*100).round(2); q34['TotalCostUsd']=q34['TotalCostUsd'].round(2); q34=q34.sort_values('TotalCostUsd',ascending=False); res.append(save(34,'maintenance_type_share',q34))
    q35=mnt.groupby('EquipmentType',as_index=False).agg(AvgWorkOrderCost=('TotalCostUsd','mean'),TotalCostUsd=('TotalCostUsd','sum'),WorkOrders=('MaintenanceID','count')).sort_values('AvgWorkOrderCost',ascending=False); [q35.__setitem__(c,q35[c].round(2)) for c in ['AvgWorkOrderCost','TotalCostUsd']]; res.append(save(35,'avg_maint_cost_by_equipment_type',q35))
    q36=mnt[['WorkOrderNo','FullDate','EquipmentName','FieldName','MaintenanceType','Priority','TotalCostUsd','DowntimeHours']].sort_values('TotalCostUsd',ascending=False).head(15).copy(); q36['FullDate']=q36['FullDate'].dt.date; [q36.__setitem__(c,q36[c].round(2)) for c in ['TotalCostUsd','DowntimeHours']]; res.append(save(36,'top15_maintenance_work_orders',q36))
    q37=dt.groupby(['EquipmentName','EquipmentType','FieldName'],as_index=False).agg(DowntimeEvents=('DowntimeID','count'),DowntimeHours=('DowntimeHours','sum'),CostImpactUsd=('CostImpactUsd','sum')).sort_values(['DowntimeEvents','DowntimeHours'],ascending=False).head(10); [q37.__setitem__(c,q37[c].round(2)) for c in ['DowntimeHours','CostImpactUsd']]; res.append(save(37,'repeat_failure_equipment',q37))
    q38=dt.groupby('CauseCategory',as_index=False).agg(CostImpactUsd=('CostImpactUsd','sum'),ProductionLossBbl=('ProductionLossBbl','sum'),AvgHoursPerEvent=('DowntimeHours','mean')).sort_values('CostImpactUsd',ascending=False); [q38.__setitem__(c,q38[c].round(2)) for c in ['CostImpactUsd','ProductionLossBbl','AvgHoursPerEvent']]; res.append(save(38,'downtime_cost_by_cause',q38))
    q39=dt.copy(); q39['DowntimeClass']=np.where(q39['CauseCategory']=='Planned','Planned','Unplanned'); q39=q39.groupby('DowntimeClass',as_index=False).agg(Events=('DowntimeID','count'),DowntimeHours=('DowntimeHours','sum'),CostImpactUsd=('CostImpactUsd','sum')); [q39.__setitem__(c,q39[c].round(2)) for c in ['DowntimeHours','CostImpactUsd']]; res.append(save(39,'planned_vs_unplanned_downtime',q39))
    q40=prod.groupby('FieldName',as_index=False).agg(BOE=('BOE','sum'),OpexUsd=('OpexUsd','sum')).merge(dt.groupby('FieldName',as_index=False).agg(DowntimeHours=('DowntimeHours','sum')),on='FieldName',how='left').merge(mnt.groupby('FieldName',as_index=False).agg(MaintCost=('TotalCostUsd','sum')),on='FieldName',how='left').fillna(0).sort_values('BOE',ascending=False); [q40.__setitem__(c,q40[c].round(2)) for c in ['BOE','OpexUsd','DowntimeHours','MaintCost']]; res.append(save(40,'field_scorecard',q40))
    q41=dt.groupby(['Year','Month'],as_index=False).agg(DowntimeHours=('DowntimeHours','sum'),ProductionLossBbl=('ProductionLossBbl','sum'),CostImpactUsd=('CostImpactUsd','sum')).sort_values('CostImpactUsd',ascending=False).head(5); [q41.__setitem__(c,q41[c].round(2)) for c in ['DowntimeHours','ProductionLossBbl','CostImpactUsd']]; res.append(save(41,'worst_downtime_months',q41))
    prod_q=prod.copy(); prod_q['Qtr']=prod_q['FullDate'].dt.quarter; prod_q=prod_q.groupby(['Year','Qtr'],as_index=False).agg(BOE=('BOE','sum'),OpexUsd=('OpexUsd','sum'))
    en_q=en.copy(); en_q['Qtr']=en_q['FullDate'].dt.quarter; en_q=en_q.groupby(['Year','Qtr'],as_index=False).agg(EnergyCost=('EnergyCostUsd','sum'))
    q42=prod_q.merge(en_q,on=['Year','Qtr'],how='left').fillna(0).sort_values(['Year','Qtr']); [q42.__setitem__(c,q42[c].round(2)) for c in ['BOE','OpexUsd','EnergyCost']]; res.append(save(42,'quarterly_production_cost',q42))
    q43=pd.DataFrame([{ 'FuelGasMcf':round(en['FuelGasMcf'].sum(),2),'DieselGallons':round(en['DieselGallons'].sum(),2),'ElectricityKwh':round(en['ElectricityKwh'].sum(),2),'EnergyCostUsd':round(en['EnergyCostUsd'].sum(),2)}]); res.append(save(43,'energy_totals',q43))
    q44=mnt.groupby('Status',as_index=False).agg(WorkOrders=('MaintenanceID','count'),TotalCostUsd=('TotalCostUsd','sum')); q44['TotalCostUsd']=q44['TotalCostUsd'].round(2); res.append(save(44,'maintenance_backlog',q44))
    q45=pd.DataFrame([{'BadProductionRows':int(((d['FactProduction'][['OilBbl','GasMcf','WaterBbl','OpexUsd']]<0).any(axis=1)).sum()),'BadDowntimeRows':int(((d['FactDowntime']['DowntimeHours']<0)|(d['FactDowntime']['DowntimeHours']>24)|(d['FactDowntime']['CostImpactUsd']<0)).sum()),'BadMaintenanceRows':int(((d['FactMaintenance']['TotalCostUsd']<0)|(d['FactMaintenance']['LaborHours']<0)).sum()),'BadEnergyRows':int(((d['FactEnergyConsumption']['EnergyCostUsd']<0)|(d['FactEnergyConsumption']['ElectricityKwh']<0)).sum())}]); res.append(save(45,'dq_invalid_values',q45))
    orphan_prod=int((~d['FactProduction']['WellID'].isin(d['DimWell']['WellID'])).sum())
    orphan_dt=int((~d['FactDowntime']['EquipmentID'].isin(d['DimEquipment']['EquipmentID'])).sum())
    orphan_m=int((~d['FactMaintenance']['EquipmentID'].isin(d['DimEquipment']['EquipmentID'])).sum())
    orphan_en=int((~d['FactEnergyConsumption']['FieldID'].isin(d['DimField']['FieldID'])).sum())
    q46=pd.DataFrame([{'OrphanProductionWell':orphan_prod,'OrphanDowntimeEquipment':orphan_dt,'OrphanMaintenanceEquipment':orphan_m,'OrphanEnergyField':orphan_en}]); res.append(save(46,'dq_orphans',q46))
    q47=pd.DataFrame([{'TableName':n,'RowCount':len(df)} for n,df in d.items()]); res.append(save(47,'audit_row_counts',q47))
    totals={'TotalOilBbl':round(prod['OilBbl'].sum(),2),'TotalGasMcf':round(prod['GasMcf'].sum(),2),'TotalBOE':round(prod['BOE'].sum(),2),'TotalOpexUsd':round(prod['OpexUsd'].sum(),2),'TotalDowntimeHours':round(dt['DowntimeHours'].sum(),2),'TotalDowntimeCostUsd':round(dt['CostImpactUsd'].sum(),2),'TotalMaintenanceCostUsd':round(mnt['TotalCostUsd'].sum(),2),'TotalEnergyCostUsd':round(en['EnergyCostUsd'].sum(),2)}
    q48=pd.DataFrame([totals]); res.append(save(48,'kpi_reconciliation_totals',q48))

    def sfig(name): p=CHARTS/name; plt.tight_layout(); plt.savefig(p,dpi=160); plt.close(); return str(p.relative_to(ROOT))
    fig,ax=plt.subplots(figsize=(10,4.2)); ax.plot(q1['MonthStart'],q1['BOE'],color=OCHRE,label='BOE',linewidth=2); ax.plot(q1['MonthStart'],q1['OilBbl'],color=TEAL,label='Oil bbl',linewidth=1.8); ax.legend(frameon=False); ax.grid(axis='y',color=GRID); ax.set_title('Monthly production (BOE / Oil)'); plt.xticks(rotation=45,ha='right'); c1=sfig('monthly_production.png')
    fig,ax=plt.subplots(figsize=(10,4.2)); ax.plot(q5['MonthStart'],q5['DowntimeHours'],color=RED,label='Downtime hours',linewidth=2); ax.bar(q5['MonthStart'],q5['ProductionLossBbl']/100,alpha=0.35,color=SLATE,label='Prod loss (100 bbl)'); ax.legend(frameon=False); ax.grid(axis='y',color=GRID); ax.set_title('Monthly downtime hours and production loss'); plt.xticks(rotation=45,ha='right'); c2=sfig('monthly_downtime.png')
    fig,ax=plt.subplots(figsize=(10,4.2)); ax.plot(q3['MonthStart'],q3['OpexUsd'],color=OCHRE,label='Opex'); ax.plot(q4['MonthStart'],q4['EnergyCostUsd'],color=TEAL,label='Energy cost'); ax.plot(q6['MonthStart'],q6['MaintenanceCostUsd'],color=SLATE,label='Maintenance cost'); ax.legend(frameon=False); ax.grid(axis='y',color=GRID); ax.set_title('Monthly operating, energy, maintenance cost'); plt.xticks(rotation=45,ha='right'); c3=sfig('monthly_costs.png')
    fig,ax=plt.subplots(figsize=(8.5,4)); ax.bar(q7['FieldName'],q7['BOE'],color=OCHRE); ax.grid(axis='y',color=GRID); ax.set_title('BOE by field'); plt.xticks(rotation=20,ha='right'); c4=sfig('boe_by_field.png')
    fig,ax=plt.subplots(figsize=(8.5,4)); ax.bar(q13['CauseCategory'],q13['DowntimeHours'],color=RED); ax.grid(axis='y',color=GRID); ax.set_title('Downtime hours by cause'); plt.xticks(rotation=20,ha='right'); c5=sfig('downtime_by_cause.png')
    fig,ax=plt.subplots(figsize=(8.5,4)); ax.bar(q27['FieldName'],q27['CostPerBOE'],color=SLATE); ax.grid(axis='y',color=GRID); ax.set_title('Total cost per BOE by field'); plt.xticks(rotation=20,ha='right'); c6=sfig('cost_per_boe.png')

    dq=int(q45.iloc[0].sum()+q46.iloc[0].sum())
    summary={**totals,'dq_issues':dq,'tables':{k:int(len(v)) for k,v in d.items()},'results_index':{str(r['step']):r['name'] for r in res},'results':res,
        'chart_monthly_production':c1,'chart_monthly_downtime':c2,'chart_monthly_costs':c3,'chart_boe_by_field':c4,'chart_downtime_by_cause':c5,'chart_cost_per_boe':c6}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2,default=str),encoding='utf-8')
    print('rows',len(res),'boe',totals['TotalBOE'],'dq',dq)

if __name__=='__main__': main()
