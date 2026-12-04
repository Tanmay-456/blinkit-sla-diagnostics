import csv
import sqlite3

conn = sqlite3.connect("blinkit_sla.db")
cur = conn.cursor()

def write_csv(filename, headers, rows):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)

# 1. cluster_band_cells.csv
cells_rows = cur.execute("""
WITH cell_metrics AS (
    SELECT
        d.city,
        d.cluster,
        h.band,
        d.cluster || ' - ' || h.band AS cell_label,
        COUNT(o.delivery_minutes) AS delivered_orders,
        SUM(o.within_sla) AS within_sla_orders,
        ROUND(SUM(o.within_sla) * 100.0 / COUNT(o.delivery_minutes), 2) AS compliance_pct,
        ROUND(AVG(o.delivery_minutes), 2) AS avg_minutes
    FROM orders o
    INNER JOIN dark_stores d ON o.store_id = d.store_id
    INNER JOIN hour_bands h ON STRFTIME('%H', o.order_ts) = h.hour_text
    WHERE o.status = 'Delivered'
    GROUP BY d.city, d.cluster, h.band
    HAVING COUNT(o.delivery_minutes) >= 150
),
ranked AS (
    SELECT
        city,
        cluster,
        band,
        cell_label,
        delivered_orders,
        within_sla_orders,
        compliance_pct,
        avg_minutes,
        RANK() OVER (ORDER BY compliance_pct ASC) AS rank_overall
    FROM cell_metrics
)
SELECT
    city, cluster, band, cell_label, delivered_orders,
    within_sla_orders, compliance_pct, avg_minutes, rank_overall
FROM ranked
ORDER BY rank_overall ASC, city ASC, cluster ASC, band ASC
""").fetchall()

write_csv(
    "cluster_band_cells.csv",
    ["city", "cluster", "band", "cell_label", "delivered_orders", "within_sla_orders", "compliance_pct", "avg_minutes", "rank_overall"],
    cells_rows,
)

# 2. daily_compliance.csv
daily_rows = cur.execute("""
SELECT
    order_date,
    COUNT(delivery_minutes) AS delivered_orders,
    ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2) AS compliance_pct
FROM orders
WHERE status = 'Delivered'
GROUP BY order_date
ORDER BY order_date ASC
""").fetchall()

write_csv("daily_compliance.csv", ["order_date", "delivered_orders", "compliance_pct"], daily_rows)

# 3. category_compliance.csv (all 5 categories, ordered by compliance_pct ascending)
cat_rows = cur.execute("""
SELECT
    category,
    COUNT(delivery_minutes) AS delivered_orders,
    ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2) AS compliance_pct
FROM orders
WHERE status = 'Delivered'
GROUP BY category
ORDER BY compliance_pct ASC, category ASC
""").fetchall()

write_csv("category_compliance.csv", ["category", "delivered_orders", "compliance_pct"], cat_rows)

# 4. kpi_summary.csv
kpi_rows = cur.execute("""
SELECT
    ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2) AS overall_compliance_pct,
    ROUND(SUM(CASE WHEN order_date BETWEEN '2026-10-05' AND '2026-10-11' THEN within_sla END) * 100.0 /
          COUNT(CASE WHEN order_date BETWEEN '2026-10-05' AND '2026-10-11' THEN delivery_minutes END), 2) AS first_7_days_pct,
    ROUND(SUM(CASE WHEN order_date BETWEEN '2026-10-26' AND '2026-11-01' THEN within_sla END) * 100.0 /
          COUNT(CASE WHEN order_date BETWEEN '2026-10-26' AND '2026-11-01' THEN delivery_minutes END), 2) AS last_7_days_pct
FROM orders
WHERE status = 'Delivered'
""").fetchall()

write_csv("kpi_summary.csv", ["overall_compliance_pct", "first_7_days_pct", "last_7_days_pct"], kpi_rows)

# 5. focus_delivery_minutes.csv
# Focus cells: rank_in_city = 1 in Mumbai (Andheri - Evening), rank_in_city = 1 in Bengaluru (Whitefield - Lunch),
# and highest rank_overall (best cell, Thane - Morning)
focus_rows = cur.execute("""
SELECT
    o.order_id,
    d.city,
    d.cluster,
    h.band,
    o.delivery_minutes
FROM orders o
INNER JOIN dark_stores d ON o.store_id = d.store_id
INNER JOIN hour_bands h ON STRFTIME('%H', o.order_ts) = h.hour_text
WHERE o.status = 'Delivered'
  AND (
       (d.cluster = 'Andheri' AND h.band = 'Evening')
    OR (d.cluster = 'Whitefield' AND h.band = 'Lunch')
    OR (d.cluster = 'Thane' AND h.band = 'Morning')
  )
ORDER BY d.cluster ASC, h.band ASC, o.order_id ASC
""").fetchall()

write_csv("focus_delivery_minutes.csv", ["order_id", "city", "cluster", "band", "delivery_minutes"], focus_rows)

conn.close()
print("All 5 CSVs exported.")
