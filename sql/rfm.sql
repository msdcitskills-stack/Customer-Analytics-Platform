CREATE OR REPLACE TABLE customer_rfm AS
WITH order_rollup AS (
    SELECT
        user_id,
        COUNT(DISTINCT order_id) FILTER (WHERE status != 'Cancelled') AS frequency,
        MIN(created_at) FILTER (WHERE status != 'Cancelled') AS first_order_at,
        MAX(created_at) FILTER (WHERE status != 'Cancelled') AS last_order_at
    FROM orders
    GROUP BY user_id
),
spend_rollup AS (
    SELECT
        o.user_id,
        SUM(oi.sale_price) FILTER (WHERE o.status != 'Cancelled') AS monetary
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY o.user_id
),
customer_base AS (
    SELECT
        u.id AS user_id,
        TRIM(CONCAT(COALESCE(u.first_name, ''), ' ', COALESCE(u.last_name, ''))) AS customer_name,
        u.email,
        u.age,
        u.gender,
        u.country,
        u.state,
        u.traffic_source,
        CAST(u.created_at AS TIMESTAMP) AS signup_at,
        CAST(o.first_order_at AS TIMESTAMP) AS first_order_at,
        CAST(o.last_order_at AS TIMESTAMP) AS last_order_at,
        COALESCE(o.frequency, 0) AS frequency,
        COALESCE(s.monetary, 0) AS monetary,
        CASE
            WHEN o.last_order_at IS NOT NULL
                THEN DATE_DIFF('day', CAST(o.last_order_at AS DATE), DATE '{{ANALYSIS_DATE}}')
            ELSE DATE_DIFF('day', CAST(u.created_at AS DATE), DATE '{{ANALYSIS_DATE}}')
        END AS recency_days
    FROM users u
    LEFT JOIN order_rollup o ON o.user_id = u.id
    LEFT JOIN spend_rollup s ON s.user_id = u.id
),
scored AS (
    SELECT
        *,
        6 - NTILE(5) OVER (ORDER BY recency_days DESC, user_id) AS r_score,
        NTILE(5) OVER (ORDER BY frequency, user_id) AS f_score,
        NTILE(5) OVER (ORDER BY monetary, user_id) AS m_score,
        last_order_at IS NULL
            OR recency_days > {{CHURN_RECENCY_DAYS}} AS is_churned
    FROM customer_base
)
SELECT
    *,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 4 THEN 'Loyal Customers'
        WHEN r_score >= 3 AND f_score <= 2 THEN 'Potential Loyalists'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
        WHEN r_score <= 2 AND f_score <= 2 THEN 'Lost / Inactive'
        ELSE 'Hibernating'
    END AS rfm_segment
FROM scored;
