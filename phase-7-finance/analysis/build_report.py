from __future__ import annotations
import base64, json, os, re
from datetime import datetime
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
RES = OUT / "results"
CHARTS = OUT / "charts"
SQL_DIR = ROOT / "sql"
DOC_CSS = ROOT.parent / "assets" / "doc.css"
THEME_CSS = Path(os.path.relpath(ROOT.parent / "assets" / "theme.css", ROOT)).as_posix()
THEME_JS = Path(os.path.relpath(ROOT.parent / "assets" / "theme.js", ROOT)).as_posix()
SUMMARY = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
RESULTS_INDEX = {int(k): v for k, v in SUMMARY["results_index"].items()}
INK, TEAL, OCHRE, MUTED, PAPER, GRID = "#1d232b", "#0d7a6f", "#b26a1f", "#5b6672", "#faf8f4", "#e3ded3"

def load(step:int)->pd.DataFrame: return pd.read_csv(RES / f"q{step:02d}_{RESULTS_INDEX[step]}.csv")
def money(x):
    try: x=float(x)
    except Exception: return str(x)
    a=abs(x); sign="-" if x<0 else ""
    if a>=1e9: return f"{sign}${a/1e9:.2f}bn"
    if a>=1e6: return f"{sign}${a/1e6:.2f}m"
    if a>=1e3: return f"{sign}${a/1e3:.1f}k"
    return f"{sign}${a:,.2f}"
def pc(x): return f"{float(x):.2f}%"
def img_data_uri(path:Path)->str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
def esc(s): return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def parse_sql_steps()->dict[int,str]:
    steps={}
    pattern=re.compile(r"/\*[^\n]*?\bSTEP\s+(\d+)\b[^\n]*?\*/")
    for fname in ("01_kpi_and_trends.sql","02_advanced_analytics.sql"):
        text=(SQL_DIR/fname).read_text(encoding="utf-8")
        matches=list(pattern.finditer(text))
        for i,m in enumerate(matches):
            n=int(m.group(1)); start=m.end(); end=matches[i+1].start() if i+1 < len(matches) else len(text)
            chunk=text[start:end].strip(); chunk=re.sub(r"(?im)^\s*GO\s*;?\s*$","",chunk).strip(); chunk=re.sub(r"\n{3,}","\n\n",chunk)
            if chunk: steps[n]=(steps.get(n,"")+"\n\n"+chunk).strip() if n in steps else chunk
    for n,chunk in steps.items():
        lines=[ln.rstrip() for ln in chunk.splitlines()]
        while lines and lines[-1].strip()=="": lines.pop()
        if lines and lines[-1].strip().upper()!="GO": lines.append("GO")
        steps[n]="\n".join(lines).strip()
    return steps
SQL_STEPS=parse_sql_steps()

STEP_META={
 1:("Monthly revenue trend","How did revenue move month by month?","Revenue from journal revenue accounts over time.","Investigate dips and align sales/cost plans."),
 2:("Monthly expense trend","How did expenses move month by month?","Expense burn rate from journal expense accounts.","Control rising cost months."),
 3:("Monthly net income proxy","What was monthly net income (revenue-expenses)?","Core profitability trend.","Protect margin in weak months."),
 4:("Monthly cash movement","What were cash inflows, outflows, and net cash?","Bank cash movement trend.","Manage liquidity and timing gaps."),
 5:("Revenue by department","Which departments generate the most revenue?","Revenue concentration by department.","Prioritize high-value departments."),
 6:("Expense by department","Which departments spend the most?","Cost concentration by department.","Target overspending departments."),
 7:("Net income by department","Which departments are most/least profitable?","Departmental profitability and margin.","Fix loss-making departments."),
 8:("Revenue by account","Which revenue accounts drive totals?","P&L revenue mix.","Monitor revenue stream quality."),
 9:("Expense by account","Which expense accounts drive totals?","P&L expense mix.","Focus cost control on top drivers."),
 10:("AR aging summary","How much customer receivable is overdue?","AR aging buckets.","Escalate overdue collections."),
 11:("Top customers by outstanding AR","Which customers owe the most?","Customer collection priority list.","Prioritize collections follow-up."),
 12:("AP aging summary","How much vendor payable is overdue?","AP aging buckets.","Manage payables and avoid penalties."),
 13:("Top vendors by outstanding AP","Which vendors are owed the most?","Vendor payment priority list.","Plan payment schedule."),
 14:("Collections rate by segment","Which customer segments pay slower?","Collection effectiveness by segment.","Tighten terms for weak segments."),
 15:("Vendor payment rate by category","Which vendor categories are paid slower?","Payment behavior by category.","Balance cash and vendor relations."),
 16:("Budget vs actual by account","Which expense accounts are over budget?","Budget control by account.","Investigate overruns."),
 17:("Budget vs actual by department","Which departments are over budget?","Budget control by department.","Hold departments accountable."),
 18:("Monthly budget vs actual","How did actual spend track budget over time?","Budget trend control.","Adjust forecasts and controls."),
 19:("Bank reconciliation status","How much cash activity is reconciled?","Cash control/reconciliation health.","Clear unreconciled items."),
 20:("Unreconciled transactions (top 20)","Which unreconciled transactions are largest?","Reconciliation exceptions.","Investigate and clear items."),
 21:("Cash by transaction type","Which transaction types drive cash movement?","Cash composition.","Manage major cash drivers."),
 22:("Monthly reconciled vs unreconciled counts","Is reconciliation improving over time?","Reconciliation process trend.","Reduce unreconciled backlog."),
 23:("Revenue by customer segment","Which segments drive revenue?","Segment revenue mix.","Focus growth on strong segments."),
 24:("Expense by vendor category","Which vendor categories drive spend?","Spend concentration by vendor category.","Negotiate major categories."),
 25:("Quarterly P&L","How does P&L look by quarter?","Quarterly profitability.","Executive quarterly review."),
 26:("Running cash balance","How did cash balance evolve transaction by transaction?","Liquidity trajectory.","Spot cash stress points."),
 27:("Month-end cash balance","What was cash balance at each month end?","Month-end liquidity.","Plan funding/working capital."),
 28:("Top expense months","Which months had highest expenses?","Expense spikes.","Explain and control spikes."),
 29:("Top revenue customers","Which customers drive revenue?","Revenue concentration.","Manage concentration risk."),
 30:("Top expense vendors","Which vendors receive most spend?","Spend concentration.","Negotiate with top vendors."),
 31:("AR days-past-due distribution","How old is outstanding AR?","AR aging risk.","Prioritize oldest balances."),
 32:("AP days-past-due distribution","How old is outstanding AP?","AP aging risk.","Avoid overdue payables."),
 33:("AR status mix","What is the invoice status mix?","AR status health.","Reduce open/overdue balances."),
 34:("AP status mix","What is vendor invoice status mix?","AP status health.","Manage payables pipeline."),
 35:("Customer payment methods","How do customers pay?","Payment channel mix.","Optimize collections channels."),
 36:("Vendor payment methods","How are vendors paid?","Payment channel mix.","Optimize payment operations."),
 37:("Expense ratio by department","Which departments have highest expense ratio?","Efficiency by department.","Improve low-efficiency departments."),
 38:("Monthly operating margin %","How did margin % change monthly?","Margin stability.","Investigate margin compression."),
 39:("Budget variance hotspots","Where are the largest over-budget lines?","Specific overrun exceptions.","Corrective action on hotspots."),
 40:("Customer concentration","How concentrated is revenue among top customers?","Concentration risk.","Diversify revenue base."),
 41:("Vendor concentration","How concentrated is spend among top vendors?","Supplier dependency risk.","Diversify/renegotiate suppliers."),
 42:("Unreconciled amount by month","What unreconciled net remains by month?","Reconciliation exposure.","Clear aged unreconciled items."),
 43:("P&L summary","What is overall revenue, expense, and net income?","Top-level financial outcome.","Use as baseline for planning."),
 44:("Balance by account type","Do debits/credits/net behave as expected by account type?","Ledger structure sanity check.","Investigate abnormal balances."),
 45:("DQ: orphan journal accounts","Do journal lines reference valid accounts?","Referential integrity.","Fix orphan records."),
 46:("DQ: invalid negative amounts","Are there negative/invalid invoice/payment amounts?","Basic data validity.","Fix invalid records."),
 47:("AR reconciliation","Does AR subledger match GL AR balance?","AR control reconciliation.","Resolve recon differences."),
 48:("AP reconciliation","Does AP subledger match GL AP balance?","AP control reconciliation.","Resolve recon differences."),
}

def df_html(df,max_rows=12):
    d=df.copy()
    if len(d)>max_rows: d=d.head(max_rows)
    return "<div class='table-wrap'>" + d.to_html(index=False, border=0, float_format=lambda x: f"{x:,.2f}") + "</div>" 

def insight_for(step,df):
    if df.empty: return "No rows returned."
    d=df.copy()
    def ncol(*names):
        for n in names:
            if n in d.columns: return n
        return d.columns[0]
    if step==1:
        c=ncol('Revenue'); r=d.loc[d[c].idxmax()]; return f"Peak revenue month: <b>{int(r.get('CalendarYear',0))}-{int(r.get('CalendarMonth',0)):02d}</b> ({money(r[c])})."
    if step==2:
        c=ncol('Expenses'); r=d.loc[d[c].idxmax()]; return f"Highest expense month: <b>{int(r.get('CalendarYear',0))}-{int(r.get('CalendarMonth',0)):02d}</b> ({money(r[c])})."
    if step==3:
        c=ncol('NetIncome'); r=d.loc[d[c].idxmin()]; return f"Weakest net income month: <b>{int(r.get('CalendarYear',0))}-{int(r.get('CalendarMonth',0)):02d}</b> ({money(r[c])})."
    if step==4:
        c=ncol('NetCash'); r=d.loc[d[c].idxmin()]; return f"Lowest net cash month: <b>{str(r.get('MonthStart',''))[:10]}</b> ({money(r[c])})."
    if step==5: r=d.iloc[0]; return f"Top revenue department: <b>{esc(r['DepartmentName'])}</b> ({money(r['Revenue'])})."
    if step==6: r=d.iloc[0]; return f"Top expense department: <b>{esc(r['DepartmentName'])}</b> ({money(r['Expenses'])})."
    if step==7: r=d.iloc[0]; return f"Most profitable department: <b>{esc(r['DepartmentName'])}</b> (net {money(r['NetIncome'])}, margin {pc(r['MarginPct'])})."
    if step==8: r=d.iloc[0]; return f"Top revenue account: <b>{esc(r['AccountName'])}</b> ({money(r['Revenue'])})."
    if step==9: r=d.iloc[0]; return f"Top expense account: <b>{esc(r['AccountName'])}</b> ({money(r['Expenses'])})."
    if step==10:
        total=d['Outstanding'].sum() if 'Outstanding' in d else 0; worst=d.iloc[-1]; return f"Total AR outstanding: <b>{money(total)}</b>; deepest bucket shown: <b>{esc(worst.get('AgingBucket',''))}</b> ({money(worst.get('Outstanding',0))})."
    if step==11: r=d.iloc[0]; return f"Top AR customer: <b>{esc(r['CustomerName'])}</b> ({money(r['Outstanding'])} outstanding)."
    if step==12:
        total=d['Outstanding'].sum() if 'Outstanding' in d else 0; worst=d.iloc[-1]; return f"Total AP outstanding: <b>{money(total)}</b>; deepest bucket shown: <b>{esc(worst.get('AgingBucket',''))}</b> ({money(worst.get('Outstanding',0))})."
    if step==13: r=d.iloc[0]; return f"Top AP vendor: <b>{esc(r['VendorName'])}</b> ({money(r['Outstanding'])} outstanding)."
    if step==14: r=d.loc[d['CollectionRatePct'].idxmin()]; return f"Lowest collection rate: <b>{esc(r['CustomerSegment'])}</b> ({pc(r['CollectionRatePct'])})."
    if step==15: r=d.loc[d['PaymentRatePct'].idxmin()]; return f"Lowest vendor payment rate: <b>{esc(r['VendorCategory'])}</b> ({pc(r['PaymentRatePct'])})."
    if step==16: r=d.iloc[0]; return f"Largest over-budget account: <b>{esc(r['AccountName'])}</b> (variance {money(r['Variance'])})."
    if step==17: r=d.iloc[0]; return f"Largest over-budget department: <b>{esc(r['DepartmentName'])}</b> (variance {money(r['Variance'])})."
    if step==18: r=d.loc[(d['Actual']-d['Budget']).idxmax()]; return f"Largest monthly overspend: <b>{str(r['PeriodStart'])[:10]}</b> (actual {money(r['Actual'])} vs budget {money(r['Budget'])})."
    if step==19:
        un=d[d['Status']=='Unreconciled']; amt=float(un['NetAmount'].iloc[0]) if len(un) else 0; cnt=int(un['TxnCount'].iloc[0]) if len(un) else 0
        return f"Unreconciled items: <b>{cnt}</b> transactions, net {money(amt)}."
    if step==20: return f"Top unreconciled transaction: <b>{esc(d.iloc[0]['Description'])}</b> ({money(d.iloc[0]['Amount'])})."
    if step==21: r=d.iloc[0]; return f"Largest net cash type: <b>{esc(r['TransactionType'])}</b> (net {money(r['NetAmount'])})."
    if step==22: total=int(d['UnreconciledCount'].sum()) if 'UnreconciledCount' in d else 0; return f"Total unreconciled count across months: <b>{total}</b>."
    if step==23: r=d.iloc[0]; return f"Top revenue segment: <b>{esc(r['CustomerSegment'])}</b> ({money(r['Revenue'])})."
    if step==24: r=d.iloc[0]; return f"Top vendor category spend: <b>{esc(r['VendorCategory'])}</b> ({money(r['Expenses'])})."
    if step==25: r=d.loc[d['NetIncome'].idxmax()]; return f"Best quarter: <b>{int(r['CalendarYear'])} Q{int(r['Qtr'])}</b> (net income {money(r['NetIncome'])})."
    if step==26: r=d.iloc[-1]; return f"Ending running cash balance (last txn): <b>{money(r['RunningBalance'])}</b> on {str(r['TransactionDate'])[:10]}."
    if step==27: r=d.iloc[-1]; return f"Latest month-end cash balance: <b>{money(r['RunningBalance'])}</b> ({str(r['MonthStart'])[:10]})."
    if step==28: r=d.iloc[0]; return f"Highest expense month: <b>{int(r['CalendarYear'])}-{int(r['CalendarMonth']):02d}</b> ({money(r['Expenses'])})."
    if step==29: r=d.iloc[0]; return f"Top revenue customer: <b>{esc(r['CustomerName'])}</b> ({money(r['Revenue'])})."
    if step==30: r=d.iloc[0]; return f"Top expense vendor: <b>{esc(r['VendorName'])}</b> ({money(r['Expenses'])})."
    if step==31: total=d['Outstanding'].sum(); return f"AR outstanding total: <b>{money(total)}</b> across {int(d['InvoiceCount'].sum())} invoices."
    if step==32: total=d['Outstanding'].sum(); return f"AP outstanding total: <b>{money(total)}</b> across {int(d['InvoiceCount'].sum())} invoices."
    if step==33: r=d.iloc[0]; return f"Largest AR status: <b>{esc(r['Status'])}</b> ({money(r['Amount'])})."
    if step==34: r=d.iloc[0]; return f"Largest AP status: <b>{esc(r['Status'])}</b> ({money(r['Amount'])})."
    if step==35: r=d.iloc[0]; return f"Top customer payment method: <b>{esc(r['PaymentMethod'])}</b> ({money(r['Amount'])})."
    if step==36: r=d.iloc[0]; return f"Top vendor payment method: <b>{esc(r['PaymentMethod'])}</b> ({money(r['Amount'])})."
    if step==37: r=d.iloc[0]; return f"Highest expense ratio: <b>{esc(r['DepartmentName'])}</b> ({pc(r['ExpenseRatioPct'])})."
    if step==38:
        worst=d.loc[d['MarginPct'].idxmin()]; best=d.loc[d['MarginPct'].idxmax()]
        return f"Margin range: <b>{pc(worst['MarginPct'])}</b> (worst {int(worst['CalendarYear'])}-{int(worst['CalendarMonth']):02d}) to <b>{pc(best['MarginPct'])}</b> (best {int(best['CalendarYear'])}-{int(best['CalendarMonth']):02d})."
    if step==39: r=d.iloc[0]; return f"Largest budget hotspot: <b>{esc(r['AccountName'])} / {esc(r['DepartmentName'])}</b> ({money(r['OverBudget'])} over)."
    if step==40: share=d['SharePct'].head(3).sum() if 'SharePct' in d else 0; return f"Top 3 customers represent <b>{pc(share)}</b> of sampled revenue."
    if step==41: share=d['SharePct'].head(3).sum() if 'SharePct' in d else 0; return f"Top 3 vendors represent <b>{pc(share)}</b> of sampled spend."
    if step==42: total=d['UnreconciledCount'].sum() if 'UnreconciledCount' in d else 0; return f"Unreconciled lines across months: <b>{int(total)}</b> (net {money(d['UnreconciledNet'].sum())})."
    if step==43: r=d.iloc[0]; return f"Overall P&L: revenue <b>{money(r['Revenue'])}</b>, expenses <b>{money(r['Expenses'])}</b>, net income <b>{money(r['NetIncome'])}</b> ({pc(r['MarginPct'])} margin)."
    if step==44: return "Account-type debit/credit totals shown for ledger sanity check."
    if step==45: v=int(d.iloc[0,0]); return f"Orphan journal account rows: <b>{v}</b>."
    if step==46: total=int(d.iloc[0].sum()); return f"Invalid/negative amount rows: <b>{total}</b>."
    if step==47: r=d.iloc[0]; return f"AR recon difference: <b>{money(r['Difference'])}</b> (subledger {money(r['AR_Subledger_Outstanding'])} vs GL {money(r['AR_GL_Balance'])})."
    if step==48: r=d.iloc[0]; return f"AP recon difference: <b>{money(r['Difference'])}</b> (subledger {money(r['AP_Subledger_Outstanding'])} vs GL {money(r['AP_GL_Balance'])})."
    return f"Rows returned: {len(df)}."



GROUPS = {1:'P&L & monthly performance',5:'Department & account performance',13:'Cash flow',21:'Accounts receivable',29:'Accounts payable',37:'Reconciliation & controls'}
CHART_MAP = {1:'monthly_pnl.png',4:'cash_movement.png',7:'dept_net_income.png',13:'cash_balance.png',21:'ar_aging.png',29:'ap_aging.png'}
def img_data_uri(path:Path):
    if not path.exists(): return ''
    b64=base64.b64encode(path.read_bytes()).decode('ascii')
    return f'data:image/png;base64,{b64}'

def step_card(step,title,question,why,action,df,sql):
    chart=''
    if step in CHART_MAP:
        cp=CHARTS/CHART_MAP[step]
        if cp.exists():
            chart=f'<figure class="chart"><img alt="chart" src="{img_data_uri(cp)}"></figure>'
    insight = insight_for(step,df)
    return f"""<div class="step" id="step{step}">
<h3><span class="num">Step {step}.</span> {esc(title)}</h3>
<div class="q">{esc(question)}</div>
<details class="sql" open><summary>SQL - Step {step}</summary><pre><code>{esc(sql)}</code></pre></details>
{df_html(df)}
{chart}
<div class="insight"><strong>Insight.</strong> {esc(insight)}</div>
</div>"""

def build():
    css = DOC_CSS.read_text(encoding="utf-8")
    extra = f"""
    .kpi-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:.9rem; margin:1.6rem 0 2.2rem; }}
    .kpi {{ background:var(--paper, #fff); border:1px solid var(--line, {GRID}); border-radius:9px; padding:.9rem 1rem; }}
    .kpi .label {{ color:{MUTED}; font-size:.78rem; display:block; }}
    .kpi .value {{ font-family:Georgia,serif; font-size:1.35rem; display:block; margin-top:.25rem; }}
    .step {{ margin:2.2rem 0 2.6rem; padding-top:.4rem; }}
    .step h3 {{ margin:.2rem 0 .5rem; font-size:1.22rem; color:{INK}; }}
    .step .q {{ color:{TEAL}; font-weight:600; margin:.2rem 0 .8rem; }}
    .step .num {{ font-family:Georgia,serif; color:{OCHRE}; font-weight:700; }}
    details.sql {{ margin:.8rem 0; border:1px solid var(--line, {GRID}); border-radius:8px; background:var(--paper, #fff); }}
    details.sql summary {{ cursor:pointer; padding:.55rem .9rem; font-size:.85rem; font-weight:600; color:{MUTED}; }}
    details.sql pre {{ margin:0; border-radius:0 0 8px 8px; max-width:100%; overflow:auto; max-height:420px; white-space:pre; -webkit-overflow-scrolling:touch; }}
    .chart img {{ width:100%; height:auto; border:1px solid var(--line, {GRID}); border-radius:8px; background:var(--paper, #fff); }}
    figure.chart {{ margin:1rem 0 1.2rem; }}
    .table-wrap {{ overflow:auto; max-width:100%; max-height:420px; margin:.8rem 0 1rem; -webkit-overflow-scrolling:touch; }}
    .insight {{ background:var(--soft, #f1ede4); border-left:4px solid {OCHRE}; padding:.7rem 1rem; margin:.9rem 0; }}
    .group-head {{ margin-top:3rem; padding:.5rem 0 .3rem; border-top:2px solid {TEAL}; }}
    .group-head h2 {{ border:none; margin:.2rem 0; padding:0; font-size:1.4rem; }}
    .toc {{ columns:2; column-gap:2rem; font-size:.9rem; }}
    .toc a {{ border:none; }}
    .meta-table td:first-child {{ color:{MUTED}; width:34%; }}
    @media print {{ .pagebreak {{ page-break-before:always; }} .kpi-grid {{ grid-template-columns:repeat(4,1fr); }} }}
    """
    rev=SUMMARY['revenue']; exp=SUMMARY['expenses']; net=SUMMARY['net_income']; margin=SUMMARY['margin_pct']
    cash_in=SUMMARY['cash_in']; cash_out=SUMMARY['cash_out']; net_cash=SUMMARY['net_cash']
    ar=SUMMARY['ar_outstanding']; ap=SUMMARY['ap_outstanding']; dq=SUMMARY['dq_issues']
    parts=[]
    parts.append(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f6f5f0">
<title>Finance Analytics P&L, Cash Flow & AR/AP Analysis Report</title>
<style>{css}
{extra}</style>
<link rel="stylesheet" href="{THEME_CSS}">
<script src="{THEME_JS}"></script></head><body><main class="wrap">""")
    parts.append(f"""
<header>
  <div style="color:{TEAL};font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:.72rem;">
    Data Analytics Portfolio · Phase 7 · SQL Analytics
  </div>
  <h1 style="font-size:2.4rem;margin:.4rem 0 .3rem;border-bottom:3px solid {TEAL};padding-bottom:.7rem;">Finance Analytics<br>P&amp;L, Cash Flow &amp; AR/AP Analysis</h1>
  <p style="font-size:1.05rem;color:{MUTED};max-width:78ch;">A 48-step SQL analytics engagement covering P&L, department performance, cash movement, AR/AP aging, and reconciliation on FinanceAnalytics.</p>
  <table class="meta-table" style="margin-top:1.4rem;font-size:.9rem;">
    <tr><td>Analyst</td><td>Nnabo Ikechukwu</td></tr>
    <tr><td>Date</td><td>{datetime.now().strftime('%Y-%m-%d')}</td></tr>
    <tr><td>Dataset</td><td>FinanceAnalytics (SQL Server local export, synthetic/practice)</td></tr>
    <tr><td>Tools</td><td>SQL Server (T-SQL), Python (pandas, matplotlib), Excel</td></tr>
    <tr><td>Scope</td><td>48 business questions across P&L, cash flow, AR/AP, department performance, and DQ controls.</td></tr>
  </table>
</header>
""")
    parts.append(f"""
<section>
<h2>Executive summary</h2>
<p>FinanceAnalytics (synthetic/practice) shows <strong>{money(rev)}</strong> revenue, <strong>{money(exp)}</strong> expenses, and <strong>{money(net)}</strong> net income (<strong>{pc(margin)}</strong> margin). Cash movement totals <strong>{money(cash_in)}</strong> in and <strong>{money(cash_out)}</strong> out (net <strong>{money(net_cash)}</strong>). Outstanding AR is <strong>{money(ar)}</strong> and AP is <strong>{money(ap)}</strong>.</p>
<div class="kpi-grid">
  <div class="kpi"><span class="label">Revenue</span><span class="value">{money(rev)}</span></div>
  <div class="kpi"><span class="label">Expenses</span><span class="value">{money(exp)}</span></div>
  <div class="kpi"><span class="label">Net income</span><span class="value">{money(net)}</span></div>
  <div class="kpi"><span class="label">Net margin</span><span class="value">{pc(margin)}</span></div>
  <div class="kpi"><span class="label">Net cash</span><span class="value">{money(net_cash)}</span></div>
  <div class="kpi"><span class="label">AR outstanding</span><span class="value">{money(ar)}</span></div>
  <div class="kpi"><span class="label">AP outstanding</span><span class="value">{money(ap)}</span></div>
  <div class="kpi"><span class="label">DQ issues</span><span class="value">{dq}</span></div>
</div>
<p><strong>Key findings.</strong> Profitability and cash do not move identically; AR/AP aging exposes working-capital pressure points. Reconciliation diffs are surfaced in the summary for transparency.</p>
<p><strong>Recommendations.</strong> (1) Focus on loss-driving months/departments. (2) Prioritize overdue AR collections. (3) Manage AP timing against cash. (4) Keep DQ and reconciliation checks in every refresh.</p>
</section>
""")
    parts.append(f"""
<section class="pagebreak">
<h2>1. Problem statement</h2>
<p>Finance leadership needs a reconciled view of profitability, cash movement, and receivables/payables exposure. Without a controlled model, P&L, cash, and AR/AP can tell conflicting stories.</p>
<ol>
<li><strong>Profit visibility gaps.</strong> Revenue/expense trends and department profitability are not consistently monitored.</li>
<li><strong>Cash timing risk.</strong> Net income can diverge from cash movement.</li>
<li><strong>Working-capital blind spots.</strong> AR/AP aging and overdue exposure require ranked follow-up.</li>
</ol>
<h3>Objectives</h3>
<ul>
<li>Establish reconciled revenue, expense, net income, and cash KPIs.</li>
<li>Rank departments/accounts by profitability and spend.</li>
<li>Quantify AR/AP aging and overdue exposure.</li>
<li>Deliver a documented 48-step SQL audit with reproducible outputs.</li>
</ul>
</section>
""")
    parts.append(f"""
<section>
<h2>2. Data &amp; methodology</h2>
<p>Source tables were exported from local SQL Server <code>FinanceAnalytics</code> into CSVs. The Python pipeline computes KPIs, runs 48 business-question outputs, builds charts, and assembles this report.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Table</th><th>Grain</th><th>Rows</th><th>Key fields</th></tr></thead>
<tbody>
<tr><td>DimDate</td><td>One row per date</td><td>731</td><td>DateKey, FullDate, Month, Year</td></tr>
<tr><td>DimAccount</td><td>One row per GL account</td><td>20</td><td>AccountID, AccountName, AccountType</td></tr>
<tr><td>DimDepartment</td><td>One row per department</td><td>8</td><td>DepartmentID, DepartmentName</td></tr>
<tr><td>DimCustomer</td><td>One row per customer</td><td>120</td><td>CustomerID, CustomerName</td></tr>
<tr><td>DimVendor</td><td>One row per vendor</td><td>60</td><td>VendorID, VendorName</td></tr>
<tr><td>FactJournal</td><td>One row per journal line</td><td>6,480</td><td>JournalID, DateKey, AccountID, DepartmentID, Amount</td></tr>
<tr><td>FactAR</td><td>One row per AR invoice</td><td>1,800</td><td>ARID, CustomerID, InvoiceAmount, AmountReceived, DueDate</td></tr>
<tr><td>FactAP</td><td>One row per AP bill</td><td>1,200</td><td>APID, VendorID, BillAmount, AmountPaid, DueDate</td></tr>
<tr><td>FactCashMovement</td><td>One row per cash movement</td><td>2,400</td><td>CashID, DateKey, Direction, Amount</td></tr>
<tr><td>FactBudget</td><td>One row per budget line</td><td>288</td><td>BudgetID, DepartmentID, AccountID, BudgetAmount</td></tr>
</tbody></table></div>
<p><strong>Method.</strong> Each step is documented as question → SQL → result table → chart (where relevant) → insight.</p>
</section>
""")
    parts.append(f"""
<section>
<h2>3. Data quality &amp; cleaning decisions</h2>
<p>The pipeline includes DQ checks and reconciliation outputs. The current refresh recorded <strong>{dq}</strong> DQ issues.</p>
<ul>
<li>Validated row counts and key fields per exported table.</li>
<li>Checked sign/amount validity for journal, AR/AP, and cash movements.</li>
<li>Reconciled AR/AP totals against control totals (diffs surfaced in summary).</li>
<li>Kept P&L and cash movement logic explicit and separate.</li>
</ul>
</section>
""")
    parts.append(f"""
<section>
<h2>4. Reconciliation &amp; benchmark notes</h2>
<p>Executive KPIs are reconciled to summary/control outputs. AR/AP reconciliation differences are surfaced explicitly for transparency.</p>
<div class="table-wrap"><table class="data">
<thead><tr><th>Control</th><th>Rule</th></tr></thead>
<tbody>
<tr><td>Revenue/Expense/Net</td><td>Derived from journal account type aggregations</td></tr>
<tr><td>Cash</td><td>Net cash = cash in - cash out</td></tr>
<tr><td>AR/AP</td><td>Outstanding = invoice/bill amount - received/paid; reconciliation diffs reported</td></tr>
<tr><td>DQ gate</td><td>DQ checks and reconciliation reviewed before publish</td></tr>
</tbody></table></div>
</section>
""")
    parts.append('<section class="pagebreak"><h2>5. The 48-step analysis</h2>')
    parts.append('<p>Each step below states the business question, provides the exact SQL, shows the result table and any chart, and closes with the interpretation.</p>')
    parts.append('<div class="toc">')
    for step in range(1,49):
        title,question,why,action = STEP_META[step]
        parts.append(f'<div><a href="#step{step}">{step}. {esc(question)}</a></div>')
    parts.append('</div></section>')
    parts.append('<section>')
    for step in range(1,49):
        if step in GROUPS:
            parts.append(f'<div class="group-head"><h2>{esc(GROUPS[step])}</h2></div>')
        title,question,why,action = STEP_META[step]
        df=load(step)
        sql=SQL_STEPS.get(step,'-- SQL step not found in sql scripts.')
        parts.append(step_card(step,title,question,why,action,df,sql))
    parts.append('</section>')
    parts.append("""
<section class="pagebreak">
<h2>6. Dashboards</h2>
<ul>
<li><strong>DASHBOARD.html</strong> — interactive Plotly dashboard for management review.</li>
<li><strong>DASHBOARD.xlsx</strong> — Excel dashboard workbook.</li>
<li><strong>outputs/charts/</strong> — static chart images used in report steps.</li>
<li><strong>outputs/results/</strong> — per-step CSV evidence.</li>
</ul>
</section>
""")
    parts.append(f"""
<section>
<h2>7. Conclusions &amp; recommendations</h2>
<ul>
<li><strong>Protect margin.</strong> Focus on loss-driving months/departments and months with negative net income.</li>
<li><strong>Manage cash timing.</strong> Monitor net cash against P&L to avoid liquidity surprises.</li>
<li><strong>Prioritize collections.</strong> Act on overdue AR buckets and largest outstanding customers.</li>
<li><strong>Control payables.</strong> Manage AP aging to reduce overdue risk while preserving cash.</li>
<li><strong>Keep reconciliation visible.</strong> Track AR/AP reconciliation diffs and DQ checks each refresh.</li>
</ul>
</section>
""")
    parts.append("""
<section>
<h2>Appendix A — Reproducibility</h2>
<ul>
<li>SQL: <code>sql/01_kpi_and_trends.sql</code>, <code>sql/02_advanced_analytics.sql</code></li>
<li>Pipeline: <code>analysis/finance_pipeline.py</code></li>
<li>Report builder: <code>analysis/build_report.py</code></li>
<li>Dashboard builder: <code>analysis/build_dashboard.py</code></li>
</ul>
</section>
""")
    parts.append('<footer style="margin-top:3rem;color:' + MUTED + ';font-size:.8rem;border-top:1px solid #e3ded3;padding-top:1rem;">Built by Nnabo Ikechukwu. Synthetic/practice dataset; figures demonstrate method, not real company financials.</footer>')
    parts.append('</main></body></html>')
    return "\n".join(parts)

def main():
    html=build()
    out=ROOT/'REPORT.html'
    out.write_text(html,encoding='utf-8')
    print('report', out)

if __name__=='__main__':
    main()
