from pyspark.sql import functions as F
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

RAW_PATH = "/Volumes/workspace/default/saas_raw"
DB = "workspace.default"

# 0. CLEAN SLATE
for tbl in [
    "bronze_accounts",
    "bronze_subscriptions",
    "bronze_product_usage",
    "silver_subscription_telemetry",
    "gold_fact_monthly_arr",
    "gold_dim_account"
]:
    spark.sql("DROP TABLE IF EXISTS " + DB + "." + tbl)

# 1. BRONZE LAYER
df_acc_raw = spark.read.option("header", True).option("inferSchema", True).csv(RAW_PATH + "/accounts.csv")
df_sub_raw = spark.read.option("header", True).option("inferSchema", True).csv(RAW_PATH + "/subscriptions.csv")
df_usg_raw = spark.read.option("header", True).option("inferSchema", True).csv(RAW_PATH + "/product_usage.csv")

df_acc_raw.write.format("delta").mode("overwrite").saveAsTable(DB + ".bronze_accounts")
df_sub_raw.write.format("delta").mode("overwrite").saveAsTable(DB + ".bronze_subscriptions")
df_usg_raw.write.format("delta").mode("overwrite").saveAsTable(DB + ".bronze_product_usage")

# 2. SILVER LAYER
sub = spark.table(DB + ".bronze_subscriptions")
usg = spark.table(DB + ".bronze_product_usage")

df_silver = (
    sub.join(usg, on=["month", "account_id"], how="inner")
    .withColumn("seat_utilization_pct", F.round(F.col("active_users") / F.col("contracted_seats"), 4))
    .withColumn("api_utilization_pct", F.round(F.col("api_calls_consumed") / F.col("api_tier_limit"), 4))
    .withColumn("is_shelfware_risk", F.when(F.col("seat_utilization_pct") < 0.25, 1).otherwise(0))
    .withColumn("is_api_overuser", F.when(F.col("api_utilization_pct") > 1.0, 1).otherwise(0))
    .withColumn("gross_margin_dollars", F.round((F.col("ending_arr") / 12.0) - F.col("monthly_cogs"), 2))
)

df_silver.write.format("delta").mode("overwrite").saveAsTable(DB + ".silver_subscription_telemetry")

# 3. GOLD LAYER
silver = spark.table(DB + ".silver_subscription_telemetry")
accounts = spark.table(DB + ".bronze_accounts")

df_fact_arr = silver.select(
    "month", "account_id", "plan_tier", "contracted_seats",
    "beginning_arr", "expansion_arr", "contraction_arr", "churned_arr", "ending_arr",
    "monthly_cogs", "gross_margin_dollars", "seat_utilization_pct",
    "api_calls_consumed", "api_tier_limit", "unbilled_overage_value", "status"
)
df_fact_arr.write.format("delta").mode("overwrite").saveAsTable(DB + ".gold_fact_monthly_arr")

pdf_train = silver.groupBy("account_id").agg(
    F.avg("seat_utilization_pct").alias("avg_seat_util"),
    F.avg("api_utilization_pct").alias("avg_api_util"),
    F.sum("support_tickets").alias("total_tickets"),
    F.max(F.when(F.col("status") == "Churned", 1).otherwise(0)).alias("churned_flag")
).toPandas()

features = ["avg_seat_util", "avg_api_util", "total_tickets"]
clf = RandomForestClassifier(n_estimators=100, max_depth=4, random_state=42)
clf.fit(pdf_train[features], pdf_train["churned_flag"])

pdf_train["churn_risk_score"] = clf.predict_proba(pdf_train[features])[:, 1].round(3)
pdf_train["churn_risk_bucket"] = pd.cut(
    pdf_train["churn_risk_score"],
    bins=[-0.01, 0.30, 0.65, 1.01],
    labels=["Low", "Medium", "High"]
).astype(str)

df_scores = spark.createDataFrame(pdf_train[["account_id", "avg_seat_util", "avg_api_util", "churn_risk_score", "churn_risk_bucket"]])
df_dim_account = accounts.join(df_scores, on="account_id", how="left")
df_dim_account.write.format("delta").mode("overwrite").saveAsTable(DB + ".gold_dim_account")

# 4. EXPORT GOLD CSVs
latest_month = df_fact_arr.agg(F.max("month")).collect()[0][0]
df_latest_baseline = (
    df_fact_arr.filter((F.col("month") == latest_month) & (F.col("status") == "Active"))
    .join(df_dim_account.select("account_id", "region", "segment", "renewal_month", "churn_risk_score", "churn_risk_bucket"), on="account_id")
)

df_dim_account.toPandas().to_csv(RAW_PATH + "/gold_dim_account.csv", index=False)
df_fact_arr.toPandas().to_csv(RAW_PATH + "/gold_fact_monthly_arr.csv", index=False)
df_latest_baseline.toPandas().to_csv(RAW_PATH + "/gold_arr_baseline.csv", index=False)

print("SUCCESS! Latest active baseline month:", latest_month)
