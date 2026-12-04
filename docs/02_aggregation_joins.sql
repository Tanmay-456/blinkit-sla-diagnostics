-- (a) Overall compliance (<= 10 rule vs < 10 rule)
SELECT
    ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2) AS compliance_lte_10_pct
FROM orders;

SELECT
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(delivery_minutes) FROM orders), 2) AS compliance_lt_10_pct
FROM orders
WHERE delivery_minutes < 10;

-- (b) Compliance by city and by cluster
SELECT
    d.city,
    COUNT(o.delivery_minutes) AS delivered_orders,
    ROUND(SUM(o.within_sla) * 100.0 / COUNT(o.delivery_minutes), 2) AS compliance_pct
FROM orders o
INNER JOIN dark_stores d ON o.store_id = d.store_id
GROUP BY d.city
ORDER BY compliance_pct ASC;

SELECT
    d.city,
    d.cluster,
    COUNT(o.delivery_minutes) AS delivered_orders,
    ROUND(SUM(o.within_sla) * 100.0 / COUNT(o.delivery_minutes), 2) AS compliance_pct
FROM orders o
INNER JOIN dark_stores d ON o.store_id = d.store_id
GROUP BY d.city, d.cluster
ORDER BY compliance_pct ASC;

-- (c) Compliance by hour band
SELECT
    h.band,
    COUNT(o.delivery_minutes) AS delivered_orders,
    ROUND(SUM(o.within_sla) * 100.0 / COUNT(o.delivery_minutes), 2) AS compliance_pct
FROM orders o
INNER JOIN hour_bands h ON STRFTIME('%H', o.order_ts) = h.hour_text
GROUP BY h.band
ORDER BY compliance_pct ASC;

-- (d) Compliance by category (keeping categories with > 1000 delivered orders)
SELECT
    category,
    COUNT(delivery_minutes) AS delivered_orders,
    ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2) AS compliance_pct
FROM orders
WHERE status = 'Delivered'
GROUP BY category
HAVING COUNT(delivery_minutes) > 1000
ORDER BY compliance_pct ASC;

-- (e) LEFT JOIN dark_stores to orders ascending by orders_handled
SELECT
    d.store_id,
    d.store_name,
    d.city,
    d.cluster,
    COUNT(o.order_id) AS orders_handled
FROM dark_stores d
LEFT JOIN orders o ON d.store_id = o.store_id
GROUP BY d.store_id, d.store_name, d.city, d.cluster
ORDER BY orders_handled ASC, d.store_id ASC;
