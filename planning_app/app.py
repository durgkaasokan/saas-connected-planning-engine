import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="CloudPulse Connected Planning Engine", layout="wide")

@st.cache_data
def load_baseline():
    return pd.read_csv("data/gold/gold_arr_baseline.csv")

df_base = load_baseline()

st.title("CloudPulse Analytics: Connected Revenue & Pricing Engine")
st.caption("Architecture modeled on Anaplan D.I.S.C.O. Framework (Data Hub -> SYS -> INP -> CALC -> OUT)")

st.sidebar.header("INP01: Pricing & Overage Drivers")
pro_overage_fee = st.sidebar.slider("Pro Plan API Overage Fee ($ per 1k excess calls)", 0.0, 15.0, 8.0, 1.0)
ent_seat_discount_cap = st.sidebar.slider("Enterprise Right-Sizing Price Cut (%)", 0, 25, 10, 5)
shelfware_save_rate = st.sidebar.slider("CSM Intervention: Shelfware Churn Reduction (%)", 0, 80, 50, 5)
seat_expansion_lift = st.sidebar.slider("Healthy Account Seat Expansion Lift (%)", 0, 30, 15, 3)

def run_scenario(df, scenario_name, overage_rate, ent_discount, churn_reduction, exp_lift):
    records = []
    forecast_months = pd.date_range(start="2027-01-01", periods=12, freq="MS")
    
    for _, row in df.iterrows():
        curr_arr = row["ending_arr"]
        tier = row["plan_tier"]
        seat_util = row["seat_utilization_pct"]
        excess_calls = max(0, row["api_calls_consumed"] - row["api_tier_limit"])
        
        effective_churn_prob = max(row["churn_risk_score"], 0.65 if seat_util < 0.25 else 0.10)
        
        for m_dt in forecast_months:
            beg_arr = curr_arr
            expansion = 0.0
            overage_rev = 0.0
            contraction = 0.0
            churn = 0.0
            
            if tier == "Pro" and excess_calls > 0 and overage_rate > 0 and beg_arr > 0:
                overage_rev = (excess_calls / 1000.0) * overage_rate * 12
                
            if m_dt.month == row["renewal_month"] and beg_arr > 0:
                adjusted_prob = effective_churn_prob * (1 - churn_reduction)
                
                if adjusted_prob >= 0.45:
                    churn = beg_arr
                    curr_arr = 0.0
                elif tier == "Enterprise" and seat_util < 0.25 and ent_discount > 0:
                    contraction = beg_arr * ent_discount
                    curr_arr = beg_arr - contraction
                elif seat_util > 0.65:
                    expansion = beg_arr * exp_lift
                    curr_arr = beg_arr + expansion
                    
            records.append({
                "scenario": scenario_name,
                "month": m_dt.strftime("%Y-%m-%d"),
                "account_id": row["account_id"],
                "region": row["region"],
                "segment": row["segment"],
                "plan_tier": tier,
                "beginning_arr": round(beg_arr, 2),
                "expansion_arr": round(expansion, 2),
                "overage_arr": round(overage_rev, 2),
                "contraction_arr": round(contraction, 2),
                "churned_arr": round(churn, 2),
                "projected_ending_arr": round(curr_arr + overage_rev, 2)
            })
    return pd.DataFrame(records)

df_s1 = run_scenario(df_base, "1_Baseline_Status_Quo", 0.0, 0.0, 0.0, 0.03)
df_s2 = run_scenario(df_base, "2_Usage_Overage_Only", pro_overage_fee, 0.0, 0.0, 0.03)
df_s3 = run_scenario(df_base, "3_Full_Pricing_&_Retention_Transform", pro_overage_fee, ent_seat_discount_cap/100, shelfware_save_rate/100, seat_expansion_lift/100)

df_all_scenarios = pd.concat([df_s1, df_s2, df_s3], ignore_index=True)

tab_ux, tab_calc, tab_sys = st.tabs(["Executive Board (UX)", "CALC01 Scenario Waterfall", "SYS01 Account Hub"])

with tab_ux:
    st.subheader("12-Month Ending ARR Comparison by Pricing Scenario")
    dec_summary = df_all_scenarios[df_all_scenarios["month"] == "2027-12-01"].groupby("scenario").agg(
        Ending_ARR=("projected_ending_arr", "sum"),
        New_Overage_ARR=("overage_arr", "sum"),
        Churned_ARR=("churned_arr", "sum")
    ).reset_index()
    
    col1, col2, col3 = st.columns(3)
    base_end = dec_summary.loc[0, "Ending_ARR"]
    trans_end = dec_summary.loc[2, "Ending_ARR"]
    col1.metric("Baseline Ending ARR", f"${base_end:,.0f}")
    col2.metric("Transformed Ending ARR", f"${trans_end:,.0f}", f"+${trans_end - base_end:,.0f}")
    col3.metric("Recovered API Overage ARR", f"${dec_summary.loc[2, 'New_Overage_ARR']:,.0f}")
    
    fig = px.bar(
        dec_summary, x="scenario", y="Ending_ARR", color="scenario",
        text_auto=".3s", title="Projected Year-End ARR by Scenario"
    )
    fig.update_yaxes(range=[0, trans_end * 1.15])
    st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    if st.button("Export Forecast Scenarios to Power BI (data/plans/plan_scenarios_forecast.csv)", type="primary"):
        df_all_scenarios.to_csv("data/plans/plan_scenarios_forecast.csv", index=False)
        st.success("SUCCESS! Exported plan_scenarios_forecast.csv to data/plans/")

with tab_calc:
    st.dataframe(df_all_scenarios.head(100), use_container_width=True)

with tab_sys:
    st.dataframe(df_base, use_container_width=True)
