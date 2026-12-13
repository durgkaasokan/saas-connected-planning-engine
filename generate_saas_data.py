import numpy as np
import pandas as pd

np.random.seed(42)

N_ACCOUNTS = 500
MONTHS = pd.date_range(start="2025-01-01", periods=24, freq="MS")

REGIONS = ["AMER", "EMEA", "APAC"]
SEGMENTS = ["SMB", "Mid-Market", "Enterprise"]
TIERS = {
    "Starter": {"price_per_seat": 30, "default_seats": 10, "api_limit": 2000, "cogs_rate": 0.18},
    "Pro": {"price_per_seat": 65, "default_seats": 25, "api_limit": 10000, "cogs_rate": 0.22},
    "Enterprise": {"price_per_seat": 120, "default_seats": 60, "api_limit": 50000, "cogs_rate": 0.25},
}

accounts = []
for i in range(1, N_ACCOUNTS + 1):
    acc_id = f"ACC-{i:04d}"
    segment = np.random.choice(SEGMENTS, p=[0.45, 0.35, 0.20])
    region = np.random.choice(REGIONS, p=[0.50, 0.30, 0.20])
    
    if segment == "SMB":
        tier = np.random.choice(["Starter", "Pro"], p=[0.75, 0.25])
    elif segment == "Mid-Market":
        tier = np.random.choice(["Pro", "Enterprise"], p=[0.70, 0.30])
    else:
        tier = np.random.choice(["Pro", "Enterprise"], p=[0.20, 0.80])
        
    signup_month = np.random.choice(MONTHS[:12])
    renewal_month_num = pd.Timestamp(signup_month).month
    
    if tier == "Enterprise" and np.random.rand() < 0.45:
        archetype = "Shelfware_Risk"
    elif tier == "Pro" and np.random.rand() < 0.45:
        archetype = "API_Overuser"
    else:
        archetype = "Healthy"
        
    accounts.append({
        "account_id": acc_id,
        "account_name": f"Client_{i:04d}_Corp",
        "region": region,
        "segment": segment,
        "initial_tier": tier,
        "signup_date": pd.Timestamp(signup_month).strftime("%Y-%m-%d"),
        "renewal_month": renewal_month_num,
        "archetype": archetype
    })

df_accounts = pd.DataFrame(accounts)

sub_records = []
usage_records = []

for _, acc in df_accounts.iterrows():
    acc_id = acc["account_id"]
    tier = acc["initial_tier"]
    archetype = acc["archetype"]
    signup_dt = pd.Timestamp(acc["signup_date"])
    
    seats = TIERS[tier]["default_seats"]
    mrr = seats * TIERS[tier]["price_per_seat"]
    status = "Active"
    
    for m_dt in MONTHS:
        if m_dt < signup_dt or status == "Churned":
            continue
            
        beg_arr = mrr * 12
        expansion_arr = 0.0
        contraction_arr = 0.0
        churned_arr = 0.0
        
        if archetype == "Shelfware_Risk":
            active_users = max(2, int(seats * np.random.uniform(0.10, 0.24)))
            api_calls = int(TIERS[tier]["api_limit"] * np.random.uniform(0.15, 0.35))
            tickets = np.random.poisson(2.5)
        elif archetype == "API_Overuser":
            active_users = int(seats * np.random.uniform(0.75, 0.98))
            api_calls = int(TIERS[tier]["api_limit"] * np.random.uniform(2.5, 6.0))
            tickets = np.random.poisson(1.8)
        else:
            active_users = int(seats * np.random.uniform(0.55, 0.88))
            api_calls = int(TIERS[tier]["api_limit"] * np.random.uniform(0.40, 0.90))
            tickets = np.random.poisson(0.8)
            
        is_renewal = (m_dt.month == acc["renewal_month"]) and (m_dt > signup_dt)
        if is_renewal:
            seat_util = active_users / seats
            if seat_util < 0.25 and np.random.rand() < 0.55:
                churned_arr = beg_arr
                end_arr = 0.0
                status = "Churned"
            elif seat_util > 0.80 and np.random.rand() < 0.40:
                added_seats = max(2, int(seats * 0.20))
                seats += added_seats
                expansion_arr = added_seats * TIERS[tier]["price_per_seat"] * 12
                end_arr = beg_arr + expansion_arr
                mrr = end_arr / 12
            else:
                end_arr = beg_arr
        else:
            end_arr = beg_arr
            
        excess_calls = max(0, api_calls - TIERS[tier]["api_limit"])
        unbilled_overage_value = excess_calls * 0.002
        monthly_cogs = (mrr * TIERS[tier]["cogs_rate"]) + (excess_calls * 0.0012)
        
        sub_records.append({
            "month": m_dt.strftime("%Y-%m-%d"),
            "account_id": acc_id,
            "plan_tier": tier,
            "contracted_seats": seats,
            "beginning_arr": round(beg_arr, 2),
            "expansion_arr": round(expansion_arr, 2),
            "contraction_arr": round(contraction_arr, 2),
            "churned_arr": round(churned_arr, 2),
            "ending_arr": round(end_arr, 2),
            "monthly_cogs": round(monthly_cogs, 2),
            "status": status
        })
        
        usage_records.append({
            "month": m_dt.strftime("%Y-%m-%d"),
            "account_id": acc_id,
            "active_users": active_users,
            "api_calls_consumed": api_calls,
            "api_tier_limit": TIERS[tier]["api_limit"],
            "unbilled_overage_value": round(unbilled_overage_value, 2),
            "support_tickets": tickets
        })

df_accounts.drop(columns=["archetype"]).to_csv("data/raw/accounts.csv", index=False)
pd.DataFrame(sub_records).to_csv("data/raw/subscriptions.csv", index=False)
pd.DataFrame(usage_records).to_csv("data/raw/product_usage.csv", index=False)

print("SUCCESS! Generated accounts.csv, subscriptions.csv, and product_usage.csv inside data/raw/")