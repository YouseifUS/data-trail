-- =====================================================================
-- Shop orders 2025: answers
-- Database: PostgreSQL 18, database "shop"
-- Run from the project folder, after sql/02-clean.sql:
--   psql -d shop -v ON_ERROR_STOP=1 -f sql/03-answers.sql
-- Reads the clean views only, and changes nothing.
--
-- Q1 late rate by city         Q4 revenue by month
-- Q3 revenue and units         Q5 customers who came back
-- Q2 needs Python. Q6 has no cost data.
-- =====================================================================

\set ON_ERROR_STOP on
SET default_transaction_read_only = on;


-- =====================================================================
-- Chapter Q1. Which cities had the highest late rate, and how late?
-- =====================================================================

-- Ticket 16 (Q1): late rate and average days late by city
-- Late order: delivered, and delivery_date at least one day after promised_date.
-- Late rate: late orders / delivered orders with a usable delivery date. The
--   33 unusable dates are left out (user decision of 2027-01-01, which replaces
--   the divisor in brief.md). Average days late: late orders only.
-- City: the city in the customer's record. LEFT JOIN keeps unknown customers.
WITH delivered AS (
    SELECT COALESCE(c.city, 'unknown city') AS city,
           o.delivery_date,
           o.delivery_date - o.promised_date AS days_after_promise
    FROM clean_orders AS o
    LEFT JOIN clean_customers AS c USING (customer_id)
    WHERE o.status = 'delivered'
)
SELECT CASE WHEN GROUPING(city) = 1 THEN 'ALL' ELSE city END AS city,
       COUNT(*) AS delivered,
       COUNT(*) FILTER (WHERE delivery_date IS NULL) AS unusable_dates,
       COUNT(*) FILTER (WHERE days_after_promise >= 1) AS late,
       ROUND(100.0 * COUNT(*) FILTER (WHERE days_after_promise >= 1) / COUNT(delivery_date), 1) AS late_rate_pct,
       ROUND(AVG(days_after_promise) FILTER (WHERE days_after_promise >= 1), 2) AS average_days_late
FROM delivered
GROUP BY GROUPING SETS ((city), ())
ORDER BY GROUPING(city), late_rate_pct DESC;
-- Answer: Aswan 39.5% and Tanta 24.9% had the highest late rates. Then
-- Alexandria 18.6%, Mansoura 16.2%, Giza 15.8% and Cairo 14.2%. In each known
-- city, late orders were 3.3 to 3.7 days late on average. Overall 399 of 2,203
-- orders with a usable date were late (18.1%). 23 delivered orders have no
-- known city (17.4%).

-- Ticket 16 (Q1): could the unusable dates change the order of the cities?
-- The lowest rate counts them all as on time, the highest counts them all as late.
WITH delivered AS (
    SELECT COALESCE(c.city, 'unknown city') AS city,
           o.delivery_date,
           o.delivery_date - o.promised_date >= 1 AS is_late
    FROM clean_orders AS o
    LEFT JOIN clean_customers AS c USING (customer_id)
    WHERE o.status = 'delivered'
)
SELECT city,
       ROUND(100.0 * COUNT(*) FILTER (WHERE is_late) / COUNT(*), 1) AS lowest_possible_pct,
       ROUND(100.0 * COUNT(*) FILTER (WHERE is_late OR delivery_date IS NULL) / COUNT(*), 1) AS highest_possible_pct
FROM delivered
GROUP BY city
ORDER BY lowest_possible_pct DESC;
-- Answer: Aswan stays first, Tanta second and Cairo (14.1 to 15.1) last among
-- the known cities in every case. The order of Alexandria (18.4 to 19.8),
-- Mansoura (15.7 to 18.4) and Giza (15.6 to 16.8) is not certain: Mansoura and
-- Giza can swap, and Mansoura could just pass Alexandria's lowest value.


-- =====================================================================
-- Chapter Q3. How much revenue and how many units did each category sell?
-- =====================================================================
-- Note: the orders from 11 to 24 August 2025 are missing from the export, so
-- August and the yearly totals are too low.

-- Ticket 17 (Q3): revenue and units by category
-- Revenue: quantity x unit_price, orders that are not cancelled, VAT included,
--   returns not subtracted. Units: sum of quantity, same orders.
SELECT CASE WHEN GROUPING(p.category) = 1 THEN 'ALL' ELSE p.category END AS category,
       SUM(i.quantity * i.unit_price) AS revenue,
       SUM(i.quantity) AS units,
       COUNT(*) FILTER (WHERE i.unit_price = 0) AS free_units_included,
       COALESCE(SUM(i.quantity * i.unit_price) FILTER (WHERE o.order_id = 'O02396'), 0) AS from_wholesale_order,
       SUM(i.quantity * i.unit_price) FILTER (WHERE o.order_id IS DISTINCT FROM 'O02396') AS revenue_without_wholesale
FROM clean_order_items AS i
JOIN clean_orders AS o USING (order_id)
JOIN clean_products AS p USING (product_id)
WHERE o.status <> 'cancelled'
GROUP BY ROLLUP (p.category)
ORDER BY GROUPING(p.category), revenue DESC;
-- Answer: total 5,928,350.25. Electronics 3,666,585.50, Home 865,635.00,
-- Clothing 575,822.75, Toys 483,209.50, Beauty 337,097.50. The wholesale order
-- O02396 (148,400.00) is 30.7% of Toys. Without it, Toys (334,809.50) falls
-- just below Beauty (337,097.50). The 15 free units count as units sold.

-- Ticket 17 (Q3): second way, without the product join, and from order totals
SELECT SUM(i.quantity * i.unit_price) AS revenue_without_product_join,
       SUM(i.quantity) AS units_without_product_join,
       (SELECT SUM(o2.order_total) FROM clean_orders AS o2
        WHERE o2.status <> 'cancelled'
          AND EXISTS (SELECT 1 FROM clean_order_items AS i2 WHERE i2.order_id = o2.order_id)) AS from_order_totals
FROM clean_order_items AS i
JOIN clean_orders AS o USING (order_id)
WHERE o.status <> 'cancelled';
-- Answer: both give 5,928,350.25, and the units are the same as by category.

-- Ticket 17 (Q3): live orders without items. They belong to no category and are
-- not part of revenue.
SELECT COUNT(*) AS live_orders_without_items, SUM(o.order_total) AS their_order_totals
FROM clean_orders AS o
WHERE o.status <> 'cancelled'
  AND NOT EXISTS (SELECT 1 FROM clean_order_items AS i WHERE i.order_id = o.order_id);
-- Answer: 18 orders, 36,519.00, shown separately and not added to revenue.


-- =====================================================================
-- Chapter Q4. How did revenue change by month?
-- =====================================================================
-- Note: the orders from 11 to 24 August 2025 are missing from the export, so
-- August and the yearly totals are too low. The gap is not filled with estimates.

-- Ticket 18 (Q4): revenue by month, in total and by category
-- Revenue as in Q3. Month: the month of order_date.
WITH lines AS (
    SELECT date_trunc('month', o.order_date)::date AS month_start, p.category,
           i.quantity * i.unit_price AS amount, o.order_id
    FROM clean_order_items AS i
    JOIN clean_orders AS o USING (order_id)
    JOIN clean_products AS p USING (product_id)
    WHERE o.status <> 'cancelled'
), months AS (
    SELECT month_start,
           SUM(amount) AS total,
           COALESCE(SUM(amount) FILTER (WHERE category = 'Electronics'), 0) AS electronics,
           COALESCE(SUM(amount) FILTER (WHERE category = 'Home'), 0) AS home,
           COALESCE(SUM(amount) FILTER (WHERE category = 'Clothing'), 0) AS clothing,
           COALESCE(SUM(amount) FILTER (WHERE category = 'Toys'), 0) AS toys,
           COALESCE(SUM(amount) FILTER (WHERE category = 'Beauty'), 0) AS beauty,
           SUM(amount) FILTER (WHERE order_id IS DISTINCT FROM 'O02396') AS total_without_wholesale,
           COALESCE(SUM(amount) FILTER (WHERE category = 'Toys' AND order_id <> 'O02396'), 0) AS toys_without_wholesale
    FROM lines
    GROUP BY month_start
)
SELECT to_char(month_start, 'YYYY-MM') AS month,
       total,
       ROUND(100.0 * (total / LAG(total) OVER (ORDER BY month_start) - 1), 1) AS change_pct,
       electronics, home, clothing, toys, beauty,
       total - (electronics + home + clothing + toys + beauty) AS unexplained,
       total_without_wholesale,
       toys_without_wholesale
FROM months
ORDER BY month_start;
-- Answer: November is highest (583,180.50), but 434,780.50 without the
-- wholesale order. August is lowest (326,765.00), and 14 of its days are
-- missing. Toys in November: 170,653.00, or 22,253.00 without the wholesale
-- order. Every category has revenue in all 12 months.

-- Ticket 18 (Q4): the months add up to the yearly total
WITH months AS (
    SELECT date_trunc('month', o.order_date) AS month_start, SUM(i.quantity * i.unit_price) AS total
    FROM clean_order_items AS i
    JOIN clean_orders AS o USING (order_id)
    WHERE o.status <> 'cancelled'
    GROUP BY 1
)
SELECT COUNT(*) AS months, SUM(total) AS sum_of_months FROM months;
-- Answer: 12 months, 5,928,350.25, the same as Q3.


-- =====================================================================
-- Chapter Q5. What share of customers came back?
-- =====================================================================
-- Note: the orders from 11 to 24 August 2025 are missing from the export, so
-- August and the yearly totals are too low. Some customers and repeat orders
-- are therefore missing. The data cannot tell who was a first-time customer.

-- Ticket 19 (Q5): repeat rate
-- Came back: two or more orders in 2025 that are not cancelled, even on the
--   same day. Repeat rate: those / people with at least one such order.
-- People, not ids: person_id. Unknown customers keep their own id (LEFT JOIN).
WITH people AS (
    SELECT COALESCE(c.person_id, o.customer_id) AS person, COUNT(*) AS orders
    FROM clean_orders AS o
    LEFT JOIN clean_customers AS c USING (customer_id)
    WHERE o.status <> 'cancelled'
    GROUP BY 1
)
SELECT COUNT(*) AS customers,
       COUNT(*) FILTER (WHERE orders >= 2) AS came_back,
       ROUND(100.0 * COUNT(*) FILTER (WHERE orders >= 2) / COUNT(*), 1) AS repeat_rate_pct,
       SUM(orders) AS orders_of_these_customers,
       (SELECT COUNT(*) FROM clean_orders WHERE status <> 'cancelled') AS live_orders
FROM people;
-- Answer: 365 of 628 customers came back, a repeat rate of 58.1%. Their orders
-- add up to 2,262, the number of orders that are not cancelled.
