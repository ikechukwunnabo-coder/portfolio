#!/usr/bin/env python3
"""Build Real Estate HTML + Excel dashboard."""
from __future__ import annotations
import json, os
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
ROOT = PROJECT.parent
OUT = PROJECT / 'outputs'
RES = OUT / 'results'
THEME_CSS = Path(os.path.relpath(ROOT / 'assets' / 'theme.css', PROJECT)).as_posix()
THEME_JS = Path(os.path.relpath(ROOT / 'assets' / 'theme.js', PROJECT)).as_posix()
INK, TEAL, OCHRE, MUTED, PAPER, GRID = '#1d232b', '#0d7a6f', '#b26a1f', '#5b6672', '#faf8f4', '#e3ded3'
FONT = dict(family='Segoe UI, Helvetica, Arial, sans-serif', color=INK, size=13)

def load(n): return pd.read_csv(RES/n)
def money(x):
    x=float(x); return f'${x/1e6:.2f}m' if abs(x)>=1e6 else f'${x:,.0f}'
def style(fig,title,height=380):
    fig.update_layout(title=dict(text=title,font=dict(size=15,color=INK),x=0,xanchor='left'),paper_bgcolor=PAPER,plot_bgcolor=PAPER,font=FONT,height=height,margin=dict(l=50,r=20,t=50,b=50),hoverlabel=dict(bgcolor=INK,font=dict(color='white',family=FONT['family'])),showlegend=False)
    fig.update_xaxes(showgrid=False,linecolor=GRID,tickfont=dict(color=MUTED,size=11))
    fig.update_yaxes(gridcolor=GRID,zeroline=False,tickfont=dict(color=MUTED,size=11)); return fig
def fhtml(fig,first=False): return pio.to_html(fig, full_html=False, include_plotlyjs='cdn' if first else False, config={'displayModeBar':False,'responsive':True})

def build_html(summary):
    k=summary['kpis']; q1=load('q01_listing_status.csv'); q2=load('q02_neighborhood_performance.csv'); q3=load('q03_monthly_sales_trend.csv'); q4=load('q04_agent_performance.csv'); q6=load('q06_profitability_by_property_type.csv')
    blocks=[]; first=True
    def add(fig): 
        nonlocal first; blocks.append(fhtml(style(*fig) if isinstance(fig,tuple) else fig, first)); first=False
    fig=go.Figure(go.Scatter(x=q3['CloseMonth'],y=q3['TotalRevenue'],mode='lines+markers',line=dict(color=TEAL,width=3),marker=dict(size=6),fill='tozeroy',fillcolor='rgba(13,122,111,.10)')); style(fig,'Monthly sales revenue',380); add(fig)
    fig=go.Figure(go.Bar(x=(q2['Neighborhood']+' ('+q2['City']+')'),y=q2['AvgSalePrice'],marker_color=TEAL)); style(fig,'Average sale price by neighborhood',420); fig.update_xaxes(tickangle=-30); add(fig)
    top=q4.head(10).sort_values('TotalRevenue')
    fig=go.Figure(go.Bar(x=top['TotalRevenue'],y=top['AgentName'],orientation='h',marker_color=OCHRE)); style(fig,'Top 10 agents by revenue',420); add(fig)
    fig=go.Figure(go.Bar(x=q6['PropertyType'],y=q6['GrossProfit'],marker_color=TEAL,text=[money(v) for v in q6['GrossProfit']],textposition='outside')); style(fig,'Gross profit by property type',380); add(fig)
    fig=go.Figure(go.Pie(labels=q1['Status'],values=q1['Listings'],hole=.55,marker=dict(colors=[TEAL,OCHRE,MUTED,'#8a6a4f']))); style(fig,'Listing status mix',360); fig.update_layout(showlegend=True,legend=dict(orientation='h',y=-0.1)); add(fig)
    fig=go.Figure(go.Bar(x=q6['PropertyType'],y=q6['AvgMarginPct'],marker_color=OCHRE,text=[f"{v:.2f}%" for v in q6['AvgMarginPct']],textposition='outside')); style(fig,'Average profit margin by property type',360); add(fig)
    cards=[
        ('Total revenue',money(k['TotalRevenue']),'360 closed sales'),
        ('Gross profit',money(k['GrossProfit']),f"Margin {k['ProfitMarginPct']:.2f}%"),
        ('Avg sale price',money(k['AvgSalePrice']),f"Sale-to-list {k['AvgSaleToListPct']:.2f}%"),
        ('Sales closed',f"{int(k['TotalSales']):,}",f"Close rate {k['SaleCloseRatePct']:.1f}%"),
        ('Avg days on market',f"{k['AvgDaysOnMarket']:.1f}",'Sold listings only'),
        ('Data quality',f"{summary['data_quality']['issues']} issues",f"{summary['data_quality']['checks']} checks passed"),
    ]
    card_html='\n'.join([f"<div class='card'><div class='label'>{a}</div><div class='value'>{b}</div><div class='note'>{c}</div></div>" for a,b,c in cards])
    charts_html='\n'.join([f"<div class='panel'>{b}</div>" for b in blocks])
    html=f"""<!doctype html>
<html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>Real Estate Sales Dashboard</title>
<link rel='stylesheet' href='{THEME_CSS}'>
<style>
body{{margin:0;background:{PAPER};color:{INK};font-family:'Segoe UI',Helvetica,Arial,sans-serif}}
.wrap{{max-width:1360px;margin:0 auto;padding:28px 22px 40px}}
.hero{{display:flex;justify-content:space-between;gap:20px;align-items:flex-end;border-bottom:2px solid {TEAL};padding-bottom:18px;margin-bottom:22px}}
.eyebrow{{color:{TEAL};font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;margin-bottom:6px}}
h1{{margin:0;font-size:34px;line-height:1.1}} .sub{{color:{MUTED};max-width:760px;margin-top:8px;line-height:1.5}}
.meta{{color:{MUTED};font-size:13px;text-align:right;line-height:1.7}}
.cards{{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px;margin:18px 0 24px}}
.card{{background:white;border:1px solid {GRID};border-radius:10px;padding:16px 16px 14px;box-shadow:0 1px 2px rgba(0,0,0,.03)}}
.label{{font-size:12px;color:{MUTED};text-transform:uppercase;letter-spacing:.06em}} .value{{font-size:28px;font-weight:700;margin-top:8px;color:{INK}}}
.note{{font-size:12px;color:{MUTED};margin-top:6px}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}} .panel{{background:white;border:1px solid {GRID};border-radius:10px;padding:10px 10px 2px;box-shadow:0 1px 2px rgba(0,0,0,.03);min-width:0;overflow:hidden}}
.footer{{margin-top:22px;color:{MUTED};font-size:12px;border-top:1px solid {GRID};padding-top:14px}}
@media (max-width:1100px){{.cards{{grid-template-columns:repeat(3,minmax(0,1fr))}} .grid{{grid-template-columns:1fr}} .hero{{flex-direction:column;align-items:flex-start}} .meta{{text-align:left}}}}
@media (max-width:640px){{.cards{{grid-template-columns:repeat(2,minmax(0,1fr))}} h1{{font-size:28px}}}}
</style></head><body>
<main class='wrap'>
  <div class='hero'><div><div class='eyebrow'>Real Estate Analytics / SQL + Python</div><h1>Property Sales Performance Dashboard</h1>
  <div class='sub'>Sales, pricing, agent performance, and profitability for the RealEstateAnalytics dataset. Revenue/profit metrics are based on closed sales; listing counts include active and withdrawn listings.</div></div>
  <div class='meta'><strong>RealEstateAnalytics</strong><br>Source: local SQL Server export<br>Currency: USD<br>Generated: 2026-12-09</div></div>
  <section class='cards'>{card_html}</section>
  <section class='grid'>{charts_html}</section>
  <div class='footer'>Built from <code>outputs/summary.json</code>, result CSVs, and chart outputs. Data is synthetic/practice data from the RealEstateAnalytics SQL project.</div>
</main><script src='{THEME_JS}'></script></body></html>"""
    (PROJECT/'DASHBOARD.html').write_text(html, encoding='utf-8')

def build_excel(summary):
    wb=Workbook(); wb.remove(wb.active)
    # summary
    ws=wb.create_sheet('Dashboard')
    ws.sheet_view.showGridLines=False
    ws['A1']='Real Estate Sales Dashboard'; ws['A1'].font=Font(size=18,bold=True,color='1D232B')
    ws['A2']='Source: RealEstateAnalytics SQL export | Currency: USD | Closed-sale profit model'
    ws['A2'].font=Font(color='5B6672')
    k=summary['kpis']
    cards=[('Total revenue',k['TotalRevenue']),('Gross profit',k['GrossProfit']),('Avg sale price',k['AvgSalePrice']),('Total sales',k['TotalSales']),('Avg DOM',k['AvgDaysOnMarket']),('Profit margin %',k['ProfitMarginPct'])]
    for i,(label,val) in enumerate(cards):
        r=4+(i//3)*2; c=1+(i%3)*2
        cell=ws.cell(row=r,column=c,value=label); cell.font=Font(bold=True,color='5B6672')
        v=ws.cell(row=r+1,column=c,value=val); v.font=Font(size=14,bold=True,color='0D7A6F')
        if 'revenue' in label.lower() or 'profit' in label.lower() or 'price' in label.lower(): v.number_format='$#,##0'
        if '%' in label: v.number_format='0.00'
    # data sheets
    for name in ['q01_listing_status.csv','q02_neighborhood_performance.csv','q03_monthly_sales_trend.csv','q04_agent_performance.csv','q05_property_type_performance.csv','q06_profitability_by_property_type.csv','q07_top_profitable_sales.csv','q08_data_quality_checks.csv','q10_kpi_summary.csv']:
        df=load(name); ws2=wb.create_sheet(name.replace('.csv','')[:31])
        ws2.append(list(df.columns))
        for cell in ws2[1]: cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='0D7A6F')
        for row in df.itertuples(index=False):
            ws2.append(list(row))
        for col in range(1,len(df.columns)+1): ws2.column_dimensions[get_column_letter(col)].width=16
        ws2.freeze_panes='A2'; ws2.auto_filter.ref=ws2.dimensions
    # charts on Dashboard
    # monthly revenue
    ms=wb['q03_monthly_sales_trend']; chart=LineChart(); chart.title='Monthly Revenue'; chart.y_axis.title='Revenue USD'; chart.x_axis.title='Month'
    data=Reference(ms,min_col=3,min_row=1,max_row=ms.max_row,max_col=3); cats=Reference(ms,min_col=1,min_row=2,max_row=ms.max_row)
    chart.add_data(data,titles_from_data=True); chart.set_categories(cats); chart.style=10; chart.height=6; chart.width=12
    ws.add_chart(chart,'A10')
    # profit by type
    pt=wb[[n for n in wb.sheetnames if n.startswith('q06_profitability')][0]]; c2=BarChart(); c2.title='Gross Profit by Property Type'; c2.y_axis.title='Gross Profit USD'
    data=Reference(pt,min_col=6,min_row=1,max_row=pt.max_row,max_col=6); cats=Reference(pt,min_col=1,min_row=2,max_row=pt.max_row)
    c2.add_data(data,titles_from_data=True); c2.set_categories(cats); c2.style=10; c2.height=6; c2.width=10
    ws.add_chart(c2,'M10')
    wb.save(PROJECT/'DASHBOARD.xlsx')

def main():
    summary=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
    build_html(summary); build_excel(summary); print('dashboard built')

if __name__=='__main__': main()
