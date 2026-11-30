-- =====================================================================
-- Customer Shopping Behaviour Analysis - Business Questions (MySQL 8+)
-- Table: customer_behavior.customer
-- =====================================================================
USE customer_behavior;

-- ---------------------------------------------------------------------
-- Q1. What is total revenue, and how does it split by gender?
-- ---------------------------------------------------------------------
SELECT gender,
       COUNT(*)                         AS customers,
       SUM(purchase_amount)             AS revenue,
       ROUND(AVG(purchase_amount), 2)   AS avg_order_value
FROM customer
GROUP BY gender
ORDER BY revenue DESC;

-- ---------------------------------------------------------------------
-- Q2. Which category drives the most revenue, and what share is it?
--     (CTE + window SUM() OVER () for the grand total)
-- ---------------------------------------------------------------------
WITH category_revenue AS (
    SELECT category,
           COUNT(*)             AS orders,
           SUM(purchase_amount) AS revenue
    FROM customer
    GROUP BY category
)
SELECT category,
       orders,
       revenue,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 1) AS revenue_share_pct
FROM category_revenue
ORDER BY revenue DESC;

-- ---------------------------------------------------------------------
-- Q3. How many customers are New, Returning or Loyal?
--     Loyal = more than 10 previous purchases
-- ---------------------------------------------------------------------
WITH segments AS (
    SELECT customer_id,
           CASE
               WHEN previous_purchases = 1  THEN 'New'
               WHEN previous_purchases <= 10 THEN 'Returning'
               ELSE 'Loyal'
           END AS segment
    FROM customer
)
SELECT segment,
       COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_customers
FROM segments
GROUP BY segment
ORDER BY customers DESC;

-- ---------------------------------------------------------------------
-- Q4. Top 3 most-purchased items within each category
--     (ROW_NUMBER partitioned by category)
-- ---------------------------------------------------------------------
WITH item_counts AS (
    SELECT category,
           item_purchased,
           COUNT(*) AS total_orders
    FROM customer
    GROUP BY category, item_purchased
),
ranked AS (
    SELECT category,
           item_purchased,
           total_orders,
           ROW_NUMBER() OVER (PARTITION BY category
                              ORDER BY total_orders DESC, item_purchased) AS item_rank
    FROM item_counts
)
SELECT category, item_rank, item_purchased, total_orders
FROM ranked
WHERE item_rank <= 3
ORDER BY category, item_rank;

-- ---------------------------------------------------------------------
-- Q5. Which customers used a discount but still spent more than the
--     average purchase amount?
-- ---------------------------------------------------------------------
WITH avg_spend AS (
    SELECT AVG(purchase_amount) AS avg_amount FROM customer
)
SELECT COUNT(*) AS discount_high_spenders
FROM customer c
CROSS JOIN avg_spend a
WHERE c.discount_applied = 'Yes'
  AND c.purchase_amount > a.avg_amount;

-- ---------------------------------------------------------------------
-- Q6. Which 5 products rely most on discounts? (discount dependency rate)
-- ---------------------------------------------------------------------
SELECT item_purchased,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(CASE WHEN discount_applied = 'Yes' THEN 1 ELSE 0 END)
             / COUNT(*), 1) AS discount_rate_pct
FROM customer
GROUP BY item_purchased
ORDER BY discount_rate_pct DESC
LIMIT 5;

-- ---------------------------------------------------------------------
-- Q7. Top 5 products by average review rating
-- ---------------------------------------------------------------------
SELECT item_purchased,
       ROUND(AVG(review_rating), 2) AS avg_rating,
       COUNT(*)                     AS reviews
FROM customer
GROUP BY item_purchased
ORDER BY avg_rating DESC
LIMIT 5;

-- ---------------------------------------------------------------------
-- Q8. Do subscribers spend more than non-subscribers?
-- ---------------------------------------------------------------------
SELECT subscription_status,
       COUNT(*)                       AS customers,
       ROUND(AVG(purchase_amount), 2) AS avg_spend,
       SUM(purchase_amount)           AS revenue
FROM customer
GROUP BY subscription_status
ORDER BY revenue DESC;

-- ---------------------------------------------------------------------
-- Q9. Are repeat buyers (more than 5 previous purchases) more likely
--     to subscribe? (subscription conversion by buyer type)
-- ---------------------------------------------------------------------
WITH buyer_type AS (
    SELECT subscription_status,
           CASE WHEN previous_purchases > 5 THEN 'Repeat buyer'
                ELSE 'Occasional buyer' END AS buyer
    FROM customer
)
SELECT buyer,
       COUNT(*) AS customers,
       SUM(CASE WHEN subscription_status = 'Yes' THEN 1 ELSE 0 END) AS subscribers,
       ROUND(100.0 * SUM(CASE WHEN subscription_status = 'Yes' THEN 1 ELSE 0 END)
             / COUNT(*), 1) AS conversion_pct
FROM buyer_type
GROUP BY buyer;

-- ---------------------------------------------------------------------
-- Q10. Average purchase: Standard vs Express shipping
-- ---------------------------------------------------------------------
SELECT shipping_type,
       COUNT(*)                       AS orders,
       ROUND(AVG(purchase_amount), 2) AS avg_purchase
FROM customer
WHERE shipping_type IN ('Standard', 'Express')
GROUP BY shipping_type;

-- ---------------------------------------------------------------------
-- Q11. Revenue by age group (cohorts built in Python with pd.qcut)
-- ---------------------------------------------------------------------
SELECT age_group,
       COUNT(*)             AS customers,
       SUM(purchase_amount) AS revenue
FROM customer
GROUP BY age_group
ORDER BY revenue DESC;

-- ---------------------------------------------------------------------
-- Q12. Best-selling category in each season
--      (ROW_NUMBER to keep only the #1 category per season)
-- ---------------------------------------------------------------------
WITH season_category AS (
    SELECT season,
           category,
           SUM(purchase_amount) AS revenue,
           ROW_NUMBER() OVER (PARTITION BY season
                              ORDER BY SUM(purchase_amount) DESC) AS rn
    FROM customer
    GROUP BY season, category
)
SELECT season, category AS top_category, revenue
FROM season_category
WHERE rn = 1
ORDER BY revenue DESC;
