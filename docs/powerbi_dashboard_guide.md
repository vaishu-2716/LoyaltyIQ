# Power BI Dashboard – Build Guide

Build time: about 2 hours. Needs **Power BI Desktop** (free, Windows only – Microsoft Store).
On a Mac, use a Windows lab computer at college.

The dashboard has 4 pages. All data comes from the `data/output/` folder.

---

## Step 1 – Load the data

1. Open Power BI Desktop → **Blank report**.
2. **Home → Get data → Text/CSV**.
3. Load these files one at a time from `data/output/`, clicking **Load** each time:
   - `customer_segments.csv`
   - `monthly_kpis.csv`
   - `segment_summary.csv`
   - `at_risk_customers.csv`
   - `reward_summary.csv`
   - `redeemer_comparison.csv`
4. In the **Data** pane, click `monthly_kpis` → select column `month_start` → **Column tools → Data type → Date**.

## Step 2 – Relationship

1. Go to **Model view** (left sidebar, third icon).
2. Drag `at_risk_customers[customer_id]` onto `customer_segments[customer_id]`.
3. Set it to **One to one**, cross-filter **Both** → **OK**.

## Step 3 – Measures

Click `customer_segments` → **Home → New measure**, and create each one:

```DAX
Total Members = COUNTROWS(customer_segments)

Active Members 90d = CALCULATE(COUNTROWS(customer_segments), customer_segments[recency_days] <= 90)

Total Revenue = SUM(customer_segments[monetary])

Avg Order Value = DIVIDE([Total Revenue], SUM(customer_segments[frequency]))

Redemption Rate = DIVIDE(SUM(customer_segments[points_redeemed]), SUM(customer_segments[points_earned]))

Unredeemed Points = SUM(customer_segments[points_balance])

At Risk Members = COUNTROWS(at_risk_customers)

At Risk Revenue 12m = SUM(at_risk_customers[spend_last_12m])
```

Format: select `Redemption Rate` → **Measure tools → %**. Select the revenue measures → **Measure tools → Currency → ₹**.

## Step 4 – Theme

**View → Themes → Executive** (clean blue). Use the same colours on every page.

---

## Page 1 – Program Overview

| Visual | Settings |
|---|---|
| 5 × **Card** | Total Members, Active Members 90d, Total Revenue, Avg Order Value, Redemption Rate |
| **Line chart** | X-axis: `monthly_kpis[month_start]`, Y-axis: `revenue`. Title: "Monthly Revenue" |
| **Line chart** | X-axis: `month_start`, Y-axis: `active_customers`. Title: "Monthly Active Members" |
| **Clustered column chart** | X-axis: `month_start`, Y-axis: `new_members`. Title: "New Members per Month" |

## Page 2 – Customer Segments

| Visual | Settings |
|---|---|
| **Clustered bar chart** | Y-axis: `segment_summary[segment]`, X-axis: `pct_revenue`. Sort descending. Title: "Share of Revenue by Segment" |
| **Clustered bar chart** | Y-axis: `segment`, X-axis: `customers`. Title: "Members by Segment" |
| **Table** | From `segment_summary`: segment, customers, pct_customers, pct_revenue, avg_lifetime_spend, avg_recency_days |
| **Slicers** | `customer_segments[tier]`, `customer_segments[city]` |

Insight text box: *"Champions are 25.9% of buyers but bring 63.0% of revenue."*

## Page 3 – Retention Risk (most important page)

| Visual | Settings |
|---|---|
| 3 × **Card** | At Risk Members, At Risk Revenue 12m, `SUM(at_risk_customers[points_balance])` |
| **Clustered column chart** | X-axis: `at_risk_customers[value_band]`, Y-axis: Count of `customer_id`. Title: "At-Risk Members by Value" |
| **Clustered bar chart** | Y-axis: `at_risk_customers[segment]`, X-axis: Count of `customer_id` |
| **Table** | customer_id, tier, value_band, monetary, recency_days, times_normal_gap, points_balance. Sort by monetary descending. Title: "Win-Back Target List" |
| **Slicers** | value_band, tier, city |

Insight text box: *"429 members at risk – Rs.1.31 Cr spent in last 12 months. 208 are high-value."*

## Page 4 – Rewards & Redemption

| Visual | Settings |
|---|---|
| **Clustered bar chart** | Y-axis: `reward_summary[reward_type]`, X-axis: `points_redeemed`. Title: "Points Redeemed by Reward" |
| **Table** | All columns of `redeemer_comparison` |
| **Line chart** | X-axis: `monthly_kpis[month_start]`, Y-axis: `points_earned` and `points_redeemed` |

Insight text box: *"Members who redeem spend 6.8x more and are far more likely to stay active."*

---

## Step 5 – Finish

1. Add a title text box at the top of each page: **LoyaltyIQ – [Page name]**.
2. **File → Save as** → `LoyaltyIQ_Dashboard.pbix` inside the `dashboard/` folder.
3. Take a screenshot of each page (Windows: **Win + Shift + S**) and save as `dashboard/page1_overview.png`, `page2_segments.png`, `page3_retention_risk.png`, `page4_rewards.png`.
4. These screenshots go in the README so recruiters can see the dashboard without Power BI.
