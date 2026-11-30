CREATE OR REPLACE TABLE monthly_kpis AS
SELECT
    DATE_TRUNC('month', CAST(o.created_at AS DATE))::DATE AS month,
    SUM(oi.sale_price) AS revenue,
    COUNT(DISTINCT o.order_id) AS orders,
    COUNT(DISTINCT o.user_id) AS active_customers,
    SUM(oi.sale_price) / NULLIF(COUNT(DISTINCT o.order_id), 0) AS average_order_value
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status != 'Cancelled'
GROUP BY 1
ORDER BY 1;
