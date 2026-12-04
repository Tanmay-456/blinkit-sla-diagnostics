-- Table row counts
SELECT 'dark_stores' AS tbl, COUNT(*) AS row_count FROM dark_stores;
-- dark_stores: 13

SELECT 'hour_bands' AS tbl, COUNT(*) AS row_count FROM hour_bands;
-- hour_bands: 17

SELECT 'orders' AS tbl, COUNT(*) AS row_count FROM orders;
-- orders: 6000

-- Order status breakdown
SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status
ORDER BY status;
-- Cancelled: 384, Delivered: 5616
