from __future__ import annotations
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; OUT=ROOT/'outputs'; RES=OUT/'results'; CHARTS=OUT/'charts'
for d in [RES,CHARTS]: d.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'figure.figsize':(10,5.2),'axes.grid':True,'grid.alpha':0.18,'axes.spines.top':False,'axes.spines.right':False,'font.size':10})

def read(n): return pd.read_csv(DATA/f'{n}.csv')
DimDate=read('DimDate'); DimRegion=read('DimRegion'); DimPlan=read('DimPlan'); DimSubscriber=read('DimSubscriber')
F=read('FactSubscriberMonthly'); N=read('FactNetworkDaily')
F['MonthStart']=pd.to_datetime(F['MonthStart']); F['Year']=F['MonthStart'].dt.year; F['MonthNum']=F['MonthStart'].dt.month; F['MonthName']=F['MonthStart'].dt.strftime('%b')
N['FullDate']=pd.to_datetime(N['FullDate']); N['Year']=N['FullDate'].dt.year; N['MonthNum']=N['FullDate'].dt.month
D=F.merge(DimPlan,on='PlanID',suffixes=('','_Plan')).merge(DimRegion,on='RegionID').merge(DimSubscriber[['SubscriberID','SubscriberCode','Segment','JoinDate']],on='SubscriberID')
DN=N.merge(DimRegion,on='RegionID')

summary={'subscribers':int(F['SubscriberID'].nunique()),'subscriber_months':int(len(F)),'revenue':float(F['RevenueUsd'].sum()),'arpu':float(F['ARPUUsd'].mean()),'churned':int(F['ChurnFlag'].sum()),'churn_rate_pct':float(F['ChurnFlag'].mean()*100),'avg_data_usage_gb':float(F['DataUsageGb'].mean()),'avg_availability_pct':float(N['AvailabilityPct'].mean()),'dq_issues':int(F['SubscriberID'].isna().sum() + (F['RevenueUsd']<0).sum() + (F['DataUsageGb']<0).sum() + (~F['SubscriberID'].isin(DimSubscriber['SubscriberID'])).sum() + (~F['PlanID'].isin(DimPlan['PlanID'])).sum())}

steps=[]
def save(df,name,step): p=RES/f'q{step:02d}_{name}.csv'; df.to_csv(p,index=False); steps.append({'step':step,'name':name,'file':str(p.relative_to(ROOT)),'rows':len(df)}); return df

m=D.groupby(['Year','MonthNum','MonthName'],as_index=False)
save(m.agg(ActiveSubscribers=('SubscriberID','nunique'),ChurnedSubscribers=('ChurnFlag','sum'),ChurnRatePct=('ChurnFlag',lambda s:s.mean()*100)).sort_values(['Year','MonthNum']),'monthly_active_subscribers_churn',1)
save(m.agg(RevenueUsd=('RevenueUsd','sum'),ARPUUsd=('ARPUUsd','mean')).sort_values(['Year','MonthNum']),'monthly_revenue_arpu',2)
save(m.agg(DataUsageGb=('DataUsageGb','sum'),AvgDataUsageGb=('DataUsageGb','mean')).sort_values(['Year','MonthNum']),'monthly_data_usage',3)
save(D.groupby('PlanName',as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),SubscriberMonths=('SubscriberID','count'),ARPUUsd=('ARPUUsd','mean')).sort_values('RevenueUsd',ascending=False),'revenue_by_plan',4)
save(D.groupby('PlanName',as_index=False).agg(Churned=('ChurnFlag','sum'),SubscriberMonths=('SubscriberID','count'),ChurnRatePct=('ChurnFlag',lambda s:s.mean()*100)).sort_values('ChurnRatePct',ascending=False),'churn_rate_by_plan',5)
save(D.groupby(['Region','City'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),Subscribers=('SubscriberID','nunique')).sort_values('RevenueUsd',ascending=False),'revenue_by_region',6)
save(D.groupby('Region',as_index=False).agg(Churned=('ChurnFlag','sum'),SubscriberMonths=('SubscriberID','count'),ChurnRatePct=('ChurnFlag',lambda s:s.mean()*100)).sort_values('ChurnRatePct',ascending=False),'churn_by_region',7)
save(D.groupby('PlanName',as_index=False).agg(AvgDataUsageGb=('DataUsageGb','mean'),TotalDataUsageGb=('DataUsageGb','sum')).sort_values('AvgDataUsageGb',ascending=False),'data_usage_by_plan',8)
save(D.groupby('PlanName',as_index=False).agg(AvgVoiceMins=('VoiceMins','mean'),AvgSMS=('SMS','mean')).sort_values('AvgVoiceMins',ascending=False),'voice_sms_by_plan',9)
save(D.groupby(['Year','MonthNum','Region'],as_index=False).agg(Outages=('NetworkOutageCount','sum'),Tickets=('SupportTickets','sum')).sort_values(['Year','MonthNum','Region']),'outages_tickets_by_region_month',10)
save(D.groupby('PlanName',as_index=False).agg(Tickets=('SupportTickets','sum'),AvgTicketsPerSubMonth=('SupportTickets','mean')).sort_values('Tickets',ascending=False),'support_tickets_by_plan',11)
save(D.groupby('Segment',as_index=False).agg(ARPUUsd=('ARPUUsd','mean'),RevenueUsd=('RevenueUsd','sum'),Subscribers=('SubscriberID','nunique')).sort_values('RevenueUsd',ascending=False),'arpu_by_segment',12)
save(D.groupby('Segment',as_index=False).agg(Churned=('ChurnFlag','sum'),ChurnRatePct=('ChurnFlag',lambda s:s.mean()*100)).sort_values('ChurnRatePct',ascending=False),'churn_by_segment',13)
save(D.groupby(['SubscriberCode','PlanName'],as_index=False).agg(DataUsageGb=('DataUsageGb','sum'),RevenueUsd=('RevenueUsd','sum')).sort_values('DataUsageGb',ascending=False).head(20),'high_usage_subscribers',14)
save(D[D['ChurnFlag']==1].groupby('PlanName',as_index=False).agg(ChurnedSubscribers=('SubscriberID','nunique')).sort_values('ChurnedSubscribers',ascending=False),'churned_subscribers_by_plan',15)
save(D.groupby('Region',as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values('RevenueUsd',ascending=False),'revenue_contribution_region',16)
save(DN.groupby(['Year','MonthNum','Region'],as_index=False).agg(AvgAvailabilityPct=('AvailabilityPct','mean')).sort_values(['Year','MonthNum','Region']),'monthly_availability_by_region',17)
save(DN.groupby('Region',as_index=False).agg(AvgLatencyMs=('AvgLatencyMs','mean'),AvgPacketLossPct=('PacketLossPct','mean')).sort_values('AvgLatencyMs',ascending=False),'latency_packetloss_by_region',18)
save(DN.groupby('Region',as_index=False).agg(DroppedCalls=('DroppedCalls','sum'),AvgAvailabilityPct=('AvailabilityPct','mean')).sort_values('DroppedCalls',ascending=False),'dropped_calls_by_region',19)
save(DN.sort_values(['AvailabilityPct','PacketLossPct'],ascending=[True,False]).head(15)[['FullDate','Region','AvailabilityPct','AvgLatencyMs','PacketLossPct']],'worst_availability_days',20)
save(DN.groupby(['Year','MonthNum'],as_index=False).agg(DroppedCalls=('DroppedCalls','sum')).sort_values(['Year','MonthNum']),'monthly_dropped_calls',21)
save(DN.groupby(['Year','MonthNum'],as_index=False).agg(AvgAvailabilityPct=('AvailabilityPct','mean'),AvgLatencyMs=('AvgLatencyMs','mean')).sort_values(['Year','MonthNum']),'availability_trend_monthly',22)
save(DN.groupby(['Year','MonthNum'],as_index=False).agg(AvgPacketLossPct=('PacketLossPct','mean')).sort_values(['Year','MonthNum']),'packet_loss_trend_monthly',23)
save(D.groupby(['Year','MonthNum'],as_index=False).agg(Outages=('NetworkOutageCount','sum'),Churned=('ChurnFlag','sum')).sort_values(['Year','MonthNum']),'outages_vs_churn_monthly',24)
save(D.groupby(['Year','MonthNum'],as_index=False).agg(Tickets=('SupportTickets','sum'),Churned=('ChurnFlag','sum')).sort_values(['Year','MonthNum']),'tickets_vs_churn_monthly',25)
save(D.groupby('SubscriberCode',as_index=False).agg(Tickets=('SupportTickets','sum'),Outages=('NetworkOutageCount','sum'),Churned=('ChurnFlag','max')).sort_values('Tickets',ascending=False).head(20),'high_ticket_subscribers',26)
save(D.groupby(['Year','MonthNum','PlanName'],as_index=False).agg(ARPUUsd=('ARPUUsd','mean')).sort_values(['Year','MonthNum','PlanName']),'arpu_trend_by_plan',27)
DimSubscriber['JoinDate']=pd.to_datetime(DimSubscriber['JoinDate'])
save(DimSubscriber.assign(JoinMonth=DimSubscriber['JoinDate'].dt.to_period('M').dt.to_timestamp()).groupby('JoinMonth',as_index=False).agg(NewSubscribers=('SubscriberID','count')).sort_values('JoinMonth'),'subscriber_growth_by_join_month',28)
save(D.assign(Status=np.where(D['ChurnFlag']==1,'Churned month','Retained month')).groupby('Status',as_index=False).agg(SubscriberMonths=('SubscriberID','count'),RevenueUsd=('RevenueUsd','sum'),ARPUUsd=('ARPUUsd','mean')),'churned_vs_retained_revenue',29)
save(D.assign(Overage=(D['DataUsageGb']>D['DataAllowanceGb']).astype(int)).groupby('PlanName',as_index=False).agg(OverageSubMonths=('Overage','sum'),SubscriberMonths=('SubscriberID','count')).sort_values('OverageSubMonths',ascending=False),'usage_overage_proxy_by_plan',30)
save(D.groupby('Region',as_index=False).agg(RevenuePerSubMonth=('RevenueUsd','mean')).sort_values('RevenuePerSubMonth',ascending=False),'region_revenue_per_submonth',31)
save(D.groupby(['City','Region'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values('RevenueUsd',ascending=False),'top_cities_by_revenue',32)
save(DN.groupby('Region',as_index=False).agg(AvgAvailabilityPct=('AvailabilityPct','mean'),AvgLatencyMs=('AvgLatencyMs','mean'),AvgPacketLossPct=('PacketLossPct','mean')).sort_values('AvgAvailabilityPct',ascending=False),'service_quality_score_proxy_by_region',33)
save(D.groupby(['Year','MonthNum'],as_index=False).agg(ChurnedSubscribers=('ChurnFlag','sum')).sort_values(['Year','MonthNum']),'monthly_churn_count',34)
cm=D.groupby(['Year','MonthNum'],as_index=False).agg(ChurnedSubscribers=('ChurnFlag','sum')).sort_values(['Year','MonthNum']); cm['CumulativeChurn']=cm['ChurnedSubscribers'].cumsum(); save(cm[['Year','MonthNum','CumulativeChurn']],'cumulative_churn',35)
save(D.groupby(['Year','MonthNum','PlanName'],as_index=False).agg(SubscriberMonths=('SubscriberID','count')).sort_values(['Year','MonthNum','PlanName']),'plan_mix_by_month',36)
save(D.groupby(['Year','MonthNum','Segment'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values(['Year','MonthNum','Segment']),'revenue_by_month_segment',37)
bins=[-1,10,30,60,100,10_000]; labels=['<10 GB','10-29 GB','30-59 GB','60-99 GB','100+ GB']
save(pd.cut(D['DataUsageGb'],bins=bins,labels=labels).value_counts().rename_axis('UsageBucket').reset_index(name='SubscriberMonths'),'data_usage_distribution_buckets',38)
D['RiskBucket']=np.where((D['SupportTickets']>=2)|(D['NetworkOutageCount']>=2),'High risk',np.where((D['SupportTickets']==1)|(D['NetworkOutageCount']==1),'Medium risk','Low risk'))
save(D.groupby('RiskBucket',as_index=False).agg(SubscriberMonths=('SubscriberID','count'),Churned=('ChurnFlag','sum'),ChurnRatePct=('ChurnFlag',lambda s:s.mean()*100)).sort_values('ChurnRatePct',ascending=False),'churn_risk_proxy',39)
save(D.groupby('Region',as_index=False).agg(AvgOutages=('NetworkOutageCount','mean'),ChurnRatePct=('ChurnFlag',lambda s:s.mean()*100)).sort_values('ChurnRatePct',ascending=False),'region_availability_vs_churn',40)
save(D.groupby(['Year','MonthNum','MonthName'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values('RevenueUsd',ascending=False).head(10),'best_revenue_months',41)
save(D.groupby(['Year','MonthNum','MonthName'],as_index=False).agg(Churned=('ChurnFlag','sum'),ChurnRatePct=('ChurnFlag',lambda s:s.mean()*100)).sort_values('ChurnRatePct',ascending=False).head(10),'worst_churn_months',42)
save(DN.groupby('Region',as_index=False).agg(AvgPacketLossPct=('PacketLossPct','mean'),AvgLatencyMs=('AvgLatencyMs','mean')).sort_values('AvgPacketLossPct',ascending=False).head(10),'network_worst_regions_packet_loss',43)
life=F.groupby('SubscriberID',as_index=False).agg(Mths=('SubscriberID','count')).merge(DimSubscriber[['SubscriberID','Segment']],on='SubscriberID')
save(life.groupby('Segment',as_index=False).agg(AvgMonths=('Mths','mean')).sort_values('AvgMonths',ascending=False),'customer_lifetime_months_proxy',44)
save(D.groupby(['Region','PlanName'],as_index=False).agg(ARPUUsd=('ARPUUsd','mean')).sort_values(['Region','ARPUUsd'],ascending=[True,False]),'arpu_by_region_plan',45)
save(pd.DataFrame([{'NullSubscriber':int(F['SubscriberID'].isna().sum()),'NegativeRevenue':int((F['RevenueUsd']<0).sum()),'NegativeUsage':int((F['DataUsageGb']<0).sum())}]),'dq_null_invalid',46)
save(pd.DataFrame([{'OrphanSubscriber':int((~F['SubscriberID'].isin(DimSubscriber['SubscriberID'])).sum()),'OrphanPlan':int((~F['PlanID'].isin(DimPlan['PlanID'])).sum())}]),'dq_orphans',47)
save(pd.DataFrame([{'SubscriberMonths':len(F),'Subscribers':int(F['SubscriberID'].nunique()),'RevenueUsd':float(F['RevenueUsd'].sum()),'ARPUUsd':float(F['ARPUUsd'].mean()),'Churned':int(F['ChurnFlag'].sum()),'ChurnRatePct':float(F['ChurnFlag'].mean()*100)}]),'kpi_control_totals',48)

# charts
m1=D.groupby(['Year','MonthNum'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),Churned=('ChurnFlag','sum')).sort_values(['Year','MonthNum']); m1['Month']=m1['Year'].astype(str)+'-'+m1['MonthNum'].astype(str).str.zfill(2)
fig,ax1=plt.subplots(); ax1.plot(m1['Month'],m1['RevenueUsd'],color='#0d7a6f',marker='o'); ax1.set_xticks(m1['Month'][::3]); ax1.tick_params(axis='x',rotation=45); ax1.set_ylabel('Revenue USD'); ax2=ax1.twinx(); ax2.bar(m1['Month'],m1['Churned'],alpha=0.25,color='#b26a1f'); ax2.set_ylabel('Churned'); ax1.set_title('Monthly Revenue and Churn'); fig.tight_layout(); fig.savefig(CHARTS/'monthly_revenue_churn.png',dpi=170); plt.close(fig)
m2=DN.groupby(['Year','MonthNum'],as_index=False).agg(AvgAvailabilityPct=('AvailabilityPct','mean'),AvgLatencyMs=('AvgLatencyMs','mean')).sort_values(['Year','MonthNum']); m2['Month']=m2['Year'].astype(str)+'-'+m2['MonthNum'].astype(str).str.zfill(2)
fig,ax1=plt.subplots(); ax1.plot(m2['Month'],m2['AvgAvailabilityPct'],color='#1d4f82',marker='o'); ax1.set_xticks(m2['Month'][::3]); ax1.tick_params(axis='x',rotation=45); ax1.set_ylabel('Availability %'); ax2=ax1.twinx(); ax2.plot(m2['Month'],m2['AvgLatencyMs'],color='#7b3f00',marker='s'); ax2.set_ylabel('Latency ms'); ax1.set_title('Network Availability and Latency Trend'); fig.tight_layout(); fig.savefig(CHARTS/'network_availability_latency.png',dpi=170); plt.close(fig)
p=D.groupby('PlanName',as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values('RevenueUsd'); fig,ax=plt.subplots(); ax.barh(p['PlanName'],p['RevenueUsd'],color='#0d7a6f'); ax.set_title('Revenue by Plan'); fig.tight_layout(); fig.savefig(CHARTS/'revenue_by_plan.png',dpi=170); plt.close(fig)
c=D.groupby('PlanName',as_index=False).agg(ChurnRatePct=('ChurnFlag',lambda s:s.mean()*100)).sort_values('ChurnRatePct'); fig,ax=plt.subplots(); ax.barh(c['PlanName'],c['ChurnRatePct'],color='#b26a1f'); ax.set_title('Churn Rate by Plan'); fig.tight_layout(); fig.savefig(CHARTS/'churn_by_plan.png',dpi=170); plt.close(fig)
r=D.groupby('Region',as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values('RevenueUsd'); fig,ax=plt.subplots(); ax.barh(r['Region'],r['RevenueUsd'],color='#5b6672'); ax.set_title('Revenue by Region'); fig.tight_layout(); fig.savefig(CHARTS/'revenue_by_region.png',dpi=170); plt.close(fig)
risk=D.groupby('RiskBucket',as_index=False).agg(ChurnRatePct=('ChurnFlag',lambda s:s.mean()*100)).sort_values('ChurnRatePct'); fig,ax=plt.subplots(); ax.barh(risk['RiskBucket'],risk['ChurnRatePct'],color='#7b3f00'); ax.set_title('Churn Rate by Risk Proxy'); fig.tight_layout(); fig.savefig(CHARTS/'churn_risk_proxy.png',dpi=170); plt.close(fig)

(OUT/'summary.json').write_text(json.dumps({'summary':summary,'results':steps}, indent=2), encoding='utf-8')
print('rows',len(F),'results',len(steps))
