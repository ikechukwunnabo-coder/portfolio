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
DimDate=read('DimDate'); DimFarm=read('DimFarm'); DimCrop=read('DimCrop'); Weather=read('DimWeatherMonthly'); Price=read('DimCommodityPrice')
Prod=read('FactProduction'); Exp=read('FactExpense'); Sale=read('FactSale')
Prod['HarvestDate']=pd.to_datetime(Prod['HarvestDate']); Sale['SaleDate']=pd.to_datetime(Sale['SaleDate']); Price['MonthStart']=pd.to_datetime(Price['MonthStart']); Weather['MonthStart']=pd.to_datetime(Weather['MonthStart'])

exp_by_prod=Exp.groupby('ProductionID',as_index=False).agg(ExpenseUsd=('AmountUsd','sum'))
prod=Prod.merge(DimFarm,on='FarmID').merge(DimCrop,on='CropID').merge(exp_by_prod,on='ProductionID',how='left').merge(Sale[['ProductionID','QuantityTonnes','RevenueUsd','Buyer','UnitPriceUsd']],on='ProductionID',how='left')
prod['ExpenseUsd']=prod['ExpenseUsd'].fillna(0); prod['RevenueUsd']=prod['RevenueUsd'].fillna(0); prod['GrossProfitUsd']=prod['RevenueUsd']-prod['ExpenseUsd']
prod['YieldPerHa']=prod['YieldTonnes']/prod['AreaHa']

summary={'yield_tonnes':float(Prod['YieldTonnes'].sum()),'revenue_usd':float(Sale['RevenueUsd'].sum()),'expense_usd':float(Exp['AmountUsd'].sum()),'gross_profit_usd':float(Sale['RevenueUsd'].sum()-Exp['AmountUsd'].sum()),'farms':int(DimFarm['FarmID'].nunique()),'crops':int(DimCrop['CropID'].nunique()),'production_lots':int(len(Prod)),'avg_yield_per_ha':float((Prod['YieldTonnes'].sum()/Prod['AreaHa'].sum())),'dq_issues':int(Prod['ProductionID'].isna().sum() + (Prod['YieldTonnes']<0).sum() + (Prod['AreaHa']<=0).sum() + (~Prod['FarmID'].isin(DimFarm['FarmID'])).sum() + (~Prod['CropID'].isin(DimCrop['CropID'])).sum())}
steps=[]
def save(df,name,step): path=RES/f'q{step:02d}_{name}.csv'; df.to_csv(path,index=False); steps.append({'step':step,'name':name,'file':str(path.relative_to(ROOT)),'rows':len(df)}); return df

save(Prod.groupby('Year',as_index=False).agg(YieldTonnes=('YieldTonnes','sum'),AreaHa=('AreaHa','sum')).assign(YieldPerHa=lambda d:d['YieldTonnes']/d['AreaHa']),'annual_production_volume',1)
save(prod.groupby('CropName',as_index=False).agg(YieldTonnes=('YieldTonnes','sum'),AreaHa=('AreaHa','sum')).sort_values('YieldTonnes',ascending=False),'production_by_crop',2)
save(prod.groupby('Region',as_index=False).agg(YieldTonnes=('YieldTonnes','sum')).sort_values('YieldTonnes',ascending=False),'production_by_region',3)
save(prod.groupby('CropName',as_index=False).agg(YieldPerHa=('YieldPerHa','mean')).sort_values('YieldPerHa',ascending=False),'yield_per_ha_by_crop',4)
save(prod.groupby(['Year','Season'],as_index=False).agg(YieldTonnes=('YieldTonnes','sum')).sort_values(['Year','Season']),'seasonal_production',5)
save(prod.groupby(['FarmCode','Region'],as_index=False).agg(YieldTonnes=('YieldTonnes','sum')).sort_values('YieldTonnes',ascending=False).head(10),'top_farms_by_production',6)
save(Sale.groupby('Year',as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),QuantityTonnes=('QuantityTonnes','sum')).sort_values('Year'),'annual_revenue',7)
save(Sale.merge(DimCrop,on='CropID').groupby('CropName',as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values('RevenueUsd',ascending=False),'revenue_by_crop',8)
save(Sale.merge(DimFarm,on='FarmID').groupby('Region',as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values('RevenueUsd',ascending=False),'revenue_by_region',9)
save(Sale.merge(DimCrop,on='CropID').groupby('CropName',as_index=False).agg(AvgUnitPriceUsd=('UnitPriceUsd','mean')).sort_values('AvgUnitPriceUsd',ascending=False),'avg_selling_price_by_crop',10)
save(Sale.groupby('Buyer',as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),QuantityTonnes=('QuantityTonnes','sum')).sort_values('RevenueUsd',ascending=False),'buyer_mix',11)
sale_d=Sale.merge(DimDate[['DateKey','Year','Month','MonthName']],on='DateKey',suffixes=('','_d'))
if 'Year' not in sale_d.columns and 'Year_d' in sale_d.columns: sale_d=sale_d.rename(columns={'Year_d':'Year'})
elif 'Year_x' in sale_d.columns: sale_d=sale_d.rename(columns={'Year_x':'Year'})
save(sale_d.groupby(['Year','Month','MonthName'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values(['Year','Month']),'monthly_revenue_trend',12)
save(Exp.groupby('Year',as_index=False).agg(ExpenseUsd=('AmountUsd','sum')).sort_values('Year'),'annual_expenditure',13)
save(Exp.groupby('CostCategory',as_index=False).agg(ExpenseUsd=('AmountUsd','sum')).sort_values('ExpenseUsd',ascending=False),'expenditure_by_cost_category',14)
save(Exp.merge(DimCrop,on='CropID').groupby('CropName',as_index=False).agg(ExpenseUsd=('AmountUsd','sum')).sort_values('ExpenseUsd',ascending=False),'expenditure_by_crop',15)
save(Exp.merge(DimFarm,on='FarmID').groupby('Region',as_index=False).agg(ExpenseUsd=('AmountUsd','sum')).sort_values('ExpenseUsd',ascending=False),'expenditure_by_region',16)
rev_y=Sale.groupby('Year',as_index=False).agg(RevenueUsd=('RevenueUsd','sum')); exp_y=Exp.groupby('Year',as_index=False).agg(ExpenseUsd=('AmountUsd','sum'))
pnl=rev_y.merge(exp_y,on='Year',how='outer').fillna(0); pnl['GrossProfitUsd']=pnl['RevenueUsd']-pnl['ExpenseUsd']
save(pnl.sort_values('Year'),'gross_profit_by_year',17)
rev_c=Sale.merge(DimCrop,on='CropID').groupby('CropName',as_index=False).agg(RevenueUsd=('RevenueUsd','sum')); exp_c=Exp.merge(DimCrop,on='CropID').groupby('CropName',as_index=False).agg(ExpenseUsd=('AmountUsd','sum'))
crop_pnl=rev_c.merge(exp_c,on='CropName',how='outer').fillna(0); crop_pnl['GrossProfitUsd']=crop_pnl['RevenueUsd']-crop_pnl['ExpenseUsd']
save(crop_pnl.sort_values('GrossProfitUsd',ascending=False),'gross_profit_by_crop',18)
save(crop_pnl.assign(GrossMarginPct=lambda d:d['GrossProfitUsd']/d['RevenueUsd']*100)[['CropName','GrossMarginPct']].sort_values('GrossMarginPct',ascending=False),'gross_margin_pct_by_crop',19)
rev_f=Sale.merge(DimFarm,on='FarmID').groupby(['FarmCode','Region'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum')); exp_f=Exp.merge(DimFarm,on='FarmID').groupby(['FarmCode','Region'],as_index=False).agg(ExpenseUsd=('AmountUsd','sum'))
farm_pnl=rev_f.merge(exp_f,on=['FarmCode','Region'],how='outer').fillna(0); farm_pnl['GrossProfitUsd']=farm_pnl['RevenueUsd']-farm_pnl['ExpenseUsd']
save(farm_pnl.sort_values('GrossProfitUsd',ascending=False),'profit_by_farm',20)
cost_ha=Exp.merge(Prod[['ProductionID','AreaHa']],on='ProductionID').merge(DimCrop,on='CropID').groupby('CropName',as_index=False).agg(ExpenseUsd=('AmountUsd','sum'),AreaHa=('AreaHa','sum'))
cost_ha['CostPerHa']=cost_ha['ExpenseUsd']/cost_ha['AreaHa']; save(cost_ha[['CropName','CostPerHa']].sort_values('CostPerHa',ascending=False),'cost_per_ha_by_crop',21)
rev_ha=Sale.merge(Prod[['ProductionID','AreaHa']],on='ProductionID').merge(DimCrop,on='CropID').groupby('CropName',as_index=False).agg(RevenueUsd=('RevenueUsd','sum'),AreaHa=('AreaHa','sum'))
rev_ha['RevenuePerHa']=rev_ha['RevenueUsd']/rev_ha['AreaHa']; save(rev_ha[['CropName','RevenuePerHa']].sort_values('RevenuePerHa',ascending=False),'revenue_per_ha_by_crop',22)
save(Price.groupby(['Year','Month'],as_index=False).agg(AvgPricePerTonneUsd=('PricePerTonneUsd','mean')).sort_values(['Year','Month']),'monthly_commodity_price_trend',23)
save(Price.merge(DimCrop,on='CropID')[['CropName','Year','Month','PricePerTonneUsd']].sort_values(['CropName','Year','Month']),'price_trend_by_crop',24)
save(Price.merge(DimCrop,on='CropID').sort_values('PricePerTonneUsd',ascending=False).head(10)[['CropName','Year','Month','PricePerTonneUsd']],'highest_price_months',25)
vol=Price.merge(DimCrop,on='CropID').groupby('CropName',as_index=False).agg(PriceStdDev=('PricePerTonneUsd','std'),AvgPrice=('PricePerTonneUsd','mean')).sort_values('PriceStdDev',ascending=False)
save(vol,'price_volatility_by_crop',26)
weather_y=Weather.copy(); weather_y['Year']=weather_y['MonthStart'].dt.year
save(weather_y.groupby(['Region','Year'],as_index=False).agg(RainfallMm=('RainfallMm','sum'),AvgTempC=('AvgTempC','mean')).sort_values(['Region','Year']),'weather_by_region_year',27)
save(weather_y.groupby(['Region','Year'],as_index=False).agg(DroughtMonths=('DroughtFlag','sum')).sort_values('DroughtMonths',ascending=False),'drought_flags_by_region_year',28)
yld=prod.groupby(['Region','Year'],as_index=False).agg(YieldPerHa=('YieldPerHa','mean'))
rain=weather_y.groupby(['Region','Year'],as_index=False).agg(RainfallMm=('RainfallMm','sum'))
save(yld.merge(rain,on=['Region','Year']).sort_values(['Region','Year']),'yield_vs_rainfall_proxy',29)
cat=Exp.groupby('CostCategory',as_index=False).agg(ExpenseUsd=('AmountUsd','sum')); cat['SharePct']=cat['ExpenseUsd']/cat['ExpenseUsd'].sum()*100
save(cat.sort_values('SharePct',ascending=False),'input_cost_share',30)
save(Exp[Exp['CostCategory']=='Fertilizer'].groupby('Year',as_index=False).agg(FertilizerUsd=('AmountUsd','sum')).sort_values('Year'),'fertilizer_cost_trend',31)
save(Exp[Exp['CostCategory']=='Labor'].merge(DimFarm,on='FarmID').groupby('Region',as_index=False).agg(LaborUsd=('AmountUsd','sum')).sort_values('LaborUsd',ascending=False),'labor_cost_by_region',32)
eff=prod.groupby('CropName',as_index=False).agg(YieldTonnes=('YieldTonnes','sum'),ExpenseUsd=('ExpenseUsd','sum')); eff['TonnesPerUsd']=eff['YieldTonnes']/eff['ExpenseUsd']
save(eff[['CropName','TonnesPerUsd']].sort_values('TonnesPerUsd',ascending=False),'production_efficiency',33)
loss=prod.groupby('CropName',as_index=False).agg(YieldTonnes=('YieldTonnes','sum'),QuantityTonnes=('QuantityTonnes','sum')); loss['UnsoldTonnes']=loss['YieldTonnes']-loss['QuantityTonnes']; loss['UnsoldPct']=loss['UnsoldTonnes']/loss['YieldTonnes']*100
save(loss[['CropName','UnsoldTonnes','UnsoldPct']].sort_values('UnsoldPct',ascending=False),'unsold_share_proxy',34)
buyer=Sale.groupby('Buyer',as_index=False).agg(RevenueUsd=('RevenueUsd','sum')); buyer['SharePct']=buyer['RevenueUsd']/buyer['RevenueUsd'].sum()*100
save(buyer.sort_values('SharePct',ascending=False),'distribution_buyer_concentration',35)
save(prod.groupby('FarmType',as_index=False).agg(AvgGrossProfitUsd=('GrossProfitUsd','mean')).sort_values('AvgGrossProfitUsd',ascending=False),'farm_type_profitability',36)
best=Sale.merge(DimFarm,on='FarmID').merge(DimCrop,on='CropID').groupby(['Region','CropName'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum'))
best=best.sort_values(['Region','RevenueUsd'],ascending=[True,False]).groupby('Region',as_index=False).head(1)
save(best,'best_crop_by_region_revenue',37)
yy=Prod.groupby('Year',as_index=False).agg(YieldTonnes=('YieldTonnes','sum')).sort_values('Year'); yy['PrevYear']=yy['YieldTonnes'].shift(1); yy['YoYPct']=(yy['YieldTonnes']-yy['PrevYear'])/yy['PrevYear']*100
save(yy,'yoy_yield_change',38)
ry=Sale.groupby('Year',as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values('Year'); ry['PrevYear']=ry['RevenueUsd'].shift(1); ry['YoYPct']=(ry['RevenueUsd']-ry['PrevYear'])/ry['PrevYear']*100
save(ry,'yoy_revenue_change',39)
sold=Sale.copy(); sold['Month']=sold['SaleDate'].dt.month
comp=sold.merge(Price[['CropID','Year','Month','PricePerTonneUsd']],on=['CropID','Year','Month'],how='left').merge(DimCrop,on='CropID')
save(comp.groupby('CropName',as_index=False).agg(AvgSoldPrice=('UnitPriceUsd','mean'),AvgMarketPrice=('PricePerTonneUsd','mean')),'crop_price_vs_sold_price',40)
lots=prod[['ProductionID','FarmCode','CropName','YieldTonnes','RevenueUsd','ExpenseUsd','GrossProfitUsd']].copy()
save(lots.sort_values('GrossProfitUsd',ascending=False).head(10),'top_10_profitable_lots',41)
save(lots.sort_values('GrossProfitUsd',ascending=True).head(10),'worst_10_profitable_lots',42)
Weather['Month']=Weather['MonthStart'].dt.month
save(Weather.groupby('Month',as_index=False).agg(AvgRainfallMm=('RainfallMm','mean'),AvgTempC=('AvgTempC','mean')).sort_values('Month'),'rainfall_seasonality',43)
ratio=pnl.copy(); ratio['ExpenseToRevenuePct']=ratio['ExpenseUsd']/ratio['RevenueUsd']*100
save(ratio[['Year','ExpenseToRevenuePct']],'expense_to_revenue_ratio',44)
save(prod.groupby(['FarmCode','Hectares'],as_index=False).agg(GrossProfitUsd=('GrossProfitUsd','sum')).sort_values('Hectares',ascending=False),'farm_size_vs_profit',45)
save(pd.DataFrame([{'NullProductionID':int(Prod['ProductionID'].isna().sum()),'InvalidProductionValues':int(((Prod['YieldTonnes']<0)|(Prod['AreaHa']<=0)).sum())}]),'dq_null_invalid',46)
save(pd.DataFrame([{'OrphanFarms':int((~Prod['FarmID'].isin(DimFarm['FarmID'])).sum()),'OrphanCrops':int((~Prod['CropID'].isin(DimCrop['CropID'])).sum())}]),'dq_orphan_keys',47)
save(pd.DataFrame([summary]),'kpi_control_totals',48)

# charts
fig,ax=plt.subplots(); ax.plot(pnl['Year'],pnl['RevenueUsd'],marker='o',label='Revenue'); ax.plot(pnl['Year'],pnl['ExpenseUsd'],marker='o',label='Expense'); ax.plot(pnl['Year'],pnl['GrossProfitUsd'],marker='o',label='Gross Profit'); ax.legend(); ax.set_title('Agriculture P&L by Year'); fig.tight_layout(); fig.savefig(CHARTS/'pnl_by_year.png',dpi=170); plt.close(fig)
c= crop_pnl.sort_values('GrossProfitUsd'); fig,ax=plt.subplots(); ax.barh(c['CropName'],c['GrossProfitUsd'],color='#0d7a6f'); ax.set_title('Gross Profit by Crop'); fig.tight_layout(); fig.savefig(CHARTS/'profit_by_crop.png',dpi=170); plt.close(fig)
m=sale_d.groupby(['Year','Month'],as_index=False).agg(RevenueUsd=('RevenueUsd','sum')).sort_values(['Year','Month']); m['MonthLabel']=m['Year'].astype(str)+'-'+m['Month'].astype(str).str.zfill(2)
fig,ax=plt.subplots(); ax.plot(m['MonthLabel'],m['RevenueUsd'],color='#1d4f82',marker='o'); ax.set_xticks(m['MonthLabel'][::3]); ax.tick_params(axis='x',rotation=45); ax.set_title('Monthly Revenue Trend'); fig.tight_layout(); fig.savefig(CHARTS/'monthly_revenue.png',dpi=170); plt.close(fig)
pc=Price.merge(DimCrop,on='CropID').groupby(['Year','Month','CropName'],as_index=False).agg(PricePerTonneUsd=('PricePerTonneUsd','mean'))
fig,ax=plt.subplots();
for crop in ['Maize','Rice','Tomato','Cocoa']:
    d=pc[pc['CropName']==crop].sort_values(['Year','Month']); d['MonthLabel']=d['Year'].astype(str)+'-'+d['Month'].astype(str).str.zfill(2); ax.plot(d['MonthLabel'],d['PricePerTonneUsd'],label=crop)
ax.set_xticks(d['MonthLabel'][::3]); ax.tick_params(axis='x',rotation=45); ax.legend(); ax.set_title('Commodity Price Trends (selected)'); fig.tight_layout(); fig.savefig(CHARTS/'commodity_prices.png',dpi=170); plt.close(fig)
r=weather_y.groupby(['Region','Year'],as_index=False).agg(RainfallMm=('RainfallMm','sum'))
rr=r[r['Year']==2025].sort_values('RainfallMm'); fig,ax=plt.subplots(); ax.barh(rr['Region'],rr['RainfallMm'],color='#5b6672'); ax.set_title('Rainfall by Region (2025)'); fig.tight_layout(); fig.savefig(CHARTS/'rainfall_2025.png',dpi=170); plt.close(fig)
cat=Exp.groupby('CostCategory',as_index=False).agg(ExpenseUsd=('AmountUsd','sum')).sort_values('ExpenseUsd'); fig,ax=plt.subplots(); ax.barh(cat['CostCategory'],cat['ExpenseUsd'],color='#b26a1f'); ax.set_title('Expenditure by Cost Category'); fig.tight_layout(); fig.savefig(CHARTS/'cost_category.png',dpi=170); plt.close(fig)

(OUT/'summary.json').write_text(json.dumps({'summary':summary,'results':steps},indent=2),encoding='utf-8')
print('results',len(steps),'lots',len(Prod))
