# Blinkit Delivery SLA Diagnostic — Requirements & KPI Definition

## 1. Stakeholder Grid

| Stakeholder | Interest | Influence | Quadrant | Action | Official Number Owned |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Regional Operations Director | Cares a lot | Can change, approve or block it | Manage Closely | Co-review weekly diagnostic, approve SLA target and rider/promo decisions | SLA compliance target & operational decisions |
| Rider-Fleet Lead | Cares a lot | Can change, approve or block it | Manage Closely | Align weekly shift schedules and rider allocations by cluster and hour band | Rider shift & dispatch capacity logs |
| Data & Analytics Lead | Cares a lot | Can change, approve or block it | Manage Closely | Maintain schema integrity, `order_ts` parsing, and SLA calculation rules | `orders` table, `delivery_minutes`, and compliance figures |
| Dark-Store Cluster Managers | Cares a lot | Cannot change the work | Keep Informed | Share weekly cluster-hour scorecards to guide store packing workflows | Store-level execution notes (non-authoritative) |
| Growth & Category Team | Cares a lot | Cannot change the work | Keep Informed | Send weekly bottleneck alerts so promos in red cells can be held back | Promotional campaign schedules |
| Finance & Unit Economics | Cares less | Can change, approve or block it | Keep Satisfied | Provide concise cost/reallocation summaries at review checkpoints | Cost-per-order & budget guardrails |

## 2. Rewritten Questions & Playback

1. Original: *"Do you want a bar chart or a line chart?"*
   - Why poor: It asks for a chart format before clarifying the operational decision being supported.
   - Rewrite: *"When a cluster's on-time delivery rate drops, what specific decisions do you need to make and how do you compare clusters today?"*
2. Original: *"Should it be real-time?"*
   - Why poor: It is a closed yes/no question that invites a default "yes" without testing operational cadence.
   - Rewrite: *"How often does your team adjust rider shifts or promotional pacing, and how quickly do you need findings to act?"*
3. Original: *"Do you need every late order listed?"*
   - Why poor: It focuses on raw row listings rather than how performance aggregates across operational segments.
   - Rewrite: *"Which dimensions—cluster, hour band, or product category—help you isolate recurring bottlenecks most reliably?"*

**Playback:** You asked for a real-time dashboard showing every late order across all stores. What you actually need is a weekly diagnostic that pinpoints which specific dark-store clusters and hour bands are pulling down sub-10-minute delivery compliance in Mumbai and Bengaluru, so you can direct riders and pause new-customer promotions in bottleneck zones rather than adding riders everywhere based on a city-wide average. I will build a weekly segmented diagnostic (backed by SQL exports, spreadsheet statistics, a dashboard specification, and a one-page report) measured against an 80% sub-10-minute compliance target.

## 3. Ask -> Need -> Build

| Ask | Need | Build |
| :--- | :--- | :--- |
| Real-time dashboard of every late order | Identify recurring problem clusters and time windows in time for weekly action | Weekly cluster by hour-band compliance matrix and 28-day trend |
| Every late order across all stores | Separate systemic bottlenecks from one-off delays | Ranked worst-performing cells and product category breakdown |
| City-wide weekly average | Know exactly where to add riders or hold back promotions | Cluster-level drill-down and focus-cell distribution statistics |

**Need statement:** The regional operations director needs to identify which dark-store clusters and hour bands fall below 80% sub-10-minute delivery compliance weekly so that she can allocate riders and hold back new-customer promotions in bottleneck zones rather than adding riders across the entire city.

## 4. KPI Definition — Sub-10-Minute Compliance

- **Name:** Sub-10-Minute Compliance
- **Definition:** Share of delivered orders with `delivery_minutes <= 10`, expressed as a percentage.
- **Question answered:** Which cities, clusters, hour bands, cluster-hour cells, and product categories meet or miss the 10-minute delivery SLA?
- **Formula:** `SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) * 100.0 / COUNT(delivery_minutes)` over `status = 'Delivered'` (`within_sla = 1` when `delivery_minutes <= 10`; cancelled orders have `NULL` delivery time and are excluded).
- **Counted on:** Delivered orders (`COUNT(delivery_minutes)`).
- **Date used:** `order_date`
- **Cut by:** City, cluster, hour band, cluster-hour cell (`cluster || ' - ' || band`), and product category.
- **Target:** At least 80.00% in every cluster and every hour band.
- **Deadline:** End of the next quarter.
- **Starting point:** 79.01%
- **Owner:** Regional Operations Director
- **Source:** `orders` table (joined with `dark_stores` and `hour_bands`) in `blinkit_sla.db`.

**Boundary note:** Using `delivery_minutes <= 10` gives an overall compliance of **79.01%**, whereas strict `delivery_minutes < 10` gives **57.75%**. That 21.26 percentage-point gap comes from orders completed at exactly 10 minutes. Recording `<= 10` upfront prevents ambiguity when comparing SLA performance across teams.

## 5. Decision Log & Out of Scope

**Decision log:**
- **2026-11-02:** Defined on-time as `delivery_minutes <= 10` over delivered orders only (excluding cancelled orders). Agreed by Regional Operations Director, Rider-Fleet Lead, and Data & Analytics Lead. Matters because the inclusive vs. strict 10-minute boundary shifts baseline compliance by 21.26 percentage points (79.01% vs. 57.75%).
- **2026-11-02:** Set reporting cadence to weekly and required at least 150 delivered orders per cell for segment reporting. Agreed by Regional Operations Director and Data & Analytics Lead. Matters because weekly cadence matches operational staffing adjustments and minimum volume protects segment stability.

**Out of scope:**
- Real-time or sub-hourly live dashboard streaming: Weekly cadence is sufficient for operational decisions, and live streaming is not needed for this diagnostic.
- Automated rider dispatch or promotional rule changes: This project delivers diagnostic evidence and recommendations rather than live production automation.
