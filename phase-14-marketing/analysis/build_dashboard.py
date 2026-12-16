from pathlib import Path
import json
import html
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT, Q = ROOT / "outputs", ROOT / "outputs" / "results"
meta = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
S = meta["summary"]
ref = (ROOT.parent / "phase-13-agriculture" / "REPORT.html").read_text(encoding="utf-8")
CSS = ref.split("<style>", 1)[1].split("</style>", 1)[0] + """
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:1.6rem 0}
.kpis .kpi{background:#fff;border:1px solid #e3ded3;border-radius:8px;padding:14px 16px}
.kpis .label{display:block;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:#5b6672}
.kpis .value{display:block;font-family:Georgia,serif;font-size:1.5rem;margin-top:4px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:1rem 0}
.card{background:#fff;border:1px solid #e3ded3;border-radius:8px;padding:16px}
.card h2{margin:0 0 10px;font-size:1rem;border:0;padding:0}
.card img{width:100%;height:auto;border-radius:4px}
.card table{font-size:.8rem;margin:0}
.note{color:#5b6672;font-size:.92rem}
@media(max-width:720px){.kpis{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}}
"""

q = lambda n: pd.read_csv(Q / f"{n}.csv")
ch = q("q04_roas_by_channel").merge(q("q37_cac_by_channel"), on=["ChannelName", "SpendUsd"])
ch = ch.merge(q("q38_clv_cac_ratio_by_channel")[["ChannelName", "ClvCacRatio"]], on="ChannelName")
ch = ch.sort_values("Roas", ascending=False)
ch_html = "".join(
    f"<tr><td>{r.ChannelName}</td><td>${r.SpendUsd:,.0f}</td><td>${r.RevenueUsd:,.0f}</td>"
    f"<td>{r.Roas:.2f}</td><td>${r.Cac:,.0f}</td><td>{r.ClvCacRatio:.2f}</td></tr>" for r in ch.itertuples())
camps = q("q09_campaign_performance_summary").sort_values("Roas", ascending=False).head(8)
camp_html = "".join(
    f"<tr><td>{r.CampaignName}</td><td>{r.ChannelName}</td><td>${r.SpendUsd:,.0f}</td><td>{r.Orders:,}</td>"
    f"<td>${r.RevenueUsd:,.0f}</td><td>{r.Roas:.2f}</td></tr>" for r in camps.itertuples())
segs = q("q44_customer_segment_performance")
seg_html = "".join(
    f"<tr><td>{r.Segment}</td><td>{r.Customers:,}</td><td>{r.Orders:,}</td><td>${r.RevenueUsd:,.0f}</td><td>${r.AvgOrderValue:,.0f}</td></tr>"
    for r in segs.itertuples())

doc = f'''<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><meta name='theme-color' content='#f6f5f0'>
<title>Phase 14 Marketing Dashboard</title><style>{CSS}</style></head>
<body><main class='wrap'><p style='color:#0d7a6f;font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:12px'>Phase 14 — SQL / Marketing</p>
<h1>Marketing &amp; Customer Intelligence Dashboard</h1>
<p class='note'>Synthetic/practice dataset. Revenue ${S['revenue_usd']:,.0f} on ${S['ad_spend_usd']:,.0f} spend · ROAS {S['roas']} · AOV ${S['avg_order_value']:,.0f} · <a href="REPORT.html">Open 48-step report</a></p>
<div class='kpis'>
<div class="kpi"><div class="label">Customers</div><div class="value">{S['customers']:,}</div></div>
<div class="kpi"><div class="label">Campaigns</div><div class="value">{S['campaigns']}</div></div>
<div class="kpi"><div class="label">Ad spend</div><div class="value">${S['ad_spend_usd']/1000:,.1f}k</div></div>
<div class="kpi"><div class="label">Revenue</div><div class="value">${S['revenue_usd']/1e6:,.2f}m</div></div>
<div class="kpi"><div class="label">Blended ROAS</div><div class="value">{S['roas']}</div></div>
<div class="kpi"><div class="label">Lead conversion</div><div class="value">{S['conversion_rate_pct']}%</div></div>
<div class="kpi"><div class="label">Monthly retention</div><div class="value">{S['retention_rate_pct']}%</div></div>
<div class="kpi"><div class="label">DQ issues</div><div class="value">{S['dq_issues']}</div></div>
</div>
<div class='grid'><div class='card'><h2>Monthly spend vs revenue</h2><img src='outputs/charts/monthly_spend_revenue.png' alt='spend vs revenue'></div>
<div class='card'><h2>ROAS by channel</h2><img src='outputs/charts/roas_by_channel.png' alt='ROAS'></div></div>
<div class='grid'><div class='card'><h2>CLV proxy by channel</h2><img src='outputs/charts/clv_by_channel.png' alt='CLV'></div>
<div class='card'><h2>Revenue by segment</h2><img src='outputs/charts/revenue_by_segment.png' alt='segment revenue'></div></div>
<div class='grid'><div class='card'><h2>Channel unit economics</h2>
<table><thead><tr><th>Channel</th><th>Spend</th><th>Revenue</th><th>ROAS</th><th>CAC</th><th>CLV:CAC</th></tr></thead><tbody>{ch_html}</tbody></table></div>
<div class='card'><h2>Top campaigns by ROAS</h2>
<table><thead><tr><th>Campaign</th><th>Channel</th><th>Spend</th><th>Orders</th><th>Revenue</th><th>ROAS</th></tr></thead><tbody>{camp_html}</tbody></table></div></div>
<div class='grid'><div class='card'><h2>Retention trend</h2><img src='outputs/charts/retention_trend.png' alt='retention'></div>
<div class='card'><h2>Segment performance</h2>
<table><thead><tr><th>Segment</th><th>Customers</th><th>Orders</th><th>Revenue</th><th>AOV</th></tr></thead><tbody>{seg_html}</tbody></table></div></div>
<p class='note'>Deliverables: <a href="REPORT.html">48-step report</a> · <a href="REPORT.pdf">PDF</a> · <a href="DASHBOARD.xlsx">Excel workbook</a> · <a href="README.md">README</a></p>
</main></body></html>'''
(ROOT / "DASHBOARD.html").write_text(doc, encoding="utf-8")

xls = ROOT / "DASHBOARD.xlsx"
with pd.ExcelWriter(xls, engine="openpyxl") as w:
    pd.DataFrame([{"KPI": k, "Value": v} for k, v in S.items()]).to_excel(w, sheet_name="Summary", index=False)
    ch.to_excel(w, sheet_name="ChannelPerformance", index=False)
    q("q09_campaign_performance_summary").to_excel(w, sheet_name="CampaignPerformance", index=False)
    q("q33_monthly_roas").to_excel(w, sheet_name="MonthlyTrend", index=False)
    segs.to_excel(w, sheet_name="Segments", index=False)
print("dashboard built", xls.exists())
