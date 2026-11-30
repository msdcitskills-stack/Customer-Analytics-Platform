CREATE OR REPLACE TABLE mom_cohort_retention AS
WITH valid_orders AS (
    SELECT DISTINCT
        user_id,
        DATE_TRUNC('month', CAST(created_at AS DATE))::DATE AS order_month
    FROM orders
    WHERE status != 'Cancelled'
),
customer_cohorts AS (
    SELECT user_id, MIN(order_month) AS cohort_month
    FROM valid_orders
    GROUP BY user_id
),
cohort_activity AS (
    SELECT
        c.cohort_month,
        o.order_month,
        DATE_DIFF('month', c.cohort_month, o.order_month) AS month_number,
        COUNT(DISTINCT o.user_id) AS active_customers
    FROM valid_orders o
    JOIN customer_cohorts c USING (user_id)
    WHERE o.order_month >= c.cohort_month
    GROUP BY c.cohort_month, o.order_month
),
cohort_sizes AS (
    SELECT cohort_month, COUNT(*) AS cohort_size
    FROM customer_cohorts
    GROUP BY cohort_month
)
SELECT
    a.cohort_month,
    a.order_month,
    a.month_number,
    a.active_customers,
    s.cohort_size,
    a.active_customers::DOUBLE / NULLIF(s.cohort_size, 0) AS retention_rate
FROM cohort_activity a
JOIN cohort_sizes s USING (cohort_month)
WHERE a.month_number BETWEEN 0 AND 12
ORDER BY a.cohort_month, a.month_number;
