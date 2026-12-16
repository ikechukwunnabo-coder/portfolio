from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data'
OUT = ROOT/'outputs'
RES = OUT/'results'
CHARTS = OUT/'charts'
for d in [RES,CHARTS]: d.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'figure.figsize':(10,5.2),'axes.grid':True,'grid.alpha':0.18,'axes.spines.top':False,'axes.spines.right':False,'font.size':10})

def read(name): return pd.read_csv(DATA/f'{name}.csv')
DimDate=read('DimDate'); DimWarehouse=read('DimWarehouse'); DimVehicle=read('DimVehicle'); DimDriver=read('DimDriver'); DimRoute=read('DimRoute'); DimCustomer=read('DimCustomer')
F=read('FactDeliveries'); W=read('FactWarehouseOps')
F['ShipDate']=pd.to_datetime(F['ShipDate']); F['PlannedDelivery']=pd.to_datetime(F['PlannedDelivery']); F['ActualDelivery']=pd.to_datetime(F['ActualDelivery'], errors='coerce')
F['Month']=F['ShipDate'].dt.to_period('M').astype(str); F['Year']=F['ShipDate'].dt.year; F['MonthNum']=F['ShipDate'].dt.month; F['MonthName']=F['ShipDate'].dt.strftime('%b')
F['DelayHours']=(F['ActualDelivery']-F['PlannedDelivery']).dt.total_seconds()/3600
F['OpsCostUsd']=F['FuelCostUsd']+F['MaintenanceCostUsd']+F['TollCostUsd']
W['Date']=pd.to_datetime(W['Date']); W['Month']=W['Date'].dt.to_period('M').astype(str); W['Year']=W['Date'].dt.year; W['MonthNum']=W['Date'].dt.month; W['MonthName']=W['Date'].dt.strftime('%b')
D=F.merge(DimWarehouse,on='WarehouseID').merge(DimVehicle,on='VehicleID').merge(DimDriver,on='DriverID',suffixes=('','_Driver')).merge(DimRoute[['RouteID','RouteName','Region','OriginWarehouseID','DestWarehouseID']],on='RouteID').merge(DimCustomer,on='CustomerID',suffixes=('','_Cust'))
DW=W.merge(DimWarehouse,on='WarehouseID')
summary = {
    'deliveries': int(len(F)),
    'delivered': int((F['DeliveryStatus']=='Delivered').sum()),
    'revenue': float(F['RevenueUsd'].sum()),
    'fuel_cost': float(F['FuelCostUsd'].sum()),
    'ops_cost': float(F['OpsCostUsd'].sum()),
    'on_time_pct': float((F.loc[F['DeliveryStatus']=='Delivered','OnTime'].mean()*100) if (F['DeliveryStatus']=='Delivered').any() else 0),
    'avg_delay_hours': float(F.loc[F['DeliveryStatus']=='Delivered','DelayHours'].mean()),
    'total_distance_km': float(F['DistanceKm'].sum()),
    'warehouses': int(DimWarehouse['WarehouseID'].nunique()),
    'vehicles': int(DimVehicle['VehicleID'].nunique()),
    'dq_issues': int(F['DeliveryID'].duplicated().sum() + ((F['DeliveryStatus']=='Delivered') & (F['ActualDelivery'].isna())).sum() + (F['DistanceKm']<=0).sum() + (F['RevenueUsd']<0).sum())
}

def save(df,name,step):
    p=RES/f'q{step:02d}_{name}.csv'; df.to_csv(p,index=False); return {'step':step,'name':name,'file':str(p.relative_to(ROOT)),'rows':len(df)}

steps=[]
# 1
steps.append(save(D.groupby(['Year','MonthNum','MonthName'],as_index=False).agg(Deliveries=('DeliveryID','count'),Delivered=('DeliveryStatus',lambda s:(s=='Delivered').sum()),RevenueUsd=('RevenueUsd','sum')).sort_values(['Year','MonthNum']),'monthly_delivery_volume_revenue',1))
#2
steps.append(save(D[D['DeliveryStatus']=='Delivered'].groupby(['Year','MonthNum','MonthName'],as_index=False).agg(OnTimePct=('OnTime',lambda s:s.mean()*100),LateDeliveries=('OnTime',lambda s:(s==0).sum())).sort_values(['Year','MonthNum']),'monthly_on_time_rate',2))
#3
steps.append(save(D.groupby(['Year','MonthNum','MonthName'],as_index=False).agg(FuelCostUsd=('FuelCostUsd','sum'),MaintenanceCostUsd=('MaintenanceCostUsd','sum'),TollCostUsd=('TollCostUsd','sum'),TotalOpsCostUsd=('OpsCostUsd','sum')).sort_values(['Year','MonthNum']),'monthly_fuel_ops_cost',3))
#4
steps.append(save(D.groupby('DeliveryStatus',as_index=False).agg(Deliveries=('DeliveryID','count'),RevenueUsd=('RevenueUsd','sum')).sort_values('Deliveries',ascending=False),'delivery_status_mix',4))
#5
steps.append(save(D.groupby(['WarehouseName','Region'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),Deliveries=('DeliveryID','count')).sort_values('RevenueUsd',ascending=False),'revenue_by_warehouse',5))
#6
steps.append(save(D[D['DeliveryStatus']=='Delivered'].groupby('WarehouseName',as_index=False).agg(Deliveries=('DeliveryID','count'),OnTimePct=('OnTime',lambda s:s.mean()*100)).sort_values('OnTimePct'),'on_time_by_warehouse',6))
#7
steps.append(save(D.groupby('WarehouseName',as_index=False).agg(CostPerDeliveryUsd=('OpsCostUsd','mean')).sort_values('CostPerDeliveryUsd',ascending=False),'cost_per_delivery_by_warehouse',7))
#8
steps.append(save(D.groupby(['RouteName','Region'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),Deliveries=('DeliveryID','count')).sort_values('RevenueUsd',ascending=False),'revenue_by_route',8))
#9
steps.append(save(D.groupby('RouteName',as_index=False).agg(AvgDistanceKm=('DistanceKm','mean'),FuelLiters=('FuelLiters','sum'),FuelCostUsd=('FuelCostUsd','sum')).sort_values('FuelCostUsd',ascending=False),'distance_fuel_by_route',9))
#10
late=D[(D['DeliveryStatus']=='Delivered')&(D['OnTime']==0)].groupby('RouteName').size().rename('LateDeliveries')
steps.append(save(D[D['DeliveryStatus']=='Delivered'].groupby('RouteName',as_index=False).agg(Deliveries=('DeliveryID','count')).assign(LateDeliveries=lambda x:x['RouteName'].map(late).fillna(0).astype(int)).assign(LatePct=lambda x:x['LateDeliveries']*100/x['Deliveries']).sort_values('LateDeliveries',ascending=False).head(10),'late_deliveries_by_route',10))
#11
steps.append(save(D.groupby('VehicleType',as_index=False).agg(Deliveries=('DeliveryID','count'),TotalKm=('DistanceKm','sum'),RevenueUsd=('RevenueUsd','sum')).sort_values('Deliveries',ascending=False),'fleet_utilization_by_vehicle_type',11))
#12
steps.append(save(D.groupby(['VehicleCode','VehicleType'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),Km=('DistanceKm','sum')).sort_values('RevenueUsd',ascending=False).head(10),'top_vehicles_by_revenue',12))
#13
steps.append(save(D.groupby('VehicleCode',as_index=False).agg(MaintenanceCostUsd=('MaintenanceCostUsd','sum'),Deliveries=('DeliveryID','count')).sort_values('MaintenanceCostUsd',ascending=False).head(10),'vehicle_maintenance_cost',13))
#14
steps.append(save(D.groupby('VehicleType',as_index=False).agg(KmPerLiter=('DistanceKm','sum')).assign(FuelLiters=D.groupby('VehicleType')['FuelLiters'].sum().values,FuelCostUsd=D.groupby('VehicleType')['FuelCostUsd'].sum().values).assign(KmPerLiter=lambda x:(D.groupby('VehicleType')['DistanceKm'].sum().values/np.where(D.groupby('VehicleType')['FuelLiters'].sum().values==0,np.nan,D.groupby('VehicleType')['FuelLiters'].sum().values))).drop(columns=['FuelLiters']).merge(D.groupby('VehicleType',as_index=False).agg(FuelLiters=('FuelLiters','sum'),FuelCostUsd=('FuelCostUsd','sum')),on='VehicleType').sort_values('KmPerLiter',ascending=False),'fuel_efficiency_by_vehicle_type',14))
#15
steps.append(save(D.groupby(['DriverName','Region'],as_index=False).agg(Deliveries=('DeliveryID','count'),RevenueUsd=('RevenueUsd','sum')).sort_values('Deliveries',ascending=False).head(10),'driver_delivery_volume',15))
#16
steps.append(save(D[D['DeliveryStatus']=='Delivered'].groupby('DriverName').filter(lambda x:len(x)>=100).groupby('DriverName',as_index=False).agg(Deliveries=('DeliveryID','count'),OnTimePct=('OnTime',lambda s:s.mean()*100)).sort_values('OnTimePct',ascending=False).head(10),'driver_on_time_performance',16))
#17
steps.append(save(D[(D['DeliveryStatus']=='Delivered')&(D['OnTime']==0)].groupby('DriverName',as_index=False).agg(LateDeliveries=('DeliveryID','count')).sort_values('LateDeliveries',ascending=False).head(10),'driver_late_deliveries',17))
#18
steps.append(save(D.groupby('Segment',as_index=False).agg(Deliveries=('DeliveryID','count'),RevenueUsd=('RevenueUsd','sum')).sort_values('RevenueUsd',ascending=False),'customer_segment_revenue',18))
#19
steps.append(save(D.groupby(['CustomerName','Segment'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),Deliveries=('DeliveryID','count')).sort_values('RevenueUsd',ascending=False).head(10),'top_customers_by_revenue',19))
#20
steps.append(save(D.groupby('Region',as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),OpsCostUsd=('OpsCostUsd','sum')).sort_values('RevenueUsd',ascending=False),'region_revenue_cost',20))
#21
steps.append(save(D[D['DeliveryStatus']=='Delivered'].groupby(['Year','MonthNum'],as_index=False).agg(AvgDelayHours=('DelayHours','mean')).sort_values(['Year','MonthNum']),'avg_delivery_delay_hours',21))
#22
bins=[-999,0,2,6,24,9999]; labels=['On time/early','1-2 hrs late','3-6 hrs late','7-24 hrs late','24+ hrs late']
bd=pd.cut(D.loc[D['DeliveryStatus']=='Delivered','DelayHours'],bins=bins,labels=labels)
steps.append(save(bd.value_counts().rename_axis('DelayBucket').reset_index(name='Deliveries'),'delay_distribution_buckets',22))
#23
steps.append(save(D.groupby(['Year','MonthNum'],as_index=False).agg(WeightKg=('WeightKg','sum'),Packages=('Packages','sum')).sort_values(['Year','MonthNum']),'weight_shipped_by_month',23))
#24
steps.append(save(D.groupby('VehicleType',as_index=False).apply(lambda x: pd.Series({'CostPerKmUsd': x['OpsCostUsd'].sum()/x['DistanceKm'].sum() if x['DistanceKm'].sum() else np.nan})).reset_index().sort_values('CostPerKmUsd',ascending=False),'cost_per_km_by_vehicle_type',24))
#25
steps.append(save(DW.groupby(['Year','MonthNum','MonthName'],as_index=False).agg(InboundPallets=('InboundPallets','sum'),OutboundPallets=('OutboundPallets','sum')).sort_values(['Year','MonthNum']),'warehouse_throughput_monthly',25))
#26
steps.append(save(DW.groupby('WarehouseName',as_index=False).agg(AvgUtilizationPct=('StorageUtilizationPct','mean'),PeakUtilizationPct=('StorageUtilizationPct','max')).sort_values('AvgUtilizationPct',ascending=False),'warehouse_utilization',26))
#27
t=DW.groupby('WarehouseName',as_index=False).agg(LaborHours=('LaborHours','sum'),OrdersPicked=('OrdersPicked','sum')); t['PicksPerLaborHour']=t['OrdersPicked']/t['LaborHours']
steps.append(save(t.sort_values('PicksPerLaborHour',ascending=False),'warehouse_labor_productivity',27))
#28
steps.append(save(DW.groupby('WarehouseName',as_index=False).agg(DowntimeHours=('EquipmentDowntimeHours','sum')).sort_values('DowntimeHours',ascending=False),'equipment_downtime_by_warehouse',28))
#29
steps.append(save(DW.groupby(['Year','MonthNum','MonthName'],as_index=False).agg(OrdersPicked=('OrdersPicked','sum'),LaborHours=('LaborHours','sum')).sort_values(['Year','MonthNum']),'orders_picked_monthly',29))
#30
steps.append(save(DW[DW['StorageUtilizationPct']>=90].sort_values(['StorageUtilizationPct','Date'],ascending=[False,False]).head(15)[['WarehouseName','Date','StorageUtilizationPct','InboundPallets','OutboundPallets']],'high_utilization_days',30))
#31
steps.append(save(D.groupby(['Year','MonthNum'],as_index=False).apply(lambda x: pd.Series({'RevenuePerKmUsd': x['RevenueUsd'].sum()/x['DistanceKm'].sum() if x['DistanceKm'].sum() else np.nan})).reset_index().sort_values(['Year','MonthNum']),'revenue_per_km',31))
#32
steps.append(save(D.groupby(['Year','MonthNum'],as_index=False).apply(lambda x: pd.Series({'CostPerKgUsd': x['OpsCostUsd'].sum()/x['WeightKg'].sum() if x['WeightKg'].sum() else np.nan})).reset_index().sort_values(['Year','MonthNum']),'cost_per_kg',32))
#33
steps.append(save(D.groupby(['Year','MonthNum'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),OpsCostUsd=('OpsCostUsd','sum')).assign(MarginProxyUsd=lambda x:x['RevenueUsd']-x['OpsCostUsd']).sort_values(['Year','MonthNum']),'margin_proxy_by_month',33))
#34
steps.append(save(D.groupby('RouteName',as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),OpsCostUsd=('OpsCostUsd','sum')).assign(MarginProxyUsd=lambda x:x['RevenueUsd']-x['OpsCostUsd']).sort_values('MarginProxyUsd').head(10)[['RouteName','MarginProxyUsd','RevenueUsd']],'worst_routes_by_margin',34))
#35
steps.append(save(D.groupby('RouteName',as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),OpsCostUsd=('OpsCostUsd','sum')).assign(MarginProxyUsd=lambda x:x['RevenueUsd']-x['OpsCostUsd']).sort_values('MarginProxyUsd',ascending=False).head(10)[['RouteName','MarginProxyUsd','RevenueUsd']],'best_routes_by_margin',35))
#36
steps.append(save(D[D['DeliveryStatus']=='Delivered'].groupby('VehicleType',as_index=False).agg(OnTimePct=('OnTime',lambda s:s.mean()*100)).sort_values('OnTimePct',ascending=False),'on_time_by_vehicle_type',36))
#37
wk=D.copy(); wk['DayOfWeek']=wk['ShipDate'].dt.day_name(); wk['IsDelivered']=wk['DeliveryStatus']=='Delivered'
steps.append(save(wk.groupby('DayOfWeek',as_index=False).agg(Deliveries=('DeliveryID','count')).merge(wk[wk['IsDelivered']].groupby('DayOfWeek',as_index=False).agg(OnTimePct=('OnTime',lambda s:s.mean()*100)),on='DayOfWeek',how='left').sort_values('Deliveries',ascending=False),'deliveries_by_weekday',37))
#38
steps.append(save(D.groupby(['Year','MonthNum','Region'],as_index=False).agg(Deliveries=('DeliveryID','count')).sort_values(['Year','MonthNum','Region']),'monthly_deliveries_by_region',38))
#39
steps.append(save(D.groupby(['Year','MonthNum'],as_index=False).agg(FailedDeliveries=('DeliveryStatus',lambda s:(s!='Delivered').sum()),Deliveries=('DeliveryID','count')).sort_values(['Year','MonthNum']),'cancelled_returned_deliveries',39))
#40
ow=DimWarehouse[['WarehouseID','WarehouseName']].rename(columns={'WarehouseID':'OriginWarehouseID','WarehouseName':'OriginWarehouse'})
dw=DimWarehouse[['WarehouseID','WarehouseName']].rename(columns={'WarehouseID':'DestWarehouseID','WarehouseName':'DestWarehouse'})
lanes=D.merge(ow,on='OriginWarehouseID').merge(dw,on='DestWarehouseID')
steps.append(save(lanes.groupby(['OriginWarehouse','DestWarehouse'],as_index=False).agg(Deliveries=('DeliveryID','count'),RevenueUsd=('RevenueUsd','sum')).sort_values('Deliveries',ascending=False).head(10),'top_lanes',40))
#41
steps.append(save(D.groupby('MakeYear',as_index=False).agg(Deliveries=('DeliveryID','count'),AvgMaintenanceCostUsd=('MaintenanceCostUsd','mean')).sort_values('MakeYear'),'fleet_age_vs_maintenance',41))
#42
steps.append(save(D.merge(DimVehicle[['VehicleID','CapacityKg']],on='VehicleID',suffixes=('','_cap')).assign(LoadUtilizationPct=lambda x:x['WeightKg']/x['CapacityKg_cap']*100).groupby('VehicleType',as_index=False).agg(AvgLoadUtilizationPct=('LoadUtilizationPct','mean')).sort_values('AvgLoadUtilizationPct',ascending=False),'capacity_utilization_proxy',42))
#43
steps.append(save(D.groupby(['Region','WarehouseName'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values(['Region','RevenueUsd'],ascending=[True,False]),'warehouse_service_area_revenue',43))
#44
drv=D.groupby('DriverName').filter(lambda x:len(x)>=100).groupby('DriverName',as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),OpsCostUsd=('OpsCostUsd','sum'))
drv['RevenuePerCost']=drv['RevenueUsd']/drv['OpsCostUsd'].replace(0,np.nan)
steps.append(save(drv.sort_values('RevenuePerCost',ascending=False).head(10)[['DriverName','RevenuePerCost']],'driver_efficiency',44))
#45
late_cost=D[(D['DeliveryStatus']=='Delivered')&(D['OnTime']==0)].groupby('RouteName',as_index=False).agg(LateDeliveryOpsCostUsd=('OpsCostUsd','sum')).sort_values('LateDeliveryOpsCostUsd',ascending=False)
steps.append(save(late_cost,'late_delivery_cost_exposure',45))
#46
steps.append(save(pd.DataFrame([{'MissingActualDelivered':int(((F['DeliveryStatus']=='Delivered')&(F['ActualDelivery'].isna())).sum()),'NonPositiveDistance':int((F['DistanceKm']<=0).sum()),'NegativeRevenue':int((F['RevenueUsd']<0).sum())}]),'dq_delivery_validity',46))
#47
steps.append(save(pd.DataFrame([{'RowsCount':len(F),'DistinctDeliveryIDs':int(F['DeliveryID'].nunique()),'OrphanWarehouse':int((~F['WarehouseID'].isin(DimWarehouse['WarehouseID'])).sum())}]),'dq_keys_orphans',47))
#48
steps.append(save(pd.DataFrame([{'Deliveries':len(F),'Delivered':int((F['DeliveryStatus']=='Delivered').sum()),'RevenueUsd':float(F['RevenueUsd'].sum()),'FuelCostUsd':float(F['FuelCostUsd'].sum()),'OpsCostUsd':float(F['OpsCostUsd'].sum()),'OnTimePct':float(F.loc[F['DeliveryStatus']=='Delivered','OnTime'].mean()*100)}]),'kpi_control_totals',48))

# charts
m1=D.groupby(['Year','MonthNum'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),Deliveries=('DeliveryID','count')).sort_values(['Year','MonthNum']); m1['Month']=m1['Year'].astype(str)+'-'+m1['MonthNum'].astype(str).str.zfill(2)
fig,ax1=plt.subplots(); ax1.plot(m1['Month'],m1['RevenueUsd'],color='#0d7a6f',marker='o',label='Revenue'); ax1.set_xticks(m1['Month'][::3]); ax1.tick_params(axis='x',rotation=45); ax1.set_ylabel('Revenue USD'); ax2=ax1.twinx(); ax2.bar(m1['Month'],m1['Deliveries'],alpha=0.2,color='#b26a1f',label='Deliveries'); ax2.set_ylabel('Deliveries'); ax1.set_title('Monthly Revenue and Deliveries'); fig.tight_layout(); fig.savefig(CHARTS/'monthly_revenue_deliveries.png',dpi=170); plt.close(fig)
m2=D[D['DeliveryStatus']=='Delivered'].groupby(['Year','MonthNum'],as_index=False).agg(OnTimePct=('OnTime',lambda s:s.mean()*100)).sort_values(['Year','MonthNum']); m2['Month']=m2['Year'].astype(str)+'-'+m2['MonthNum'].astype(str).str.zfill(2)
fig,ax=plt.subplots(); ax.plot(m2['Month'],m2['OnTimePct'],color='#1d4f82',marker='o'); ax.set_xticks(m2['Month'][::3]); ax.tick_params(axis='x',rotation=45); ax.set_ylabel('On-time %'); ax.set_title('Monthly On-time Delivery Rate'); fig.tight_layout(); fig.savefig(CHARTS/'monthly_ontime.png',dpi=170); plt.close(fig)
m3=D.groupby(['Year','MonthNum'],as_index=False).agg(FuelCostUsd=('FuelCostUsd','sum'),MaintenanceCostUsd=('MaintenanceCostUsd','sum'),TollCostUsd=('TollCostUsd','sum')).sort_values(['Year','MonthNum']); m3['Month']=m3['Year'].astype(str)+'-'+m3['MonthNum'].astype(str).str.zfill(2)
fig,ax=plt.subplots(); ax.plot(m3['Month'],m3['FuelCostUsd'],label='Fuel'); ax.plot(m3['Month'],m3['MaintenanceCostUsd'],label='Maintenance'); ax.plot(m3['Month'],m3['TollCostUsd'],label='Tolls'); ax.set_xticks(m3['Month'][::3]); ax.tick_params(axis='x',rotation=45); ax.legend(); ax.set_title('Monthly Logistics Cost Components'); fig.tight_layout(); fig.savefig(CHARTS/'monthly_costs.png',dpi=170); plt.close(fig)
w=D.groupby('WarehouseName',as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values('RevenueUsd')
fig,ax=plt.subplots(); ax.barh(w['WarehouseName'],w['RevenueUsd'],color='#0d7a6f'); ax.set_title('Revenue by Warehouse'); fig.tight_layout(); fig.savefig(CHARTS/'revenue_by_warehouse.png',dpi=170); plt.close(fig)
ot=D[D['DeliveryStatus']=='Delivered'].groupby('WarehouseName',as_index=False).agg(OnTimePct=('OnTime',lambda s:s.mean()*100)).sort_values('OnTimePct')
fig,ax=plt.subplots(); ax.barh(ot['WarehouseName'],ot['OnTimePct'],color='#b26a1f'); ax.set_title('On-time % by Warehouse'); fig.tight_layout(); fig.savefig(CHARTS/'ontime_by_warehouse.png',dpi=170); plt.close(fig)
rt=D.groupby('RouteName',as_index=False).agg(OpsCostUsd=('OpsCostUsd','sum'),RevenueUsd=('RevenueUsd','sum')); rt['MarginProxyUsd']=rt['RevenueUsd']-rt['OpsCostUsd']; rt=rt.sort_values('MarginProxyUsd').head(10)
fig,ax=plt.subplots(); ax.barh(rt['RouteName'],rt['MarginProxyUsd'],color='#7b3f00'); ax.set_title('Bottom 10 Routes by Margin Proxy'); fig.tight_layout(); fig.savefig(CHARTS/'worst_routes_margin.png',dpi=170); plt.close(fig)

(OUT/'summary.json').write_text(json.dumps({'summary':summary,'results':steps}, indent=2), encoding='utf-8')
print('rows',len(F),'results',len(steps))
