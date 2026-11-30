CREATE OR REPLACE TABLE category_profit_margins AS
SELECT
    p.category,
    SUM(oi.sale_price) AS revenue,
    SUM(COALESCE(ii.cost, p.cost, 0)) AS cogs,
    SUM(oi.sale_price) - SUM(COALESCE(ii.cost, p.cost, 0)) AS gross_margin,
    (SUM(oi.sale_price) - SUM(COALESCE(ii.cost, p.cost, 0)))
        / NULLIF(SUM(oi.sale_price), 0) AS gross_margin_pct,
    COUNT(*) AS total_items,
    COUNT(*) FILTER (WHERE oi.status = 'Returned') AS returned_items,
    COUNT(*) FILTER (WHERE oi.status = 'Returned')::DOUBLE
        / NULLIF(COUNT(*), 0) AS return_rate
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.id = oi.product_id
LEFT JOIN inventory_items ii ON ii.id = oi.inventory_item_id
WHERE o.status != 'Cancelled'
GROUP BY p.category
ORDER BY revenue DESC;
