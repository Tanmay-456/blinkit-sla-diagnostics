-- (a) Daily compliance across all 28 days
SELECT
    order_date,
    COUNT(delivery_minutes) AS delivered_orders,
    ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2) AS compliance_pct
FROM orders
WHERE status = 'Delivered'
GROUP BY order_date
ORDER BY order_date ASC;

-- (b) First 7 days vs Last 7 days compliance
SELECT
    ROUND(SUM(CASE WHEN order_date BETWEEN '2026-10-05' AND '2026-10-11' THEN within_sla END) * 100.0 /
          COUNT(CASE WHEN order_date BETWEEN '2026-10-05' AND '2026-10-11' THEN delivery_minutes END), 2) AS first_7_days_pct,
    ROUND(SUM(CASE WHEN order_date BETWEEN '2026-10-26' AND '2026-11-01' THEN within_sla END) * 100.0 /
          COUNT(CASE WHEN order_date BETWEEN '2026-10-26' AND '2026-11-01' THEN delivery_minutes END), 2) AS last_7_days_pct
FROM orders
WHERE status = 'Delivered';
