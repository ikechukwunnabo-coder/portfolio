from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "outputs"
Q, CH = OUT / "results", OUT / "charts"
Q.mkdir(parents=True, exist_ok=True)
CH.mkdir(parents=True, exist_ok=True)
R = lambda n: pd.read_csv(DATA / f"{n}.csv")
date, chan, camp, cust = R("DimDate"), R("DimChannel"), R("DimCampaign"), R("DimCustomer")
spend, lead, sale, cm = R("FactAdSpend"), R("FactLead"), R("FactSale"), R("FactCustomerMonthly")
date["Ym"] = date.FullDate.str[:7]
ym = dict(zip(date.DateKey, date.Ym))
for df in (spend, sale, lead):
    df["Ym"] = df.DateKey.map(ym)
ch_name = dict(zip(chan.ChannelID, chan.ChannelName))
camp["ChannelName"] = camp.ChannelID.map(ch_name)
spend["ChannelID"] = spend.CampaignID.map(camp.set_index("CampaignID").ChannelID)
spend["ChannelName"] = spend.ChannelID.map(ch_name)
lead["ChannelName"] = lead.ChannelID.map(ch_name)
sale["ChannelName"] = sale.ChannelID.map(ch_name)
seg = dict(zip(cust.CustomerID, cust.Segment))

first = sale.groupby("CustomerID").agg(FirstKey=("DateKey", "min"), Rev=("RevenueUsd", "sum"), Orders=("SaleID", "count"))
fs = sale.merge(first, on="CustomerID")
fs = fs[fs.DateKey == fs.FirstKey].drop_duplicates("CustomerID")
fs["Segment"] = fs.CustomerID.map(seg)
acq_ch = dict(zip(fs.CustomerID, fs.ChannelName))

res = []
def add(step, key, title, df):
    df.to_csv(Q / f"q{step:02d}_{key}.csv", index=False)
    res.append({"step": step, "key": key, "title": title, "rows": int(len(df)), "cols": list(df.columns)})

sp_ch = spend.groupby("ChannelName").agg(SpendUsd=("SpendUsd", "sum"), Impressions=("Impressions", "sum"), Clicks=("Clicks", "sum")).reset_index()
rev_ch = sale.groupby("ChannelName").RevenueUsd.sum().reset_index().rename(columns={"RevenueUsd": "RevenueUsd"})
ch_perf = sp_ch.merge(rev_ch, on="ChannelName", how="left").fillna(0)
ch_perf["Roas"] = (ch_perf.RevenueUsd / ch_perf.SpendUsd).round(2)
ch_perf["Cpc"] = (ch_perf.SpendUsd / ch_perf.Clicks).round(2)
ch_perf["Cpm"] = (1000 * ch_perf.SpendUsd / ch_perf.Impressions).round(2)

m_sp = spend.groupby("Ym").agg(SpendUsd=("SpendUsd", "sum"), Impressions=("Impressions", "sum"), Clicks=("Clicks", "sum")).reset_index()
m_sp["CtrPct"] = (100 * m_sp.Clicks / m_sp.Impressions).round(2)
add(1, "monthly_ad_spend", "Monthly advertising spend trend", m_sp[["Ym", "SpendUsd"]].round(2))
add(2, "monthly_impressions_clicks", "Monthly impressions, clicks and CTR", m_sp.assign(SpendUsd=m_sp.SpendUsd.round(2)))
add(3, "spend_by_channel", "Spend by channel", ch_perf[["ChannelName", "SpendUsd"]].sort_values("SpendUsd", ascending=False))
add(4, "roas_by_channel", "ROAS by channel", ch_perf[["ChannelName", "SpendUsd", "RevenueUsd", "Roas"]].sort_values("Roas", ascending=False))
add(5, "cpc_cpm_by_channel", "CPC and CPM by channel", ch_perf[["ChannelName", "SpendUsd", "Clicks", "Impressions", "Cpc", "Cpm"]].sort_values("Cpc"))

lead_ch = lead.groupby("ChannelName").agg(Leads=("LeadID", "count"), Conversions=("ConvertedFlag", "sum")).reset_index()
lead_ch["ConversionRatePct"] = (100 * lead_ch.Conversions / lead_ch.Leads).round(2)
add(6, "monthly_leads_by_channel", "Monthly leads by channel", lead.groupby(["Ym", "ChannelName"]).size().reset_index(name="Leads").sort_values(["Ym", "Leads"], ascending=[True, False]))
add(7, "conversion_rate_by_channel", "Conversion rate by channel", lead_ch.sort_values("ConversionRatePct", ascending=False))
orders_ch = sale.groupby("ChannelName").size().rename("Orders").reset_index()
cpa_ch = ch_perf[["ChannelName", "SpendUsd"]].merge(orders_ch, on="ChannelName", how="left").fillna(0)
cpa_ch["Cpa"] = (cpa_ch.SpendUsd / cpa_ch.Orders).round(2)
add(8, "cpa_by_channel", "Cost per acquisition by channel", cpa_ch.sort_values("Cpa"))

camp_sp = spend.groupby("CampaignID").agg(SpendUsd=("SpendUsd", "sum"), Impressions=("Impressions", "sum"), Clicks=("Clicks", "sum")).reset_index()
camp_ld = lead.groupby("CampaignID").agg(Leads=("LeadID", "count"), Conversions=("ConvertedFlag", "sum")).reset_index()
camp_rv = sale.groupby("CampaignID").agg(Orders=("SaleID", "count"), RevenueUsd=("RevenueUsd", "sum")).reset_index()
cp = camp[["CampaignID", "CampaignName", "ChannelName", "Objective", "BudgetUsd"]].merge(camp_sp, on="CampaignID", how="left") \
    .merge(camp_ld, on="CampaignID", how="left").merge(camp_rv, on="CampaignID", how="left").fillna(0)
cp["Roas"] = (cp.RevenueUsd / cp.SpendUsd.replace(0, np.nan)).round(2)
cp["Cpa"] = (cp.SpendUsd / cp.Orders.replace(0, np.nan)).round(2)
cp["CtrPct"] = (100 * cp.Clicks / cp.Impressions.replace(0, np.nan)).round(2)
add(9, "campaign_performance_summary", "Campaign performance summary", cp[["CampaignID", "CampaignName", "ChannelName", "Objective", "SpendUsd", "Impressions", "Clicks", "CtrPct", "Leads", "Orders", "RevenueUsd", "Roas", "Cpa"]].sort_values("SpendUsd", ascending=False))
add(10, "top_campaigns_by_roas", "Top campaigns by ROAS", cp.sort_values("Roas", ascending=False).head(5)[["CampaignName", "ChannelName", "SpendUsd", "RevenueUsd", "Roas"]])
add(11, "bottom_campaigns_by_roas", "Bottom campaigns by ROAS", cp.sort_values("Roas").head(5)[["CampaignName", "ChannelName", "SpendUsd", "RevenueUsd", "Roas"]])

m_rev = sale.groupby("Ym").agg(Orders=("SaleID", "count"), RevenueUsd=("RevenueUsd", "sum")).reset_index()
m_rev["RevenueUsd"] = m_rev.RevenueUsd.round(2)
add(12, "monthly_conversions_revenue", "Monthly conversions and revenue", m_rev)
add(13, "average_order_value_overall", "Average order value (overall)", pd.DataFrame({"Orders": [len(sale)], "RevenueUsd": [round(sale.RevenueUsd.sum(), 2)], "AvgOrderValue": [round(sale.RevenueUsd.mean(), 2)]}))
aov_ch = sale.groupby("ChannelName").agg(Orders=("SaleID", "count"), RevenueUsd=("RevenueUsd", "sum")).reset_index()
aov_ch["AvgOrderValue"] = (aov_ch.RevenueUsd / aov_ch.Orders).round(2)
add(14, "aov_by_channel", "Average order value by channel", aov_ch.sort_values("AvgOrderValue", ascending=False))
acq_ch_df = fs.groupby("ChannelName").size().rename("NewCustomers").reset_index().sort_values("NewCustomers", ascending=False)
add(15, "customer_acquisition_by_channel", "Customer acquisition by channel", acq_ch_df)
fs["AcqYm"] = fs.FirstKey.map(ym)
acq_m = fs.groupby("AcqYm").size().rename("NewCustomers").reset_index()
add(16, "customer_acquisition_by_month", "Customer acquisition by month", acq_m)
acq_seg = fs.groupby("Segment").size().rename("NewCustomers").reset_index().sort_values("NewCustomers", ascending=False)
add(17, "new_customers_by_segment", "New customers by segment", acq_seg)

act_sets = cm.groupby("DateKey").CustomerID.apply(set).sort_index()
act_rows, prev = [], None
for k, cur in act_sets.items():
    r = 100 * len(cur & prev) / len(prev) if prev else np.nan
    act_rows.append({"DateKey": k, "Active": len(cur), "PrevActive": len(prev) if prev is not None else np.nan,
                     "RetentionRatePct": round(r, 2) if prev else np.nan, "ChurnRatePct": round(100 - r, 2) if prev else np.nan})
    prev = cur
act = pd.DataFrame(act_rows)
add(18, "monthly_retention_rate", "Monthly retention rate", act)
add(19, "monthly_churn_rate", "Monthly churn rate", act[["DateKey", "ChurnRatePct"]])
rep = pd.DataFrame({"Customers": [len(first)], "RepeatCustomers": [int((first.Orders > 1).sum())]})
rep["RepeatRatePct"] = (100 * rep.RepeatCustomers / rep.Customers).round(2)
add(20, "repeat_purchase_rate", "Repeat purchase rate", rep)
seg_rev = sale.assign(Segment=sale.CustomerID.map(seg)).groupby("Segment").agg(Customers=("CustomerID", "nunique"), RevenueUsd=("RevenueUsd", "sum")).reset_index().sort_values("RevenueUsd", ascending=False)
seg_rev["RevenueUsd"] = seg_rev.RevenueUsd.round(2)
add(21, "revenue_by_segment", "Revenue by customer segment", seg_rev)
cust_rev = sale.groupby("CustomerID").RevenueUsd.sum()
clv_ch = pd.DataFrame({"CustomerID": cust_rev.index, "RevenueUsd": cust_rev.values})
clv_ch["ChannelName"] = clv_ch.CustomerID.map(acq_ch)
clv_ch = clv_ch.groupby("ChannelName").agg(Customers=("CustomerID", "count"), RevenueUsd=("RevenueUsd", "sum")).reset_index()
clv_ch["ClvProxy"] = (clv_ch.RevenueUsd / clv_ch.Customers).round(2)
add(22, "clv_proxy_by_channel", "Customer lifetime value proxy by channel", clv_ch.sort_values("ClvProxy", ascending=False))
clv_seg = pd.DataFrame({"CustomerID": cust_rev.index, "RevenueUsd": cust_rev.values})
clv_seg["Segment"] = clv_seg.CustomerID.map(seg)
clv_seg = clv_seg.groupby("Segment").agg(Customers=("CustomerID", "count"), RevenueUsd=("RevenueUsd", "sum")).reset_index()
clv_seg["ClvProxy"] = (clv_seg.RevenueUsd / clv_seg.Customers).round(2)
add(23, "clv_by_segment", "CLV by segment", clv_seg.sort_values("ClvProxy", ascending=False))
life = cm.groupby("CustomerID").size().rename("LifetimeMonths").reset_index()
life["ChannelName"] = life.CustomerID.map(acq_ch)
life_ch = life.groupby("ChannelName").agg(Customers=("CustomerID", "count"), AvgLifetimeMonths=("LifetimeMonths", "mean")).reset_index()
life_ch["AvgLifetimeMonths"] = life_ch.AvgLifetimeMonths.round(2)
add(24, "lifetime_months_by_channel", "Average lifetime months by channel", life_ch.sort_values("AvgLifetimeMonths", ascending=False))
top_c = sale.groupby("CustomerID").agg(Orders=("SaleID", "count"), RevenueUsd=("RevenueUsd", "sum")).reset_index()
top_c["CustomerCode"] = top_c.CustomerID.map(dict(zip(cust.CustomerID, cust.CustomerCode)))
top_c["Segment"] = top_c.CustomerID.map(seg)
add(25, "top_customers_by_revenue", "Top customers by revenue", top_c.sort_values("RevenueUsd", ascending=False).head(10))
vals = np.sort(cust_rev.values)[::-1]
n_top = max(1, int(np.ceil(0.1 * len(vals))))
conc = pd.DataFrame({"TotalRevenue": [round(float(vals.sum()), 2)], "TopDecileRevenue": [round(float(vals[:n_top].sum()), 2)], "TopDecileSharePct": [round(100 * vals[:n_top].sum() / vals.sum(), 2)]})
add(26, "revenue_concentration_top_decile", "Revenue concentration (top decile share)", conc)
acq_month = pd.to_datetime(fs.FirstKey.astype(str), format="%Y%m%d").dt.to_period("M")
fs["AcqMonth"] = acq_month
cm["MonthP"] = pd.to_datetime(cm.MonthStart).dt.to_period("M")
got = {}
for _, r in fs.iterrows():
    got.setdefault(r.AcqMonth, set()).add(r.CustomerID)
active_by = cm.groupby("MonthP").CustomerID.apply(set).to_dict()
cohort = []
for m, members in sorted(got.items()):
    tgt = m + 3
    retained = len(members & active_by.get(tgt, set()))
    cohort.append({"CohortMonth": str(m), "CohortSize": len(members), "RetainedMonth3": retained, "RetentionMonth3Pct": round(100 * retained / len(members), 2)})
add(27, "cohort_retention_proxy", "Cohort retention proxy (month 3)", pd.DataFrame(cohort))
act_m = cm.groupby("DateKey").CustomerID.nunique().rename("ActiveCustomers").reset_index()
add(28, "monthly_active_customers", "Monthly active customers", act_m)
funnel = lead_ch.merge(orders_ch, on="ChannelName", how="left").fillna(0)
funnel = funnel.rename(columns={"Conversions": "ConvertedLeads"})
funnel["Orders"] = funnel.Orders.astype(int)
add(29, "lead_conversion_funnel_by_channel", "Lead-to-conversion funnel by channel", funnel[["ChannelName", "Leads", "ConvertedLeads", "Orders", "ConversionRatePct"]].sort_values("ConversionRatePct", ascending=False))
camp_funnel = cp[["CampaignName", "ChannelName", "Leads", "Orders", "RevenueUsd", "SpendUsd", "Roas"]].copy()
add(30, "campaign_conversion_funnel", "Campaign conversion funnel", camp_funnel.sort_values("Orders", ascending=False))
cpl = ch_perf[["ChannelName", "SpendUsd"]].merge(lead_ch[["ChannelName", "Leads"]], on="ChannelName", how="left")
cpl["CostPerLead"] = (cpl.SpendUsd / cpl.Leads).round(2)
add(31, "cost_per_lead_by_channel", "Cost per lead by channel", cpl.sort_values("CostPerLead"))
add(32, "cost_per_acquisition_by_campaign", "Cost per acquisition by campaign", cp[["CampaignID", "CampaignName", "SpendUsd", "Orders", "Cpa"]].sort_values("Cpa"))
roas_m = m_sp[["Ym", "SpendUsd"]].merge(m_rev[["Ym", "RevenueUsd"]], on="Ym", how="left").fillna(0)
roas_m["Roas"] = (roas_m.RevenueUsd / roas_m.SpendUsd).round(2)
add(33, "monthly_roas", "Monthly ROAS", roas_m[["Ym", "SpendUsd", "RevenueUsd", "Roas"]])
share = ch_perf[["ChannelName", "SpendUsd"]].copy()
share["SpendSharePct"] = (100 * share.SpendUsd / share.SpendUsd.sum()).round(2)
add(34, "spend_share_by_channel", "Marketing spend share by channel", share.sort_values("SpendSharePct", ascending=False))
add(35, "revenue_by_month", "Revenue by month", m_rev[["Ym", "Orders", "RevenueUsd"]])
conv_m = lead.groupby("Ym").agg(Leads=("LeadID", "count"), Conversions=("ConvertedFlag", "sum")).reset_index()
conv_m["LeadConversionPct"] = (100 * conv_m.Conversions / conv_m.Leads).round(2)
add(36, "conversion_rate_trend", "Conversion rate trend", conv_m)
new_ch = fs.groupby("ChannelName").size().rename("NewCustomers").reset_index()
cac = ch_perf[["ChannelName", "SpendUsd"]].merge(new_ch, on="ChannelName", how="left").fillna(0)
cac["Cac"] = (cac.SpendUsd / cac.NewCustomers).round(2)
add(37, "cac_by_channel", "Customer acquisition cost by channel", cac.sort_values("Cac"))
ratio = clv_ch[["ChannelName", "ClvProxy"]].merge(cac[["ChannelName", "Cac"]], on="ChannelName")
ratio["ClvCacRatio"] = (ratio.ClvProxy / ratio.Cac).round(2)
add(38, "clv_cac_ratio_by_channel", "CLV to CAC ratio by channel", ratio.sort_values("ClvCacRatio", ascending=False))
add(39, "customers_by_acquisition_channel", "Customer count by acquisition channel", acq_ch_df.rename(columns={"NewCustomers": "Customers"}))
sale["PurchaseType"] = np.where(sale.DateKey == sale.CustomerID.map(first.FirstKey), "First purchase", "Repeat purchase")
pt = sale.groupby("PurchaseType").agg(Orders=("SaleID", "count"), RevenueUsd=("RevenueUsd", "sum")).reset_index()
pt["RevenueSharePct"] = (100 * pt.RevenueUsd / pt.RevenueUsd.sum()).round(2)
add(40, "first_vs_repeat_revenue", "First-time vs repeat purchase revenue", pt)
lead["Dow"] = lead.DateKey.map(dict(zip(date.DateKey, date.DayOfWeek)))
dow = lead.groupby("Dow").agg(Leads=("LeadID", "count"), Conversions=("ConvertedFlag", "sum")).reset_index()
dow["ConversionRatePct"] = (100 * dow.Conversions / dow.Leads).round(2)
order_dow = {"Mon": 1, "Tue": 2, "Wed": 3, "Thu": 4, "Fri": 5, "Sat": 6, "Sun": 7}
dow["o"] = dow.Dow.map(order_dow)
add(41, "conversion_by_day_of_week", "Conversion rate by day of week", dow.sort_values("ConversionRatePct", ascending=False).drop(columns="o"))
add(42, "top_campaigns_by_conversions", "Top campaigns by conversions", cp.sort_values("Orders", ascending=False).head(5)[["CampaignName", "ChannelName", "Orders", "RevenueUsd"]])
util = camp[["CampaignID", "CampaignName", "BudgetUsd"]].merge(camp_sp[["CampaignID", "SpendUsd"]], on="CampaignID", how="left").fillna(0)
util["UtilizationPct"] = (100 * util.SpendUsd / util.BudgetUsd.replace(0, np.nan)).round(2)
add(43, "campaign_budget_utilization", "Campaign budget utilization", util.sort_values("UtilizationPct", ascending=False))
seg_perf = sale.assign(Segment=sale.CustomerID.map(seg)).groupby("Segment").agg(Customers=("CustomerID", "nunique"), Orders=("SaleID", "count"), RevenueUsd=("RevenueUsd", "sum")).reset_index()
seg_perf["AvgOrderValue"] = (seg_perf.RevenueUsd / seg_perf.Orders).round(2)
seg_perf["RevenueUsd"] = seg_perf.RevenueUsd.round(2)
add(44, "customer_segment_performance", "Customer segment performance", seg_perf.sort_values("RevenueUsd", ascending=False))
life["Segment"] = life.CustomerID.map(seg)
ret_seg = life.groupby("Segment").agg(Customers=("CustomerID", "count"), AvgActiveMonths=("LifetimeMonths", "mean")).reset_index()
ret_seg["AvgActiveMonths"] = ret_seg.AvgActiveMonths.round(2)
add(45, "retention_by_segment", "Retention by segment (average active months)", ret_seg.sort_values("AvgActiveMonths", ascending=False))
dq1 = pd.DataFrame({"BadSpendRows": [int((spend.SpendUsd < 0).sum() + (spend.Impressions <= 0).sum())],
                    "BadClickRows": [int((spend.Clicks > spend.Impressions).sum())],
                    "BadSaleRows": [int((sale.RevenueUsd <= 0).sum())],
                    "BadLeadRows": [int((~lead.ConvertedFlag.isin([0, 1])).sum())]})
add(46, "dq_null_invalid", "Data quality: null and invalid records", dq1)
dq2 = pd.DataFrame({"OrphanSaleCustomer": [int((~sale.CustomerID.isin(cust.CustomerID)).sum())],
                    "OrphanSaleCampaign": [int((~sale.CampaignID.isin(camp.CampaignID)).sum())],
                    "OrphanLeadCampaign": [int((~lead.CampaignID.isin(camp.CampaignID)).sum())],
                    "OrphanSpendDate": [int((~spend.DateKey.isin(date.DateKey)).sum())]})
add(47, "dq_orphans", "Data quality: orphan foreign keys", dq2)
ctrl = pd.DataFrame({"Customers": [cust.CustomerID.nunique()], "Campaigns": [camp.CampaignID.nunique()], "Orders": [len(sale)], "Leads": [len(lead)],
                     "SpendUsd": [round(spend.SpendUsd.sum(), 2)], "RevenueUsd": [round(sale.RevenueUsd.sum(), 2)],
                     "Roas": [round(sale.RevenueUsd.sum() / spend.SpendUsd.sum(), 2)], "AvgOrderValue": [round(sale.RevenueUsd.mean(), 2)]})
add(48, "kpi_control_totals", "KPI control totals", ctrl)

plt.rcParams.update({"figure.dpi": 140, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9})
def save(fig, name):
    fig.tight_layout(); fig.savefig(CH / name); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 3.6))
x = np.arange(len(roas_m)); ax.plot(x, roas_m.SpendUsd / 1000, label="Spend ($k)", color="#b45309")
ax.plot(x, roas_m.RevenueUsd / 1000, label="Revenue ($k)", color="#0f766e")
ax.set_xticks(x[::3]); ax.set_xticklabels(roas_m.Ym[::3], rotation=45, ha="right"); ax.legend(frameon=False); ax.set_title("Monthly spend vs revenue")
save(fig, "monthly_spend_revenue.png")
fig, ax = plt.subplots(figsize=(7, 3.6))
s3 = ch_perf.sort_values("SpendUsd"); ax.barh(s3.ChannelName, s3.SpendUsd, color="#0f766e"); ax.set_title("Ad spend by channel ($)")
save(fig, "spend_by_channel.png")
fig, ax = plt.subplots(figsize=(7, 3.6))
s4 = ch_perf.sort_values("Roas"); ax.barh(s4.ChannelName, s4.Roas, color="#b45309"); ax.set_title("ROAS by channel")
save(fig, "roas_by_channel.png")
fig, ax = plt.subplots(figsize=(8, 3.6))
r18 = act.dropna(); x = np.arange(len(r18)); ax.plot(x, r18.RetentionRatePct, color="#0f766e"); ax.set_ylim(0, 110)
ax.set_xticks(x[::3]); ax.set_xticklabels(r18.DateKey.astype(str)[::3], rotation=45, ha="right"); ax.set_title("Monthly retention rate (%)")
save(fig, "retention_trend.png")
fig, ax = plt.subplots(figsize=(7, 3.6))
s22 = clv_ch.sort_values("ClvProxy"); ax.barh(s22.ChannelName, s22.ClvProxy, color="#7c3aed"); ax.set_title("CLV proxy by acquisition channel ($)")
save(fig, "clv_by_channel.png")
fig, ax = plt.subplots(figsize=(6.5, 3.4))
ax.bar(seg_rev.Segment, seg_rev.RevenueUsd / 1000, color="#0f766e"); ax.set_title("Revenue by segment ($k)")
save(fig, "revenue_by_segment.png")

summary = {
    "customers": int(cust.CustomerID.nunique()), "campaigns": int(camp.CampaignID.nunique()),
    "orders": int(len(sale)), "leads": int(len(lead)),
    "ad_spend_usd": round(float(spend.SpendUsd.sum()), 2), "revenue_usd": round(float(sale.RevenueUsd.sum()), 2),
    "roas": round(float(sale.RevenueUsd.sum() / spend.SpendUsd.sum()), 2),
    "avg_order_value": round(float(sale.RevenueUsd.mean()), 2),
    "cpa": round(float(spend.SpendUsd.sum() / len(sale)), 2),
    "conversion_rate_pct": round(100 * float(len(sale)) / len(lead), 2),
    "retention_rate_pct": round(float(act.RetentionRatePct.dropna().mean()), 2),
    "avg_clv_usd": round(float(sale.RevenueUsd.sum() / cust.CustomerID.nunique()), 2),
    "dq_issues": int(dq1.values.sum() + dq2.values.sum()),
}
meta = {"phase": 14, "title": "Marketing & Customer Intelligence", "steps": len(res), "results": res, "summary": summary}
(OUT / "summary.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print("results", len(res))
print(json.dumps(summary, indent=1))
