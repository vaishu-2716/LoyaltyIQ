-- LoyaltyIQ: analysis views (SQLite)
-- Analysis date = 2026-11-01 (the day after the data ends).
-- Each view answers one business question and is exported for Power BI.

------------------------------------------------------------------
-- Q1. What does each member look like? (one row per customer)
------------------------------------------------------------------
DROP VIEW IF EXISTS v_customer_metrics;
CREATE VIEW v_customer_metrics AS
WITH txn AS (
    SELECT customer_id,
           COUNT(*)                                   AS frequency,
           ROUND(SUM(amount_inr), 2)                  AS monetary,
           ROUND(AVG(amount_inr), 2)                  AS avg_order_value,
           MIN(transaction_date)                      AS first_purchase,
           MAX(transaction_date)                      AS last_purchase,
           SUM(points_earned)                         AS points_earned,
           ROUND(SUM(CASE WHEN transaction_date >= '2025-11-01' THEN amount_inr ELSE 0 END), 2) AS spend_last_12m
    FROM transactions
    GROUP BY customer_id
),
red AS (
    SELECT customer_id,
           COUNT(*)              AS redemptions,
           SUM(points_redeemed)  AS points_redeemed
    FROM redemptions
    GROUP BY customer_id
)
SELECT c.customer_id, c.join_date, c.city, c.age_group, c.gender, c.preferred_channel,
       t.frequency, t.monetary, t.avg_order_value, t.first_purchase, t.last_purchase,
       CAST(julianday('2026-11-01') - julianday(t.last_purchase) AS INTEGER) AS recency_days,
       -- average days between purchases (NULL for one-time buyers)
       CASE WHEN t.frequency > 1
            THEN ROUND((julianday(t.last_purchase) - julianday(t.first_purchase)) / (t.frequency - 1), 1)
       END AS avg_days_between_purchases,
       t.spend_last_12m,
       t.points_earned,
       COALESCE(r.points_redeemed, 0)                      AS points_redeemed,
       t.points_earned - COALESCE(r.points_redeemed, 0)    AS points_balance,
       COALESCE(r.redemptions, 0)                          AS redemptions,
       -- tier rule: based on spend in the last 12 months
       CASE WHEN t.spend_last_12m >= 60000 THEN 'Platinum'
            WHEN t.spend_last_12m >= 25000 THEN 'Gold'
            ELSE 'Silver' END                              AS tier
FROM customers c
JOIN txn t      ON t.customer_id = c.customer_id
LEFT JOIN red r ON r.customer_id = c.customer_id;

------------------------------------------------------------------
-- Q2. Which segment does each member belong to? (RFM segmentation)
--     Recency, Frequency, Monetary each scored 1 (worst) to 5 (best).
------------------------------------------------------------------
DROP VIEW IF EXISTS v_rfm_segments;
CREATE VIEW v_rfm_segments AS
WITH scored AS (
    SELECT *,
           NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,   -- more recent = higher
           NTILE(5) OVER (ORDER BY frequency ASC)     AS f_score,
           NTILE(5) OVER (ORDER BY monetary ASC)      AS m_score
    FROM v_customer_metrics
)
SELECT *,
       r_score || f_score || m_score AS rfm_code,
       CASE
           WHEN r_score >= 4 AND f_score >= 4                 THEN 'Champions'
           WHEN r_score = 3  AND f_score >= 4                 THEN 'Loyal Customers'
           WHEN r_score >= 4 AND f_score BETWEEN 2 AND 3      THEN 'Potential Loyalists'
           WHEN r_score >= 4 AND f_score = 1                  THEN 'New Customers'
           WHEN r_score <= 2 AND f_score >= 4                 THEN 'Cannot Lose Them'
           WHEN r_score = 2  AND f_score BETWEEN 2 AND 3      THEN 'At Risk'
           WHEN r_score = 3  AND f_score <= 3                 THEN 'Need Attention'
           ELSE 'Lost'
       END AS segment
FROM scored;

------------------------------------------------------------------
-- Q3. How big and valuable is each segment?
------------------------------------------------------------------
DROP VIEW IF EXISTS v_segment_summary;
CREATE VIEW v_segment_summary AS
SELECT segment,
       COUNT(*)                                         AS customers,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM v_rfm_segments), 1) AS pct_customers,
       ROUND(SUM(monetary), 0)                          AS total_revenue,
       ROUND(100.0 * SUM(monetary) / (SELECT SUM(monetary) FROM v_rfm_segments), 1) AS pct_revenue,
       ROUND(AVG(monetary), 0)                          AS avg_lifetime_spend,
       ROUND(AVG(frequency), 1)                         AS avg_orders,
       ROUND(AVG(recency_days), 0)                      AS avg_recency_days,
       ROUND(100.0 * SUM(points_redeemed) / NULLIF(SUM(points_earned), 0), 1) AS redemption_rate_pct,
       SUM(points_balance)                              AS unredeemed_points
FROM v_rfm_segments
GROUP BY segment;

------------------------------------------------------------------
-- Q4. Who is about to leave? (churn-risk flag)
--     A member is at risk when they have been away more than twice
--     their own normal gap between purchases, and longer than 45 days,
--     but not so long (over 240 days) that they are already lost.
------------------------------------------------------------------
DROP VIEW IF EXISTS v_at_risk_customers;
CREATE VIEW v_at_risk_customers AS
SELECT customer_id, segment, tier, city, preferred_channel,
       frequency, monetary, spend_last_12m, recency_days,
       avg_days_between_purchases,
       ROUND(recency_days / avg_days_between_purchases, 1) AS times_normal_gap,
       points_balance,
       CASE WHEN monetary >= 40000 THEN 'High'
            WHEN monetary >= 15000 THEN 'Medium'
            ELSE 'Low' END AS value_band
FROM v_rfm_segments
WHERE frequency >= 4
  AND avg_days_between_purchases IS NOT NULL
  AND recency_days > 2 * avg_days_between_purchases
  AND recency_days > 45
  AND recency_days <= 240;

------------------------------------------------------------------
-- Q5. How is the program trending month by month?
------------------------------------------------------------------
DROP VIEW IF EXISTS v_monthly_kpis;
CREATE VIEW v_monthly_kpis AS
WITH t AS (
    SELECT strftime('%Y-%m', transaction_date) AS month,
           COUNT(*)                     AS transactions,
           COUNT(DISTINCT customer_id)  AS active_customers,
           ROUND(SUM(amount_inr), 0)    AS revenue,
           SUM(points_earned)           AS points_earned
    FROM transactions GROUP BY 1
),
r AS (
    SELECT strftime('%Y-%m', redemption_date) AS month,
           COUNT(*)              AS redemptions,
           SUM(points_redeemed)  AS points_redeemed
    FROM redemptions GROUP BY 1
),
j AS (
    SELECT strftime('%Y-%m', join_date) AS month, COUNT(*) AS new_members
    FROM customers GROUP BY 1
)
SELECT t.month || '-01' AS month_start, t.month, t.transactions, t.active_customers, t.revenue,
       ROUND(t.revenue / t.transactions, 0) AS avg_order_value,
       COALESCE(j.new_members, 0)   AS new_members,
       t.points_earned,
       COALESCE(r.points_redeemed, 0) AS points_redeemed,
       COALESCE(r.redemptions, 0)     AS redemptions
FROM t
LEFT JOIN r ON r.month = t.month
LEFT JOIN j ON j.month = t.month
ORDER BY t.month;

------------------------------------------------------------------
-- Q6. Which rewards do members actually use?
------------------------------------------------------------------
DROP VIEW IF EXISTS v_reward_summary;
CREATE VIEW v_reward_summary AS
SELECT reward_type,
       COUNT(*)                    AS redemptions,
       COUNT(DISTINCT customer_id) AS customers,
       SUM(points_redeemed)        AS points_redeemed,
       ROUND(100.0 * SUM(points_redeemed) / (SELECT SUM(points_redeemed) FROM redemptions), 1) AS pct_points
FROM redemptions
GROUP BY reward_type
ORDER BY points_redeemed DESC;

------------------------------------------------------------------
-- Q7. Do members who redeem spend more? (redeemers vs non-redeemers)
------------------------------------------------------------------
DROP VIEW IF EXISTS v_redeemer_comparison;
CREATE VIEW v_redeemer_comparison AS
SELECT CASE WHEN redemptions > 0 THEN 'Redeemed at least once' ELSE 'Never redeemed' END AS member_type,
       COUNT(*)                       AS customers,
       ROUND(AVG(frequency), 1)       AS avg_orders,
       ROUND(AVG(monetary), 0)        AS avg_lifetime_spend,
       ROUND(AVG(recency_days), 0)    AS avg_recency_days,
       ROUND(100.0 * SUM(CASE WHEN recency_days <= 90 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_active_90d
FROM v_customer_metrics
GROUP BY 1;

------------------------------------------------------------------
-- Q8. Headline KPIs for the dashboard cards
------------------------------------------------------------------
DROP VIEW IF EXISTS v_kpi_overview;
CREATE VIEW v_kpi_overview AS
SELECT
    (SELECT COUNT(*) FROM customers)                                         AS total_members,
    (SELECT COUNT(*) FROM v_customer_metrics WHERE recency_days <= 90)       AS active_members_90d,
    (SELECT ROUND(SUM(amount_inr), 0) FROM transactions)                     AS total_revenue,
    (SELECT ROUND(AVG(amount_inr), 0) FROM transactions)                     AS avg_order_value,
    (SELECT ROUND(100.0 * SUM(CASE WHEN frequency > 1 THEN 1 ELSE 0 END) / COUNT(*), 1)
       FROM v_customer_metrics)                                              AS repeat_purchase_rate_pct,
    (SELECT SUM(points_earned) FROM transactions)                            AS points_earned,
    (SELECT SUM(points_redeemed) FROM redemptions)                           AS points_redeemed,
    (SELECT ROUND(100.0 * (SELECT SUM(points_redeemed) FROM redemptions)
                        / SUM(points_earned), 1) FROM transactions)          AS redemption_rate_pct,
    (SELECT COUNT(*) FROM v_at_risk_customers)                               AS at_risk_customers,
    (SELECT ROUND(SUM(spend_last_12m), 0) FROM v_at_risk_customers)          AS at_risk_revenue_12m;
