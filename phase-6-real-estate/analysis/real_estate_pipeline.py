from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
OUT = ROOT / 'outputs'
RES = OUT / 'results'
CHARTS = OUT / 'charts'
for d in (RES, CHARTS): d.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'figure.facecolor':'#FBF8F2','axes.facecolor':'#FBF8F2','axes.edgecolor':'#DDD6C8','axes.labelcolor':'#2B2620','text.color':'#2B2620','xtick.color':'#5A534A','ytick.color':'#5A534A','font.family':'DejaVu Sans','axes.titlesize':12,'axes.titleweight':'bold'})
OCHRE='#B86B3A'; TEAL='#1F6F66'; SLATE='#4C6472'; GOLD='#C89B4A'; RED='#B4554A'; GRID='#E7E1D6'

def save(step,name,df):
    path=RES/f'q{step:02d}_{name}.csv'; df.to_csv(path,index=False); return {'step':step,'name':name,'file':str(path.relative_to(ROOT)),'rows':int(len(df))}

def money(s): return pd.to_numeric(s, errors='coerce').fillna(0.0)

def load_data():
    d={n:pd.read_csv(DATA/f'{n}.csv') for n in ['DimDate','DimLocation','DimAgent','DimProperty','FactListing','FactSale','FactExpense','FactTransactionCost']}
    for c in ['ListPrice']: d['FactListing'][c]=money(d['FactListing'][c])
    d['FactListing']['ListDate']=pd.to_datetime(d['FactListing']['ListDate'])
    d['FactSale']['SalePrice']=money(d['FactSale']['SalePrice'])
    d['FactSale']['CloseDate']=pd.to_datetime(d['FactSale']['CloseDate'])
    d['FactSale']['ContractDate']=pd.to_datetime(d['FactSale']['ContractDate'])
    d['FactExpense']['Amount']=money(d['FactExpense']['Amount'])
    d['FactExpense']['ExpenseDate']=pd.to_datetime(d['FactExpense']['ExpenseDate'])
    d['FactTransactionCost']['Amount']=money(d['FactTransactionCost']['Amount'])
    d['DimProperty']['SquareFeet']=pd.to_numeric(d['DimProperty']['SquareFeet'],errors='coerce')
    d['DimProperty']['Bedrooms']=pd.to_numeric(d['DimProperty']['Bedrooms'],errors='coerce')
    d['DimProperty']['Bathrooms']=pd.to_numeric(d['DimProperty']['Bathrooms'],errors='coerce')
    d['DimProperty']['GarageSpaces']=pd.to_numeric(d['DimProperty']['GarageSpaces'],errors='coerce')
    d['DimProperty']['YearBuilt']=pd.to_numeric(d['DimProperty']['YearBuilt'],errors='coerce')
    d['DimProperty']['HasPool']=pd.to_numeric(d['DimProperty']['HasPool'],errors='coerce').fillna(0).astype(int)
    d['DimDate']['FullDate']=pd.to_datetime(d['DimDate']['FullDate'])
    return d

def build_sales(d):
    s=d['FactSale'].merge(d['FactListing'][['ListingID','PropertyID','AgentID','ListDate','ListPrice','DaysOnMarket','Status','ListSource']],on='ListingID',how='left')
    s=s.merge(d['DimProperty'],on='PropertyID',how='left',suffixes=('','_p'))
    s=s.merge(d['DimLocation'],on='LocationID',how='left')
    s=s.merge(d['DimAgent'],on='AgentID',how='left')
    tc=d['FactTransactionCost'].groupby('SaleID',as_index=False)['Amount'].sum().rename(columns={'Amount':'TransactionCosts'})
    s=s.merge(tc,on='SaleID',how='left'); s['TransactionCosts']=s['TransactionCosts'].fillna(0)
    pe=d['FactExpense'].groupby('PropertyID',as_index=False)['Amount'].sum().rename(columns={'Amount':'PropertyExpenseTotal'})
    sc=s.groupby('PropertyID').size().rename('SalesForProperty').reset_index()
    s=s.merge(pe,on='PropertyID',how='left').merge(sc,on='PropertyID',how='left')
    s['PropertyExpenseTotal']=s['PropertyExpenseTotal'].fillna(0); s['SalesForProperty']=s['SalesForProperty'].fillna(1)
    s['AllocPropertyExpense']=s['PropertyExpenseTotal']/s['SalesForProperty']
    s['GrossProfit']=s['SalePrice']-s['TransactionCosts']-s['AllocPropertyExpense']
    s['MarginPct']=(s['GrossProfit']/s['SalePrice'].replace(0,np.nan))*100
    s['PricePerSqFt']=s['SalePrice']/s['SquareFeet'].replace(0,np.nan)
    s['SaleToListPct']=(s['SalePrice']/s['ListPrice'].replace(0,np.nan))*100
    s['CloseMonth']=s['CloseDate'].dt.to_period('M').dt.to_timestamp()
    s['MonthLabel']=s['CloseDate'].dt.strftime('%b %Y')
    s['QuarterLabel']='Q'+s['CloseDate'].dt.quarter.astype(str)+' '+s['CloseDate'].dt.year.astype(str)
    s['Year']=s['CloseDate'].dt.year
    s['Quarter']=s['CloseDate'].dt.quarter
    s['Weekday']=s['CloseDate'].dt.day_name()
    s['WeekdayNum']=s['CloseDate'].dt.dayofweek
    s['PropertyAge']=(s['CloseDate'].dt.year - s['YearBuilt']).clip(lower=0)
    return s

def charts(monthly,pareto,loc,ptype,margin_band,dq):
    fig,ax=plt.subplots(figsize=(10,4.2))
    ax.plot(monthly['MonthStart'],monthly['Revenue'],color=OCHRE,linewidth=2,label='Revenue')
    ax.plot(monthly['MonthStart'],monthly['GrossProfit'],color=TEAL,linewidth=2,label='Gross profit')
    ax.set_title('Monthly revenue and gross profit'); ax.grid(axis='y',color=GRID); ax.legend(frameon=False)
    for t in ax.get_xticklabels(): t.set_rotation(45); t.set_ha('right')
    fig.tight_layout(); p1=CHARTS/'monthly_revenue_profit.png'; fig.savefig(p1,dpi=160); plt.close(fig)

    fig,ax1=plt.subplots(figsize=(10,4.2))
    ax1.bar(monthly['MonthStart'],monthly['Revenue']/1e6,color=OCHRE,alpha=0.8,label='Revenue ($m)')
    ax2=ax1.twinx(); roll=monthly['Revenue'].rolling(3,min_periods=1).mean()/1e6
    ax2.plot(monthly['MonthStart'],roll,color=SLATE,linewidth=2,label='3-mo rolling avg')
    ax1.set_title('Revenue with 3-month rolling average'); ax1.grid(axis='y',color=GRID)
    ax1.set_ylabel('Revenue ($m)'); ax2.set_ylabel('Rolling avg ($m)')
    for t in ax1.get_xticklabels(): t.set_rotation(45); t.set_ha('right')
    fig.tight_layout(); p2=CHARTS/'rolling_revenue.png'; fig.savefig(p2,dpi=160); plt.close(fig)

    # YoY by month number
    y=monthly.copy(); y['Year']=y['MonthStart'].dt.year; y['Month']=y['MonthStart'].dt.month
    piv=y.pivot_table(index='Month',columns='Year',values='Revenue',aggfunc='sum').fillna(0)
    fig,ax=plt.subplots(figsize=(10,4.2))
    for yr,col in [(2023,OCHRE),(2024,TEAL),(2025,SLATE)]:
        if yr in piv.columns: ax.plot(piv.index,piv[yr]/1e6,marker='o',linewidth=2,color=col,label=str(yr))
    ax.set_title('Year-over-year monthly revenue'); ax.set_xlabel('Month'); ax.set_ylabel('Revenue ($m)'); ax.grid(axis='y',color=GRID); ax.legend(frameon=False)
    fig.tight_layout(); p3=CHARTS/'yoy_revenue.png'; fig.savefig(p3,dpi=160); plt.close(fig)

    fig,ax1=plt.subplots(figsize=(10,4.2))
    ax1.bar(pareto['Neighborhood'],pareto['Revenue']/1e6,color=TEAL)
    ax2=ax1.twinx(); ax2.plot(pareto['Neighborhood'],pareto['CumulativePct'],color=OCHRE,marker='o',linewidth=2)
    ax2.axhline(80,color=RED,linestyle='--',linewidth=1)
    ax1.set_title('Neighborhood revenue Pareto'); ax1.set_ylabel('Revenue ($m)'); ax2.set_ylabel('Cumulative %')
    for t in ax1.get_xticklabels(): t.set_rotation(35); t.set_ha('right')
    fig.tight_layout(); p4=CHARTS/'pareto_neighborhood.png'; fig.savefig(p4,dpi=160); plt.close(fig)

    fig,ax=plt.subplots(figsize=(8.5,4))
    ax.bar(loc['City'],loc['GrossProfit']/1e6,color=OCHRE)
    ax.set_title('Gross profit by city'); ax.set_ylabel('Gross profit ($m)'); ax.grid(axis='y',color=GRID)
    fig.tight_layout(); p5=CHARTS/'profit_by_city.png'; fig.savefig(p5,dpi=160); plt.close(fig)

    fig,ax=plt.subplots(figsize=(8.5,4))
    ax.bar(ptype['PropertyType'],ptype['AvgSalePrice']/1000,color=SLATE)
    ax.set_title('Average sale price by property type'); ax.set_ylabel('Avg sale price ($k)'); ax.grid(axis='y',color=GRID)
    fig.tight_layout(); p6=CHARTS/'avg_price_property_type.png'; fig.savefig(p6,dpi=160); plt.close(fig)

    return {'chart_monthly_revenue_profit':str(p1.relative_to(ROOT)),'chart_rolling_revenue':str(p2.relative_to(ROOT)),'chart_yoy_revenue':str(p3.relative_to(ROOT)),'chart_pareto_neighborhood':str(p4.relative_to(ROOT)),'chart_profit_by_city':str(p5.relative_to(ROOT)),'chart_avg_price_property_type':str(p6.relative_to(ROOT))}

def main():
    d=load_data(); s=build_sales(d); listings=d['FactListing'].merge(d['DimProperty'],on='PropertyID',how='left').merge(d['DimLocation'],on='LocationID',how='left').merge(d['DimAgent'],on='AgentID',how='left')
    listings['ListDate']=pd.to_datetime(listings['ListDate'])
    results=[]
    # 1 monthly revenue trend
    q1=s.groupby(['CloseMonth','MonthLabel'],as_index=False).agg(Revenue=('SalePrice','sum'),Sales=('SaleID','count'),GrossProfit=('GrossProfit','sum'),AvgSalePrice=('SalePrice','mean'),AvgDOM=('DaysOnMarket','mean')).rename(columns={'CloseMonth':'MonthStart'}).sort_values('MonthStart')
    results.append(save(1,'monthly_revenue_trend',q1))
    # 2 monthly profit trend
    q2=q1[['MonthStart','MonthLabel','Revenue','GrossProfit']].copy(); q2['MarginPct']=(q2['GrossProfit']/q2['Revenue']*100).round(2); results.append(save(2,'monthly_profit_trend',q2))
    # 3 rolling 3 month
    q3=q1[['MonthStart','MonthLabel','Revenue']].copy(); q3['Rolling3MoRevenue']=q3['Revenue'].rolling(3,min_periods=1).mean().round(2); q3['Rolling3MoSales']=q1['Sales'].rolling(3,min_periods=1).mean().round(2); results.append(save(3,'rolling_3mo_revenue',q3))
    # 4 yoy monthly
    q4=q1.copy(); q4['Year']=q4['MonthStart'].dt.year; q4['MonthNum']=q4['MonthStart'].dt.month; q4=q4[['Year','MonthNum','MonthLabel','Revenue','Sales','GrossProfit']]; results.append(save(4,'yoy_monthly_performance',q4))
    # 5 price by property type
    q5=s.groupby('PropertyType',as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),AvgSalePrice=('SalePrice','mean'),MedianSalePrice=('SalePrice','median'),AvgPricePerSqFt=('PricePerSqFt','mean')).sort_values('Revenue',ascending=False); results.append(save(5,'avg_price_by_property_type',q5))
    # 6 revenue by city
    grp=['City'] + (['Region'] if 'Region' in s.columns else [])
    q6=s.groupby(grp,as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),AvgSalePrice=('SalePrice','mean'),GrossProfit=('GrossProfit','sum')).sort_values('Revenue',ascending=False); results.append(save(6,'revenue_by_city',q6))
    # 7 revenue by neighborhood
    q7=s.groupby(['City','Neighborhood'],as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),AvgSalePrice=('SalePrice','mean'),GrossProfit=('GrossProfit','sum')).sort_values('Revenue',ascending=False); results.append(save(7,'revenue_by_neighborhood',q7))
    # 8 agent performance
    grp=['AgentName'] + (['Region'] if 'Region' in s.columns else [])
    q8=s.groupby(grp,as_index=False).agg(ClosedSales=('SaleID','count'),Revenue=('SalePrice','sum'),GrossProfit=('GrossProfit','sum'),AvgSalePrice=('SalePrice','mean'),AvgDOM=('DaysOnMarket','mean')).sort_values('GrossProfit',ascending=False); results.append(save(8,'agent_performance',q8))
    # 9 agent ranking
    q9=q8.copy(); q9['ProfitRank']=q9['GrossProfit'].rank(ascending=False,method='dense').astype(int); q9=q9.sort_values(['ProfitRank','GrossProfit'],ascending=[True,False]); results.append(save(9,'agent_ranking',q9))
    # 10 agent sale-to-list
    q10=s.groupby('AgentName',as_index=False).agg(Sales=('SaleID','count'),AvgSaleToListPct=('SaleToListPct','mean'),AvgListPrice=('ListPrice','mean'),AvgSalePrice=('SalePrice','mean')).sort_values('AvgSaleToListPct',ascending=False); results.append(save(10,'agent_sale_to_list',q10))
    # 11 sale-to-list by property type
    q11=s.groupby('PropertyType',as_index=False).agg(Sales=('SaleID','count'),AvgSaleToListPct=('SaleToListPct','mean'),AvgDOM=('DaysOnMarket','mean')).sort_values('AvgSaleToListPct',ascending=False); results.append(save(11,'sale_to_list_by_property_type',q11))
    # 12 sale-to-list by city
    q12=s.groupby('City',as_index=False).agg(Sales=('SaleID','count'),AvgSaleToListPct=('SaleToListPct','mean'),AvgDOM=('DaysOnMarket','mean')).sort_values('AvgSaleToListPct',ascending=False); results.append(save(12,'sale_to_list_by_city',q12))
    # 13 DOM by property type
    q13=s.groupby('PropertyType',as_index=False).agg(Sales=('SaleID','count'),AvgDOM=('DaysOnMarket','mean'),MedianDOM=('DaysOnMarket','median'),MinDOM=('DaysOnMarket','min'),MaxDOM=('DaysOnMarket','max')).sort_values('AvgDOM',ascending=False); results.append(save(13,'dom_by_property_type',q13))
    # 14 DOM by city
    q14=s.groupby('City',as_index=False).agg(Sales=('SaleID','count'),AvgDOM=('DaysOnMarket','mean'),MedianDOM=('DaysOnMarket','median')).sort_values('AvgDOM',ascending=False); results.append(save(14,'dom_by_city',q14))
    # 15 DOM by agent
    q15=s.groupby('AgentName',as_index=False).agg(Sales=('SaleID','count'),AvgDOM=('DaysOnMarket','mean'),MedianDOM=('DaysOnMarket','median')).sort_values('AvgDOM'); results.append(save(15,'dom_by_agent',q15))
    # 16 price band
    bins=[0,300000,600000,1000000,np.inf]; labels=['<$300k','$300k-$599k','$600k-$999k','$1m+']
    s['PriceBand']=pd.cut(s['SalePrice'],bins=bins,labels=labels,right=False)
    q16=s.groupby('PriceBand',observed=True,as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),AvgDOM=('DaysOnMarket','mean'),AvgMarginPct=('MarginPct','mean')); results.append(save(16,'price_band_distribution',q16))
    # 17 listing status
    q17=listings.groupby('Status',as_index=False).agg(Listings=('ListingID','count'),TotalListValue=('ListPrice','sum'),AvgListPrice=('ListPrice','mean')); total=len(listings); q17['SharePct']=(q17['Listings']/total*100).round(2); results.append(save(17,'listing_status_funnel',q17))
    # 18 listing conversion by source
    q18=listings.groupby('ListSource',as_index=False).agg(Listings=('ListingID','count'),SoldListings=('Status',lambda x:(x=='Sold').sum())); q18['SoldRatePct']=(q18['SoldListings']/q18['Listings']*100).round(2); q18=q18.sort_values('SoldListings',ascending=False); results.append(save(18,'listing_source_conversion',q18))
    # 19 monthly listing volume
    q19=listings.copy(); q19['MonthStart']=q19['ListDate'].dt.to_period('M').dt.to_timestamp(); q19['MonthLabel']=q19['ListDate'].dt.strftime('%b %Y')
    q19=q19.groupby(['MonthStart','MonthLabel'],as_index=False).agg(Listings=('ListingID','count'),SoldListings=('Status',lambda x:(x=='Sold').sum()),AvgListPrice=('ListPrice','mean')).sort_values('MonthStart'); results.append(save(19,'monthly_listing_volume',q19))
    # 20 monthly close volume
    q20=s.groupby(['CloseMonth','MonthLabel'],as_index=False).agg(ClosedSales=('SaleID','count'),Revenue=('SalePrice','sum'),AvgSalePrice=('SalePrice','mean')).rename(columns={'CloseMonth':'MonthStart'}).sort_values('MonthStart'); results.append(save(20,'monthly_close_volume',q20))
    # 21 active inventory snapshot
    active=listings[listings['Status']=='Active'].copy(); today=pd.Timestamp('2025-12-31')
    q21=active.groupby(['City','PropertyType'],as_index=False).agg(ActiveListings=('ListingID','count'),AvgListPrice=('ListPrice','mean'),TotalListValue=('ListPrice','sum'))
    age=(today-active['ListDate']).dt.days
    q21b=active.assign(AgeDays=age).groupby(['City','PropertyType'],as_index=False)['AgeDays'].mean().rename(columns={'AgeDays':'AvgAgeDays'})
    q21=q21.merge(q21b,on=['City','PropertyType'],how='left').sort_values(['City','ActiveListings'],ascending=[True,False]); results.append(save(21,'active_inventory_snapshot',q21))
    # 22 stale listings
    q22=active.copy(); q22['AgeDays']=(today-q22['ListDate']).dt.days; q22=q22[q22['AgeDays']>=90][['ListingID','City','Neighborhood','PropertyType','ListDate','ListPrice','AgeDays','AgentID']].merge(d['DimAgent'][['AgentID','AgentName']],on='AgentID',how='left').sort_values(['AgeDays','ListPrice'],ascending=[False,False]).head(20)
    q22['ListDate']=q22['ListDate'].dt.date; results.append(save(22,'stale_active_listings',q22))
    # 23 withdrawn analysis
    withdrawn=listings[listings['Status']=='Withdrawn'].copy(); q23=withdrawn.groupby(['City','PropertyType'],as_index=False).agg(WithdrawnListings=('ListingID','count'),AvgListPrice=('ListPrice','mean')).sort_values('WithdrawnListings',ascending=False); results.append(save(23,'withdrawn_listing_analysis',q23))
    # 24 seasonality by close month
    q24=s.copy(); q24['MonthNum']=q24['CloseDate'].dt.month; q24['MonthName']=q24['CloseDate'].dt.month_name()
    q24=q24.groupby(['MonthNum','MonthName'],as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),AvgSalePrice=('SalePrice','mean'),AvgDOM=('DaysOnMarket','mean')).sort_values('MonthNum'); results.append(save(24,'seasonality_close_month',q24))
    # 25 monthly avg price and dom
    q25=q1[['MonthStart','MonthLabel','AvgSalePrice','AvgDOM','Sales']].copy(); results.append(save(25,'monthly_avg_price_dom',q25))
    # 26 quarterly
    q26=s.groupby(['Year','Quarter','QuarterLabel'],as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),AvgSalePrice=('SalePrice','mean'),GrossProfit=('GrossProfit','sum')).sort_values(['Year','Quarter']); results.append(save(26,'quarterly_performance',q26))
    # 27 weekday
    q27=s.groupby(['WeekdayNum','Weekday'],as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),AvgSalePrice=('SalePrice','mean')).sort_values('WeekdayNum'); results.append(save(27,'weekday_close_pattern',q27))
    # 28 season
    sd=s.merge(d['DimDate'][['FullDate','Season']],left_on=s['CloseDate'].dt.normalize(),right_on='FullDate',how='left')
    q28=sd.groupby('Season',as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),AvgSalePrice=('SalePrice','mean'),AvgDOM=('DaysOnMarket','mean')).sort_values('Revenue',ascending=False); results.append(save(28,'season_performance',q28))
    # 29 list source
    q29=q18.rename(columns={'SoldRatePct':'SoldRatePct'}); results.append(save(29,'listing_source_performance',q29))
    # 30 age band
    bins_age=[-1,9,29,49,200]; age_labels=['< 10 yrs','10-29 yrs','30-49 yrs','50+ yrs']
    s['AgeBand']=pd.cut(s['PropertyAge'],bins=bins_age,labels=age_labels)
    q30=s.groupby('AgeBand',observed=True,as_index=False).agg(Sales=('SaleID','count'),AvgSalePrice=('SalePrice','mean'),Revenue=('SalePrice','sum'),AvgDOM=('DaysOnMarket','mean')); results.append(save(30,'property_age_band',q30))
    # 31 bedrooms
    q31=s.groupby('Bedrooms',as_index=False).agg(Sales=('SaleID','count'),AvgSalePrice=('SalePrice','mean'),AvgPricePerSqFt=('PricePerSqFt','mean'),Revenue=('SalePrice','sum')).sort_values('Bedrooms'); results.append(save(31,'bedroom_performance',q31))
    # 32 bathrooms
    q32=s.groupby('Bathrooms',as_index=False).agg(Sales=('SaleID','count'),AvgSalePrice=('SalePrice','mean'),AvgPricePerSqFt=('PricePerSqFt','mean')).sort_values('Bathrooms'); results.append(save(32,'bathroom_performance',q32))
    # 33 pool
    q33=s.assign(PoolStatus=s['HasPool'].map({1:'Has pool',0:'No pool'})).groupby('PoolStatus',as_index=False).agg(Sales=('SaleID','count'),AvgSalePrice=('SalePrice','mean'),Revenue=('SalePrice','sum'),AvgDOM=('DaysOnMarket','mean')).sort_values('AvgSalePrice',ascending=False); results.append(save(33,'pool_impact',q33))
    # 34 garage
    q34=s.groupby('GarageSpaces',as_index=False).agg(Sales=('SaleID','count'),AvgSalePrice=('SalePrice','mean'),Revenue=('SalePrice','sum')).sort_values('GarageSpaces'); results.append(save(34,'garage_performance',q34))
    # 35 size band
    sb=[0,1500,2500,3500,np.inf]; sl=['< 1,500 sqft','1,500-2,499 sqft','2,500-3,499 sqft','3,500+ sqft']
    s['SizeBand']=pd.cut(s['SquareFeet'],bins=sb,labels=sl,right=False)
    q35=s.groupby('SizeBand',observed=True,as_index=False).agg(Sales=('SaleID','count'),AvgSalePrice=('SalePrice','mean'),Revenue=('SalePrice','sum')); results.append(save(35,'property_size_band',q35))
    # 36 transaction cost breakdown
    q36=d['FactTransactionCost'].groupby('CostCategory',as_index=False).agg(CostLines=('SaleID','count'),TotalCost=('Amount','sum'),AvgCost=('Amount','mean'))
    q36['SharePct']=(q36['TotalCost']/q36['TotalCost'].sum()*100).round(2); q36=q36.sort_values('TotalCost',ascending=False); results.append(save(36,'transaction_cost_breakdown',q36))
    # 37 profit by city
    q37=s.groupby('City',as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),GrossProfit=('GrossProfit','sum')); q37['MarginPct']=(q37['GrossProfit']/q37['Revenue']*100).round(2); q37=q37.sort_values('GrossProfit',ascending=False); results.append(save(37,'profit_by_city',q37))
    # 38 profit by neighborhood
    q38=s.groupby(['City','Neighborhood'],as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),GrossProfit=('GrossProfit','sum')).sort_values('GrossProfit',ascending=False); results.append(save(38,'profit_by_neighborhood',q38))
    # 39 profit by agent
    q39=s.groupby('AgentName',as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),GrossProfit=('GrossProfit','sum'),AvgProfitPerSale=('GrossProfit','mean')).sort_values('GrossProfit',ascending=False); results.append(save(39,'profit_by_agent',q39))
    # 40 margin band
    mb=[-999,85,90,92,999]; ml=['< 85%','85-89.99%','90-91.99%','92%+']
    s['MarginBand']=pd.cut(s['MarginPct'],bins=mb,labels=ml)
    q40=s.groupby('MarginBand',observed=True,as_index=False).agg(Sales=('SaleID','count'),AvgMarginPct=('MarginPct','mean'),Revenue=('SalePrice','sum')); results.append(save(40,'margin_band_distribution',q40))
    # 41 high cost-rate deals
    q41=s.copy(); q41['TotalCost']=q41['TransactionCosts']+q41['AllocPropertyExpense']; q41['CostRatePct']=(q41['TotalCost']/q41['SalePrice']*100)
    q41=q41[['SaleID','PropertyType','City','Neighborhood','SalePrice','TotalCost','CostRatePct']].sort_values('CostRatePct',ascending=False).head(10); results.append(save(41,'high_cost_rate_deals',q41))
    # 42 margin by property type/city
    q42=s.groupby(['PropertyType','City'],as_index=False).agg(Sales=('SaleID','count'),Revenue=('SalePrice','sum'),GrossProfit=('GrossProfit','sum'))
    q42['MarginPct']=(q42['GrossProfit']/q42['Revenue']*100).round(2); q42=q42.sort_values(['PropertyType','MarginPct'],ascending=[True,False]); results.append(save(42,'margin_by_type_city',q42))
    # 43 neighborhood pareto
    q43=s.groupby(['City','Neighborhood'],as_index=False)['SalePrice'].sum().rename(columns={'SalePrice':'Revenue'})
    q43['Neighborhood']=q43['City']+' / '+q43['Neighborhood']; q43=q43[['Neighborhood','Revenue']].sort_values('Revenue',ascending=False).reset_index(drop=True)
    q43['SharePct']=(q43['Revenue']/q43['Revenue'].sum()*100); q43['CumulativePct']=q43['SharePct'].cumsum(); q43.insert(0,'RankNo',range(1,len(q43)+1)); results.append(save(43,'neighborhood_revenue_pareto',q43))
    # 44 property type profit pareto
    q44=s.groupby('PropertyType',as_index=False)['GrossProfit'].sum().sort_values('GrossProfit',ascending=False).reset_index(drop=True)
    q44['SharePct']=(q44['GrossProfit']/q44['GrossProfit'].sum()*100); q44['CumulativePct']=q44['SharePct'].cumsum(); results.append(save(44,'property_type_profit_pareto',q44))
    # 45 top 10 profitable sales
    q45=s[['SaleID','PropertyType','City','Neighborhood','SalePrice','GrossProfit','MarginPct']].sort_values('GrossProfit',ascending=False).head(10); results.append(save(45,'top_10_profitable_sales',q45))
    # 46 data quality checks
    l=d['FactListing']; fs=d['FactSale']; tc=d['FactTransactionCost']
    checks=[
        ('Listings invalid price', int((l['ListPrice']<=0).sum())),
        ('Sales invalid price', int((fs['SalePrice']<=0).sum())),
        ('Close before contract', int((fs['CloseDate']<fs['ContractDate']).sum())),
        ('Contract before listing', int(fs.merge(l[['ListingID','ListDate']],on='ListingID',how='left').pipe(lambda x:(x['ContractDate']<x['ListDate']).sum()))),
        ('Sold missing DOM', int(((l['Status']=='Sold') & l['DaysOnMarket'].isna()).sum())),
        ('Negative transaction cost', int((tc['Amount']<0).sum())),
        ('Duplicate listing IDs', int(l['ListingID'].duplicated().sum())),
        ('Duplicate sale IDs', int(fs['SaleID'].duplicated().sum())),
    ]
    q46=pd.DataFrame(checks,columns=['CheckName','IssueCount']); results.append(save(46,'data_quality_checks',q46))
    # 47 audit reconciliation
    q47=pd.DataFrame([(name,len(df)) for name,df in d.items()],columns=['TableName','RowCount']); results.append(save(47,'audit_reconciliation',q47))
    # 48 profit ledger reconciliation
    revenue=s['SalePrice'].sum(); tcost=s['TransactionCosts'].sum(); alloc=s['AllocPropertyExpense'].sum(); gp=s['GrossProfit'].sum(); variance=revenue-tcost-alloc-gp
    q48=pd.DataFrame([{'Sales':len(s),'Revenue':round(revenue,2),'TransactionCosts':round(tcost,2),'AllocPropertyExpense':round(alloc,2),'GrossProfit':round(gp,2),'Variance':round(variance,2)}]); results.append(save(48,'profit_ledger_reconciliation',q48))

    chart_paths=charts(q1,q43,q37,q5,q40,q46)
    summary={
        'revenue':round(float(revenue),2),'gross_profit':round(float(gp),2),'margin_pct':round(float(gp/revenue*100),2),
        'sales':int(len(s)),'listings':int(len(d['FactListing'])),'active_listings':int((d['FactListing']['Status']=='Active').sum()),'withdrawn_listings':int((d['FactListing']['Status']=='Withdrawn').sum()),
        'avg_sale_price':round(float(s['SalePrice'].mean()),2),'avg_dom':round(float(s['DaysOnMarket'].mean()),2),'avg_sale_to_list_pct':round(float(s['SaleToListPct'].mean()),2),
        'dq_issues':int(q46['IssueCount'].sum()),'dq_checks':int(len(q46)),
        'top_city':q6.iloc[0].to_dict(),'top_neighborhood':q7.iloc[0].to_dict(),'top_agent':q8.iloc[0].to_dict(),
        'stale_listing_count':int(((today-pd.to_datetime(active['ListDate'])).dt.days>=90).sum()),
        'results_index':{str(r['step']):r['name'] for r in results},
        'results':results,
        **chart_paths
    }
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2,default=str),encoding='utf-8')
    print('rows',len(results),'dq',summary['dq_issues'],'revenue',summary['revenue'])

if __name__=='__main__':
    main()
