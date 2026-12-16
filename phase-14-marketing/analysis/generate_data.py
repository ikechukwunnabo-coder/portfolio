from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1] / "data"
root.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(1404)

dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")
DimDate = pd.DataFrame({
    "DateKey": dates.strftime("%Y%m%d").astype(int),
    "FullDate": dates.strftime("%Y-%m-%d"),
    "Year": dates.year,
    "Month": dates.month,
    "MonthName": dates.strftime("%b"),
    "Quarter": "Q" + ((dates.month - 1) // 3 + 1).astype(str),
    "DayOfWeekNum": dates.dayofweek + 1,
    "DayOfWeek": dates.strftime("%a"),
})

channels = [
    (1, "Google Search", "Search", "Paid"),
    (2, "Meta Social", "Social", "Paid"),
    (3, "Email Marketing", "Email", "Owned"),
    (4, "Programmatic Display", "Display", "Paid"),
    (5, "Influencer Network", "Influencer", "Paid"),
    (6, "TV Advertising", "TV", "Paid"),
    (7, "Radio Spots", "Radio", "Paid"),
]
DimChannel = pd.DataFrame(channels, columns=["ChannelID", "ChannelName", "ChannelGroup", "ChannelType"])

rows, cid = [], 1
for ch_id, ch_name, group, _ in channels:
    for k in (1, 2):
        start = pd.Timestamp("2024-01-01") + pd.to_timedelta(int(rng.integers(0, 150)), unit="D")
        end = pd.Timestamp("2025-12-31") - pd.to_timedelta(int(rng.integers(0, 120)), unit="D")
        obj = "Conversion" if group in ("Search", "Social") else ("Retention" if group == "Email" else "Awareness")
        rows.append({"CampaignID": cid, "CampaignCode": f"CMP{cid:03d}", "CampaignName": f"{ch_name} {k}",
                     "ChannelID": ch_id, "StartDate": start.strftime("%Y-%m-%d"), "EndDate": end.strftime("%Y-%m-%d"),
                     "Objective": obj})
        cid += 1
DimCampaign = pd.DataFrame(rows)

segments = ["Consumer", "SMB", "Mid-Market", "Enterprise"]
segp = [0.50, 0.25, 0.15, 0.10]
cities = ["Lagos", "Abuja", "Port Harcourt", "Ibadan", "Enugu", "Kano"]
base_value = {"Consumer": 65, "SMB": 220, "Mid-Market": 800, "Enterprise": 2600}
cust = []
for i in range(1, 1201):
    seg = rng.choice(segments, p=segp)
    signup = pd.Timestamp("2024-01-01") + pd.to_timedelta(int(rng.integers(0, 660)), unit="D")
    cust.append({"CustomerID": i, "CustomerCode": f"CUS{i:05d}", "Segment": seg,
                 "City": rng.choice(cities), "SignupDate": signup.strftime("%Y-%m-%d")})
DimCustomer = pd.DataFrame(cust)

ch_ids = [c[0] for c in channels]
ch_w = np.array([0.28, 0.24, 0.14, 0.12, 0.10, 0.07, 0.05])
camp_by_ch = {ch: DimCampaign[DimCampaign.ChannelID == ch]["CampaignID"].tolist() for ch in ch_ids}
sales, sid = [], 1
for c in DimCustomer.itertuples():
    d = pd.Timestamp(c.SignupDate) + pd.to_timedelta(int(rng.integers(0, 21)), unit="D")
    n = min(int(1 + rng.poisson(0.8)), 6)
    for k in range(n):
        if d > pd.Timestamp("2025-12-31"):
            break
        ch = int(rng.choice(ch_ids, p=ch_w))
        sales.append({"SaleID": sid, "DateKey": int(d.strftime("%Y%m%d")), "SaleDate": d.strftime("%Y-%m-%d"),
                      "CustomerID": c.CustomerID, "CampaignID": int(rng.choice(camp_by_ch[ch])),
                      "RevenueUsd": round(float(base_value[c.Segment] * rng.lognormal(0, 0.4)), 2)})
        sid += 1
        d = d + pd.to_timedelta(int(rng.integers(25, 200)), unit="D")
FactSale = pd.DataFrame(sales)
FactSale["ChannelID"] = FactSale.CampaignID.map(DimCampaign.set_index("CampaignID").ChannelID)
rev_ch = FactSale.groupby("ChannelID").RevenueUsd.sum()

roas_target = {1: 6.0, 2: 4.0, 3: 9.0, 4: 2.2, 5: 2.8, 6: 1.2, 7: 1.0}
ctr = {1: 0.035, 2: 0.012, 3: 0.025, 4: 0.004, 5: 0.009, 6: 0.0015, 7: 0.002}
cpm = {1: 12, 2: 9, 3: 3, 4: 5, 5: 14, 6: 22, 7: 6}
spend, aid = [], 1
for c in DimCampaign.itertuples():
    days = pd.date_range(c.StartDate, c.EndDate, freq="D")
    n_ch = int((DimCampaign.ChannelID == c.ChannelID).sum())
    target = rev_ch.get(c.ChannelID, 0) / roas_target[c.ChannelID] / n_ch
    w = rng.uniform(0.6, 1.4, size=len(days))
    w = w / w.sum()
    for dt, wi in zip(days, w):
        s = target * wi
        imp = max(1, int(s / cpm[c.ChannelID] * 1000 * rng.uniform(0.9, 1.1)))
        spend.append({"AdSpendID": aid, "DateKey": int(dt.strftime("%Y%m%d")), "CampaignID": c.CampaignID,
                      "SpendUsd": round(s, 2), "Impressions": imp,
                      "Clicks": max(0, int(imp * ctr[c.ChannelID] * rng.uniform(0.8, 1.2)))})
        aid += 1
FactAdSpend = pd.DataFrame(spend)
sp_camp = FactAdSpend.groupby("CampaignID").SpendUsd.sum()
DimCampaign["BudgetUsd"] = DimCampaign.CampaignID.map(lambda x: round(float(sp_camp.get(x, 0)) / rng.uniform(0.65, 0.95), 2))

conv_ch = FactSale.groupby("ChannelID").size().to_dict()
lead_rate = {1: 0.30, 2: 0.22, 3: 0.35, 4: 0.15, 5: 0.18, 6: 0.10, 7: 0.08}
leads, lid = [], 1
for ch in ch_ids:
    conv = int(conv_ch.get(ch, 0))
    n = int(round(conv / lead_rate[ch]))
    n = max(n, conv)
    flags = [1] * conv + [0] * (n - conv)
    rng.shuffle(flags)
    for f in flags:
        dt = pd.Timestamp("2024-01-01") + pd.to_timedelta(int(rng.integers(0, 731)), unit="D")
        leads.append({"LeadID": lid, "DateKey": int(dt.strftime("%Y%m%d")),
                      "CampaignID": int(rng.choice(camp_by_ch[ch])), "ConvertedFlag": f})
        lid += 1
FactLead = pd.DataFrame(leads)
FactLead["ChannelID"] = FactLead.CampaignID.map(DimCampaign.set_index("CampaignID").ChannelID)

first = FactSale.groupby("CustomerID").agg(First=("SaleDate", "min"), Rev=("RevenueUsd", "sum"))
cm, mid = [], 1
for c in DimCustomer.itertuples():
    if c.CustomerID not in first.index:
        continue
    f = first.loc[c.CustomerID]
    start = pd.Timestamp(f.First).replace(day=1)
    avail = len(pd.date_range(start, "2025-12-01", freq="MS"))
    n = max(1, min(int(rng.geometric(0.07)), avail))
    per = round(float(f.Rev) / n, 2)
    vals = [per] * n
    vals[-1] = round(float(f.Rev) - sum(vals[:-1]), 2)
    for k, v in enumerate(vals):
        m = start + pd.DateOffset(months=k)
        cm.append({"CustMonthID": mid, "DateKey": int(m.strftime("%Y%m%d")), "MonthStart": m.strftime("%Y-%m-%d"),
                   "CustomerID": c.CustomerID, "ActiveFlag": 1, "RevenueUsd": v})
        mid += 1
FactCustomerMonthly = pd.DataFrame(cm)

for name, df in [("DimDate", DimDate), ("DimChannel", DimChannel), ("DimCampaign", DimCampaign),
                 ("DimCustomer", DimCustomer), ("FactAdSpend", FactAdSpend), ("FactLead", FactLead),
                 ("FactSale", FactSale), ("FactCustomerMonthly", FactCustomerMonthly)]:
    df.to_csv(root / f"{name}.csv", index=False)
    print(name, len(df))
