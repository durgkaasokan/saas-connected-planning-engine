# CloudPulse Analytics — B2B SaaS Connected Planning Engine

An end-to-end B2B SaaS revenue analytics and scenario forecasting project built with **Databricks**, **Tableau**, and **Power BI**. This project diagnoses historical Annual Recurring Revenue (ARR) slippage, quantifies unbilled API overage leakage, isolates high-risk "shelfware" accounts, and models 2027 recovery scenarios to guide executive pricing and retention decisions.

* 🔗 **Live Interactive Dashboard:** [Explore on Tableau Public](https://public.tableau.com/views/CloudPulseSaaSPlanning/CloudPulseExecutiveSummary?:language=en-GB&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)
* 💼 **Connect:** [LinkedIn — Durgka Asokan](https://www.linkedin.com/in/durgka-asokan-a40882275/)

---

## 🎯 Business Problem

B2B SaaS companies often track headline ARR while missing underlying revenue leaks—such as customers exceeding API usage limits without overage billing, or enterprise accounts renewing at low seat utilization ("shelfware") right before churning. 

This engine connects cleaned telemetry and subscription data to forward-looking scenario models so leadership can compare **status quo**, **usage billing**, and **full pricing + retention** strategies side by side.

---

## 🏗️ Architecture & Data Pipeline

1. **Data Engineering (Databricks — PySpark & Delta Lake):**
   * Structured across a **Bronze → Silver → Gold** medallion architecture to ingest raw subscription, seat utilization, and API usage logs.
   * Cleaned anomalies, standardized monthly grain, calculated churn risk buckets (`Low`, `Medium`, `High`), and generated forecast-ready summary tables (`plan_scenarios_forecast.csv` and segment rollups).
2. **Diagnostic Analytics (Tableau Public):**
   * Focused on root-cause visibility: historical ARR by plan tier (`Starter`, `Pro`, `Enterprise`), unbilled API overage trends, and a seat-utilization scatter plot isolating shelfware accounts.
3. **Executive Scenario Planning (Power BI Service):**
   * Focused on decision-making: monthly KPI summary cards (`Beginning ARR`, `Churned ARR`, `Contraction ARR`, `Expansion ARR`), interactive month and scenario slicers, and a segment-level upside comparison.

---

## 📌 Key Findings & 2027 Forecast

* **Historical ARR Slippage:** Total ARR peaked above **$15M in late 2025** before drifting down toward **~$13M by December 2026**.
* **Unbilled API Overage Leakage:** Customers generated **$6K–$7K/month** in unbilled API overages throughout 2026.
* **Shelfware Churn Risk:** A distinct cluster of **$85K+ Enterprise accounts** sits at **under 25% average seat utilization**, signaling immediate renewal and downsell risk.
* **2027 Scenario Comparison ($3M+ Recovery Swing):**
  | Scenario | Dec 2027 Projected ARR | Strategic Takeaway |
  | :--- | :--- | :--- |
  | **1_Baseline_Status_Quo** | **Under $11M** (down from ~$13M in Jan) | Continued churn and contraction erode ~$2M+ in a single year. |
  | **2_Usage_Overage_Only** | **~$11M** | Billing for extra API usage slows leakage slightly, but does **not** reverse the downward trend. |
  | **3_Full_Pricing_&_Retention_Transform** | **Over $14M** | Combining pricing alignment with proactive retention creates a **$3M+ upside**, led by **Mid-Market** and **Enterprise** segments. |

---

## 💡 Strategic Recommendations

* **Target High-Value Shelfware Early:** Trigger Customer Success outreach for **$85K+ accounts below 25% seat utilization** 90–120 days ahead of renewal.
* **Monetize API Overages Without Relying on Them Alone:** Enable automated usage-based billing to capture the **$6K–$7K/month** gap, while pairing it with core retention initiatives.
* **Prioritize Mid-Market & Enterprise:** Focus transformation resources on **Mid-Market** and **Enterprise** cohorts, where the largest dollar swing occurs under the full intervention model.

---

## 📊 Dashboards & Visualizations

### 1. Revenue Diagnostics | Built in Tableau
Tracks historical ARR by plan tier alongside unbilled API overages, flags low-utilization shelfware accounts, and compares 2027 scenario trajectories.

![Tableau Revenue Diagnostics Dashboard](./screenshots/tableau-dashboard.png)

### 2. 2027 Scenario Planning | Built in Power BI
Executive planning view featuring monthly KPI cards, interactive slicers, and segment-level upside across `Mid-Market`, `Enterprise`, and `SMB`.

![Power BI Scenario Planning Dashboard](./screenshots/powerbi-dashboard.png)


---

## 🛠️ Tech Stack

* **Data Processing:** Databricks, PySpark, Delta Lake, SQL
* **Business Intelligence:** Tableau Public, Power BI Service
* **Domain & Planning:** B2B SaaS metrics (ARR, Churn, Contraction, Expansion, Seat Utilization, Connected Planning)
