-- =====================================================================
-- Shop orders 2025: what does the raw data really say?
-- Database: PostgreSQL 18, database "shop"
-- Run from the project folder: psql -d shop -v ON_ERROR_STOP=1 -f sql/01-explore.sql
-- Findings are from the run on 2027-01-01.
--
-- Q1 late rate by city         Q4 revenue by month
-- Q2 late orders and returns   Q5 customers who came back
-- Q3 revenue and units         Q6 most profitable categories
-- "Live" below means: not cancelled.
-- =====================================================================

SET default_transaction_read_only = on;

-- Slash dates are read as day/month/year. Query 2.2 shows why.
SET datestyle = 'ISO, DMY';


-- =====================================================================
-- Chapter 1. Is one row really one thing?
-- =====================================================================
-- Every question counts orders, items or customers. That only works if
-- each of them appears once, so we start with the keys.

-- 1.1 We ask: is the key of each table unique, and are repeats exact copies?
-- Why: a repeated row is counted twice. Exact copies are safe to drop.
SELECT 'customers' AS table_name, COUNT(*) AS total_rows, COUNT(DISTINCT customer_id) AS distinct_keys,
       (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_customers) AS d) AS distinct_rows
FROM raw_customers
UNION ALL
SELECT 'products', COUNT(*), COUNT(DISTINCT product_id),
       (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_products) AS d) FROM raw_products
UNION ALL
SELECT 'orders', COUNT(*), COUNT(DISTINCT order_id),
       (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_orders) AS d) FROM raw_orders
UNION ALL
SELECT 'order_items', COUNT(*), COUNT(DISTINCT order_item_id),
       (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_order_items) AS d) FROM raw_order_items
UNION ALL
SELECT 'returns', COUNT(*), COUNT(DISTINCT return_id),
       (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_returns) AS d) FROM raw_returns;
-- We found: customers (893), products (40) and returns (296) are unique.
-- Orders have 2,446 rows but 2,411 keys: 35 extra rows. Items have 4,715
-- rows but 4,695 keys: 20 extra rows. Distinct rows equal distinct keys,
-- so every extra row is an exact copy.
-- Next: how much revenue do the copies add?

-- 1.2 We ask: what do the copies add to live revenue?
-- Why: this is the size of the error in Q3 and Q4 if they stay.
WITH item_rows AS (
    SELECT order_item_id, order_id, quantity::int * regexp_replace(unit_price, '[^0-9.]', '', 'g')::numeric AS amount
    FROM raw_order_items
), items AS (SELECT DISTINCT * FROM item_rows)
SELECT (SELECT SUM(amount) FROM item_rows JOIN raw_orders USING (order_id) WHERE status <> 'cancelled') AS with_copies,
       (SELECT SUM(amount) FROM items JOIN (SELECT DISTINCT * FROM raw_orders) AS o USING (order_id)
        WHERE status <> 'cancelled') AS without_copies;
-- We found: 7,013,455.50 with the copies, 6,881,420.25 without.
-- Effect: the copies add 132,035.25 (1.9%) to Q3 and Q4.
-- Next: from here on we use SELECT DISTINCT. Can one real order also hide
-- under two different order numbers?

-- 1.3 We ask: which orders match another order of the same customer, with the
-- same total and the same products, within three days?
-- Why: an order entered twice under a new number is not an exact copy.
WITH items AS (SELECT DISTINCT * FROM raw_order_items),
baskets AS (
    SELECT order_id, string_agg(product_id || 'x' || quantity || '@' || unit_price, ',' ORDER BY product_id, order_item_id) AS basket
    FROM items GROUP BY order_id
), orders AS (SELECT DISTINCT * FROM raw_orders)
SELECT a.order_id AS first_order, b.order_id AS second_order, a.order_date::date AS first_date, b.order_date::date AS second_date,
       a.channel AS first_channel, b.channel AS second_channel,
       a.delivery_date = b.delivery_date AS same_delivery, b.order_total
FROM orders AS a
JOIN orders AS b ON a.customer_id = b.customer_id AND a.order_total = b.order_total AND a.order_id < b.order_id
                AND abs(a.order_date::date - b.order_date::date) <= 3
JOIN baskets AS ba ON ba.order_id = a.order_id
JOIN baskets AS bb ON bb.order_id = b.order_id AND bb.basket = ba.basket
ORDER BY second_order;
-- We found: 6 pairs. In 4 of them (second order O02392 to O02395) everything
-- is equal, also the channel and the delivery date, and the second number is
-- out of date order (see 3.4). These look like orders entered twice: 3,047.00
-- of revenue, 0.05%. The other 2 pairs (O01337/O01338 and O02025/O02033)
-- differ in channel or date, so they look like real second orders.
-- The data cannot prove either reading. The user decides.
-- Next: can one customer also hide under two ids?

-- 1.4 We ask: do different customer ids share an email or a phone number?
-- Why: Q5 counts customers. One person with two ids can look like two people
-- who never came back. We show ids only.
WITH pairs AS (
    SELECT array_agg(customer_id ORDER BY customer_id) AS ids,
           COUNT(DISTINCT right(phone, 10)) AS phones, COUNT(DISTINCT lower(trim(full_name))) AS names
    FROM raw_customers GROUP BY lower(trim(email)) HAVING COUNT(*) > 1
)
SELECT ids, phones, names,
       (SELECT COUNT(DISTINCT order_id) FROM raw_orders WHERE customer_id = ids[1] AND status <> 'cancelled') AS first_id_orders,
       (SELECT COUNT(DISTINCT order_id) FROM raw_orders WHERE customer_id = ids[2] AND status <> 'cancelled') AS second_id_orders
FROM pairs ORDER BY ids;
-- We found: 12 pairs (24 ids). In every pair the email, phone and name all
-- match, and the second id is C0881 to C0892. In 9 pairs both ids have
-- exactly one live order, so 9 people who came back look like 18 who did not.
-- Next: are there customers who are not real at all?

-- 1.5 We ask: is there a test account, and what did it order?
-- Why: test orders are not sales.
SELECT c.customer_id, COUNT(DISTINCT o.order_id) AS orders, MIN(o.order_id) AS first_id, MAX(o.order_id) AS last_id,
       COUNT(DISTINCT o.order_total) AS different_totals, MIN(o.order_total) AS order_total,
       COUNT(DISTINCT o.order_id) * MIN(o.order_total::numeric) AS revenue,
       MIN(o.order_date::date) AS first_date, MAX(o.order_date::date) AS last_date
FROM raw_customers AS c LEFT JOIN raw_orders AS o USING (customer_id)
WHERE c.full_name ~* 'test|dummy'
GROUP BY c.customer_id;
-- We found: one account, C0999, whose name contains "test". It has 15 orders
-- (O02397 to O02411), all for 19,050.00: 5 units of P001, every 20 days from
-- 2025-01-15 to 2025-10-22. Together 285,750.00.
-- Effect: 4.6% of live revenue and 7.2% of Electronics (see 6.3), and one
-- "customer who came back" in Q5. Not real sales.
-- Decision (user, 2027-01-01): it is our own test account. Exclude it everywhere.
-- Next: the rows are counted. Can we trust their dates?


-- =====================================================================
-- Chapter 2. Dates that do not exist
-- =====================================================================
-- Q1 and Q2 compare the delivery date with the promised date.

-- 2.1 We ask: which date formats are used, and by which channel?
-- Why: two formats in one column can be read wrongly.
SELECT channel, regexp_replace(order_date, '[0-9]', '9', 'g') AS order_format,
       regexp_replace(promised_date, '[0-9]', '9', 'g') AS promised_format,
       regexp_replace(delivery_date, '[0-9]', '9', 'g') AS delivery_format, COUNT(*) AS orders
FROM (SELECT DISTINCT * FROM raw_orders) AS o
GROUP BY 1, 2, 3, 4 ORDER BY 1, 5 DESC;
-- We found: all 630 app orders use 99/99/9999 for the order and promised
-- date. Every other channel uses 9999-99-99. In 7 app orders the delivery date
-- is in the other format. All 7 turn out to be unusable (see 2.3).
-- Next: is 03/04/2025 in the app 3 April or 4 March?

-- 2.2 We ask: what are the largest first and second parts of slash dates?
-- Why: a part above 12 can only be a day.
SELECT MAX(split_part(order_date, '/', 1)::int) AS max_first_part, MAX(split_part(order_date, '/', 2)::int) AS max_second_part,
       COUNT(*) FILTER (WHERE promised_date::date - order_date::date = 5) AS promised_in_5_days, COUNT(*) AS app_orders
FROM (SELECT DISTINCT * FROM raw_orders WHERE order_date LIKE '%/%') AS o;
-- We found: the first part goes to 31, the second only to 12, so it is
-- day/month/year. Read that way, all 630 promised dates are exactly 5 days
-- after the order, as in the other channels.
-- Next: is every value a real date?

-- 2.3 We ask: which delivery dates are impossible?
-- Why: these orders cannot be called late or on time.
WITH orders AS (
    SELECT order_id, status, delivery_date, order_date::date AS order_day,
           CASE WHEN pg_input_is_valid(delivery_date, 'date') THEN delivery_date::date END AS delivery_day
    FROM (SELECT DISTINCT * FROM raw_orders) AS o WHERE status = 'delivered'
)
SELECT CASE WHEN delivery_date IS NULL THEN '1 empty'
            WHEN delivery_day IS NULL THEN '2 not a real date'
            WHEN delivery_date LIKE '9999%' THEN '3 9999-12-31'
            WHEN delivery_day < order_day THEN '4 before the order'
            ELSE '5 usable' END AS delivery_check,
       COUNT(*) AS orders, CASE WHEN COUNT(*) <= 20 THEN string_agg(order_id, ' ' ORDER BY order_id) END AS order_ids
FROM orders GROUP BY 1 ORDER BY 1;
-- We found: of 2,251 delivered orders, 2,218 are usable and 33 (1.5%) are not:
-- 5 dates do not exist (such as 2025-02-30), 20 are 9999-12-31, which means
-- "missing", and 8 are before the order itself.
-- Effect: read literally, the 20 orders with 9999-12-31 are late by about
-- 2.9 million days each, and destroy the average in Q1.
-- Decision (user, 2027-01-01): leave these 33 orders out of the late rate.
-- Next: do empty delivery dates have a good reason?

-- 2.4 We ask: is the delivery date empty only where that makes sense?
-- Why: a cancelled order has no delivery. A delivered one should.
SELECT status, COUNT(*) AS orders, COUNT(*) FILTER (WHERE delivery_date IS NULL) AS no_delivery_date,
       MIN(order_date::date) AS first_order, MAX(order_date::date) AS last_order
FROM (SELECT DISTINCT * FROM raw_orders) AS o GROUP BY status ORDER BY status;
-- We found: the date is empty for all 134 cancelled and 26 shipped orders, and
-- for no delivered order. The shipped orders are all from 2025-12-23 or later,
-- so they were still on the way. This is valid, not a problem.
-- (The brief says 139 and 27, because it counts the copies.)
-- Next: is every day of 2025 in the data?


-- =====================================================================
-- Chapter 3. Two weeks without orders
-- =====================================================================
-- Q4 compares months. A month with missing days looks weak for no real reason.

-- 3.1 We ask: on which days of 2025 is there no order?
SELECT d::date AS day_without_orders
FROM generate_series('2025-01-01'::date, '2025-12-31'::date, '1 day') AS d
WHERE NOT EXISTS (SELECT 1 FROM raw_orders AS o WHERE o.order_date::date = d::date)
ORDER BY d;
-- We found: 15 days. Two are single days (02-25 and 11-19), which can happen
-- by chance. The other 13 are 08-11 to 08-22 and 08-24.
-- Next: who ordered on 08-23, in the middle of the gap?

-- 3.2 We ask: what happened around the gap?
-- Why: to see if the shop was closed or the orders are missing.
SELECT (SELECT string_agg(DISTINCT order_id || ' ' || customer_id, ', ') FROM raw_orders WHERE order_date::date = '2025-08-23') AS orders_on_aug_23,
       (SELECT MAX(order_id) FROM raw_orders WHERE order_date::date = '2025-08-10') AS last_id_before,
       (SELECT MIN(order_id) FROM raw_orders WHERE order_date::date = '2025-08-25') AS first_id_after,
       (SELECT COUNT(DISTINCT order_id) FROM raw_orders
        WHERE pg_input_is_valid(delivery_date, 'date') AND delivery_date::date BETWEEN '2025-08-11' AND '2025-08-24') AS deliveries_in_gap,
       (SELECT COUNT(*) FROM raw_returns WHERE return_date::date BETWEEN '2025-08-11' AND '2025-08-24') AS returns_in_gap;
-- We found: the only order on 08-23 belongs to the test account, so the gap is
-- really 14 days, 08-11 to 08-24. Deliveries (26) and returns (11) continued
-- in those days. The order numbers run on without a hole: O01522, then O01523.
-- Two readings: the shop took no orders (a holiday, a website failure), which
-- fits the unbroken numbers. Or the orders were lost in the export, and the
-- numbers were given later. The data cannot settle it.
-- Decision (user, 2027-01-01): the shop did take orders, and the export lost
-- them. A new export is not possible now, so the results carry a note.
-- Next: how much does it change August?

-- 3.3 We ask: how do orders per month compare, per day with orders?
-- Why: to measure the effect on Q4.
SELECT to_char(order_date::date, 'YYYY-MM') AS month, COUNT(*) AS orders, COUNT(DISTINCT order_date::date) AS days_with_orders,
       ROUND(COUNT(*)::numeric / COUNT(DISTINCT order_date::date), 1) AS orders_per_active_day
FROM (SELECT DISTINCT * FROM raw_orders WHERE customer_id <> 'C0999') AS o
GROUP BY 1 ORDER BY 1;
-- We found: August has 119 orders on 17 days. The other months have 179 to 231.
-- Per active day August is normal: 7.0, against 6.3 to 7.7 in the other months.
-- Effect: the August dip in Q4 is the gap, not weaker demand. At the average of
-- 6.9 orders per active day (2,396 orders on 349 days), 14 days are about 96
-- lost orders, roughly 4% of the year. This is an estimate, not a count.
-- Next: do the order numbers follow the dates everywhere?

-- 3.4 We ask: are there missing order numbers, or numbers out of date order?
-- Why: a hole in the numbers would mean lost orders.
WITH orders AS (
    SELECT DISTINCT order_id, order_date::date AS order_day FROM raw_orders
), steps AS (
    SELECT order_id, order_day, LAG(order_day) OVER (ORDER BY order_id) AS previous_day FROM orders
)
SELECT (SELECT COUNT(*) FROM orders) AS orders, MIN(order_id) AS first_id, MAX(order_id) AS last_id,
       MIN(order_id) FILTER (WHERE order_day < previous_day) AS first_out_of_order
FROM steps;
-- We found: 2,411 orders, numbered O00001 to O02411 without a hole. The dates
-- follow the numbers until O02391. From O02392 on they do not: those 20 are
-- the 4 possible double entries (1.3), the wholesale order, and the 15 test
-- orders (1.5). They were added after the rest.
-- Next: do the tables connect?


-- =====================================================================
-- Chapter 4. Rows with no partner
-- =====================================================================

-- 4.1 We ask: which rows have no match, in both directions?
-- Why: a join drops them without a warning.
SELECT 'items without an order' AS problem, COUNT(DISTINCT order_item_id) AS row_count, MIN(order_id) AS first_id, MAX(order_id) AS last_id
FROM raw_order_items AS i WHERE NOT EXISTS (SELECT 1 FROM raw_orders AS o WHERE o.order_id = i.order_id)
UNION ALL
SELECT 'orders without items', COUNT(DISTINCT order_id), MIN(order_id), MAX(order_id)
FROM raw_orders AS o WHERE NOT EXISTS (SELECT 1 FROM raw_order_items AS i WHERE i.order_id = o.order_id)
UNION ALL
SELECT 'orders with an unknown customer', COUNT(DISTINCT order_id), MIN(customer_id), MAX(customer_id)
FROM raw_orders AS o WHERE NOT EXISTS (SELECT 1 FROM raw_customers AS c WHERE c.customer_id = o.customer_id)
UNION ALL
SELECT 'customers without orders', COUNT(*), MIN(customer_id), MAX(customer_id)
FROM raw_customers AS c WHERE NOT EXISTS (SELECT 1 FROM raw_orders AS o WHERE o.customer_id = c.customer_id)
UNION ALL
SELECT 'items with an unknown product', COUNT(*), MIN(product_id), MAX(product_id)
FROM raw_order_items AS i WHERE NOT EXISTS (SELECT 1 FROM raw_products AS p WHERE p.product_id = i.product_id)
UNION ALL
SELECT 'products never sold', COUNT(*), MIN(product_id), MAX(product_id)
FROM raw_products AS p WHERE NOT EXISTS (SELECT 1 FROM raw_order_items AS i WHERE i.product_id = p.product_id)
UNION ALL
SELECT 'returns without an item', COUNT(*), MIN(order_item_id), MAX(order_item_id)
FROM raw_returns AS r WHERE NOT EXISTS (SELECT 1 FROM raw_order_items AS i WHERE i.order_item_id = r.order_item_id);
-- We found: 25 items without an order (numbers O90000 to O90024, unlike any
-- real order), 18 orders without items, and 10 orders from unknown customers
-- (C7000 to C7009). All products and all returns match. 241 customers never
-- ordered and one product never sold (P040): both are valid.
-- Next: how much money is in the rows with no partner?

-- 4.2 We ask: what are they worth?
SELECT (SELECT SUM(quantity::int * regexp_replace(unit_price, '[^0-9.]', '', 'g')::numeric) FROM (SELECT DISTINCT * FROM raw_order_items) AS i
        WHERE order_id LIKE 'O9%') AS items_without_order,
       (SELECT SUM(order_total::numeric) FROM (SELECT DISTINCT * FROM raw_orders) AS o
        WHERE status <> 'cancelled' AND NOT EXISTS (SELECT 1 FROM raw_order_items AS i WHERE i.order_id = o.order_id)) AS live_orders_without_items,
       (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_orders) AS o WHERE customer_id LIKE 'C7%' AND status = 'delivered') AS delivered_unknown_customer;
-- We found: the 25 items are worth 18,815.00. They have no date, status or
-- customer, so they fit no month. The 18 orders are all live and have totals of
-- 36,519.00 (0.6% of revenue), but no products, so they fit no category.
-- 7 of the 10 orders from unknown customers were delivered, and have no city.
-- Next: for the other orders, do items and totals agree?


-- =====================================================================
-- Chapter 5. Money and quantities that cannot be right
-- =====================================================================

-- 5.1 We ask: how are prices written?
-- Why: a thousands comma or a currency sign breaks a cast to a number.
SELECT regexp_replace(unit_price, '[0-9]+', '9', 'g') AS price_format, COUNT(*) AS item_rows
FROM (SELECT DISTINCT * FROM raw_order_items) AS i GROUP BY 1 ORDER BY 2 DESC;
-- We found: 3 formats. Plain numbers (3,416), a thousands comma (1,249),
-- and "EGP " in front (30). The brief did not mention the last one.
-- Next: once we remove the comma and "EGP", are the prices sensible?

-- 5.2 We ask: what share of the list price did customers pay?
-- Why: it shows discounts, and prices that are typing errors.
SELECT ROUND(regexp_replace(i.unit_price, '[^0-9.]', '', 'g')::numeric / p.list_price::numeric, 2) AS share_of_list_price,
       COUNT(*) AS items, COUNT(*) FILTER (WHERE i.unit_price LIKE 'EGP%') AS egp_items
FROM (SELECT DISTINCT * FROM raw_order_items) AS i JOIN raw_products AS p USING (product_id)
GROUP BY 1 ORDER BY 1;
-- We found: only five levels: 100%, 90%, 85%, 70% (one item, the wholesale
-- order) and 0% (15 items). The levels look like normal discounts, and the
-- "EGP" prices fit the same levels, so they are the same currency and unit.
-- Next: what are the 15 items with price 0?

-- 5.3 We ask: does each free item repeat a paid item in the same order?
-- Why: this separates gifts from lost prices.
WITH items AS (SELECT DISTINCT * FROM raw_order_items)
SELECT COUNT(*) AS free_items, SUM(f.quantity::int) AS free_units,
       COUNT(*) FILTER (WHERE EXISTS (SELECT 1 FROM items AS p WHERE p.order_id = f.order_id AND p.product_id = f.product_id
                                      AND p.unit_price <> '0.00')) AS with_paid_twin,
       MIN(f.order_item_id) AS first_id, MAX(f.order_item_id) AS last_id
FROM items AS f WHERE f.unit_price = '0.00';
-- We found: all 15 are one extra unit of a product that the same order also
-- paid for. This looks like a "buy and get one free" gift, so it is valid.
-- Effect: nothing on revenue, 15 units (0.2%) in Q3. The user decides if a
-- free unit is a unit sold.
-- Next: does the sum of the items equal the order total?

-- 5.4 We ask: in how many orders do the items differ from order_total?
-- Why: the owners said they are always equal. We check it.
WITH sums AS (
    SELECT order_id, SUM(quantity::int * regexp_replace(unit_price, '[^0-9.]', '', 'g')::numeric) AS items_sum
    FROM (SELECT DISTINCT * FROM raw_order_items) AS i GROUP BY order_id
)
SELECT CASE WHEN items_sum IS NULL THEN 'no items' WHEN items_sum = order_total::numeric THEN 'equal'
            WHEN order_total::numeric = 10 * items_sum THEN 'total is exactly 10 times the items'
            ELSE 'other' END AS comparison,
       COUNT(*) AS orders, SUM(order_total::numeric - items_sum) AS total_minus_items, MIN(order_id) AS example
FROM (SELECT DISTINCT * FROM raw_orders) AS o LEFT JOIN sums USING (order_id)
GROUP BY 1 ORDER BY 2 DESC;
-- We found: 2,370 of 2,411 are equal, so the owners are right about the rule.
-- In 22 orders the total is exactly 10 times the items: a misplaced decimal
-- point, 574,337.25 too much. 18 have no items (4.1). One is different: O00778.
-- Effect: none on Q3 and Q4 while revenue comes from the items, as the brief
-- defines it. Never use order_total for revenue without fixing these 22.
-- Next: what is wrong in O00778?

-- 5.5 We ask: which items have an unusually large quantity?
-- Why: one wrong quantity can change a whole category.
SELECT i.order_id, o.customer_id, o.channel, o.order_date::date AS order_day, i.order_item_id, i.product_id,
       i.quantity, i.unit_price, o.order_total
FROM (SELECT DISTINCT * FROM raw_order_items) AS i JOIN (SELECT DISTINCT * FROM raw_orders) AS o USING (order_id)
WHERE (i.quantity::int > 3 AND o.customer_id <> 'C0999') OR i.order_id = 'O00778'
ORDER BY i.quantity::int DESC;
-- We found: outside the test account, no one bought more than 3 units of a
-- product, except in two items. O02396 (400 units) is the wholesale order: the
-- total agrees, and the owners confirmed it. O00778 has 999 units at 670.00,
-- but its total is 2,275.00. With 3 units: 3 x 670 + 265 = 2,275.00, exactly.
-- So 999 is an error, and the real quantity is 3.
-- Effect: 667,320.00 too much. It adds 10.7% to total revenue, and makes
-- April and Home far too high (see 6.3).
-- Next: the numbers are understood. Are the labels consistent?


-- =====================================================================
-- Chapter 6. One city, many spellings, and one category with two names
-- =====================================================================

-- 6.1 We ask: how many spellings does each city have?
-- Why: Q1 groups by city. Each spelling would become its own city.
SELECT CASE WHEN trim(city) IN ('N/A', '-') THEN '(missing)' WHEN lower(trim(city)) = 'alex' THEN 'Alexandria'
            ELSE initcap(trim(city)) END AS real_city,
       COUNT(DISTINCT city) AS spellings, COUNT(*) AS customers,
       COUNT(*) FILTER (WHERE city <> initcap(trim(city)) OR lower(city) = 'alex') AS not_standard
FROM raw_customers GROUP BY 1 ORDER BY 3 DESC;
-- We found: 32 different values for 6 real cities: upper and lower case,
-- spaces before or after, and "Alex". 90 customers are not standard, and 15
-- have no city (9 "N/A", 6 "-").
-- Next: can the postal code tell us the missing city?

-- 6.2 We ask: do postal codes belong to one city?
-- Why: if so, they could fill the gaps.
SELECT COUNT(*) AS code_areas, COUNT(*) FILTER (WHERE cities > 1) AS areas_in_several_cities
FROM (SELECT left(postal_code, 2) AS area, COUNT(DISTINCT lower(trim(city))) AS cities
      FROM raw_customers WHERE trim(city) NOT IN ('N/A', '-') AND lower(city) <> 'alex' GROUP BY 1) AS areas;
-- We found: 98 of 99 code areas appear in several cities. The postal code
-- says nothing about the city, so do not use it. One gap can be filled another
-- way: C0030 (N/A) is the same person as C0886, who lives in Cairo (1.4).
-- Next: categories had two spellings in the brief. What do they do to Q3?

-- 6.3 We ask: what is live revenue per category, and what do the big problems add?
-- Why: this measures the effect on Q3 in one place.
WITH lines AS (
    SELECT p.category, o.customer_id, o.order_id, i.quantity::int AS units,
           regexp_replace(i.unit_price, '[^0-9.]', '', 'g')::numeric AS price
    FROM (SELECT DISTINCT * FROM raw_order_items) AS i
    JOIN (SELECT DISTINCT * FROM raw_orders) AS o USING (order_id)
    JOIN raw_products AS p USING (product_id)
    WHERE o.status <> 'cancelled'
)
SELECT COALESCE(category, 'ALL') AS category, SUM(units * price) AS as_recorded,
       SUM(CASE WHEN units = 999 THEN 3 ELSE units END * price) AS quantity_fixed,
       SUM(CASE WHEN units = 999 THEN 3 ELSE units END * price) FILTER (WHERE customer_id <> 'C0999') AS and_without_test,
       SUM(CASE WHEN units = 999 THEN 3 ELSE units END) FILTER (WHERE customer_id <> 'C0999') AS units_without_test,
       SUM(price * units) FILTER (WHERE order_id = 'O02396') AS wholesale
FROM lines GROUP BY ROLLUP (category) ORDER BY 1;
-- We found: 6,881,420.25 as recorded, 6,214,100.25 with the quantity fixed,
-- and 5,928,350.25 without the test account. "Electronic" and "Electronics"
-- are one category in two rows: 1,321,373.00
-- and 2,345,212.50 without the test account.
-- The wrong quantity nearly doubles Home: 1,532,955.00 instead of 865,635.00.
-- The wholesale order is 148,400.00 of the 483,209.50 in Toys (30.7%). Without
-- it, Toys (334,809.50) falls just below Beauty (337,097.50).
-- Next: we know the problems. Can each question be answered?


-- =====================================================================
-- Chapter 7. Can we answer the questions?
-- =====================================================================
-- These are checks, not final answers. Nothing is cleaned yet.

-- 7.1 Q1. We ask: does each city have enough orders, and could the unusable
-- delivery dates change the order of the cities?
WITH orders AS (
    SELECT CASE WHEN c.city IS NULL OR trim(c.city) IN ('N/A', '-') THEN '(unknown)'
                WHEN lower(trim(c.city)) = 'alex' THEN 'Alexandria' ELSE initcap(trim(c.city)) END AS city,
           o.promised_date::date AS promised_day, o.order_date::date AS order_day,
           CASE WHEN pg_input_is_valid(o.delivery_date, 'date') AND o.delivery_date NOT LIKE '9999%' THEN o.delivery_date::date END AS delivery_day
    FROM (SELECT DISTINCT * FROM raw_orders) AS o LEFT JOIN raw_customers AS c USING (customer_id)
    WHERE o.status = 'delivered' AND o.customer_id <> 'C0999'
)
SELECT city, COUNT(*) AS delivered, COUNT(*) FILTER (WHERE delivery_day IS NULL OR delivery_day < order_day) AS unusable,
       COUNT(*) FILTER (WHERE delivery_day > promised_day) AS late,
       ROUND(100.0 * COUNT(*) FILTER (WHERE delivery_day > promised_day) / COUNT(*), 1) AS late_rate_if_unusable_on_time,
       ROUND(100.0 * COUNT(*) FILTER (WHERE delivery_day > promised_day OR delivery_day IS NULL OR delivery_day < order_day) / COUNT(*), 1) AS late_rate_if_unusable_late,
       ROUND(100.0 * COUNT(*) FILTER (WHERE delivery_day > promised_day) / COUNT(*) FILTER (WHERE delivery_day >= order_day), 1) AS late_rate_without_unusable,
       ROUND(AVG(delivery_day - promised_day) FILTER (WHERE delivery_day > promised_day), 2) AS average_days_late
FROM orders GROUP BY city ORDER BY late_rate_if_unusable_on_time DESC;
-- We found: yes, 115 to 666 delivered orders per city, without the test account.
-- Aswan is first (39.1%) and Tanta second (24.5%), and this holds even if every
-- unusable date was late. Alexandria (18.4%), Mansoura (15.7%) and Giza (15.6%)
-- are close: Mansoura has 10 unusable dates and could go up to 18.4%. So the
-- order of those three is not certain. Cairo is lowest (14.0%).
-- With the 33 unusable orders left out, as the user decided (2.3): Aswan 39.5%,
-- Tanta 24.9%, Alexandria 18.6%, Mansoura 16.2%, Giza 15.8%, Cairo 14.1%.
-- Late orders are 3.3 to 3.7 days late on average in every known city.
-- 24 delivered orders have no city: 7 from unknown customers, 17 from "N/A" or "-".
-- Q1 is Open. SQL can answer it after the cleaning.

-- 7.2 Q2. We ask: do returns fit their orders, and how many orders are in each group?
-- Why: a test needs clean groups that are large enough.
WITH returned AS (
    SELECT i.order_id, MIN(r.return_date::date) AS first_return, BOOL_OR(r.quantity::int > i.quantity::int) AS too_many,
           BOOL_OR(r.reason = 'arrived late') AS says_late, BOOL_OR(r.reason <> 'arrived late') AS other_reason
    FROM raw_returns AS r JOIN (SELECT DISTINCT * FROM raw_order_items) AS i USING (order_item_id) GROUP BY i.order_id
), orders AS (
    SELECT order_id, promised_date::date AS promised_day, order_date::date AS order_day,
           CASE WHEN pg_input_is_valid(delivery_date, 'date') AND delivery_date NOT LIKE '9999%' THEN delivery_date::date END AS delivery_day
    FROM (SELECT DISTINCT * FROM raw_orders) AS o WHERE status = 'delivered' AND customer_id <> 'C0999'
)
SELECT CASE WHEN delivery_day IS NULL OR delivery_day < order_day THEN 'unusable date'
            WHEN delivery_day > promised_day THEN 'late' ELSE 'on time' END AS delivery,
       COUNT(*) AS delivered, COUNT(r.order_id) AS with_return, ROUND(100.0 * COUNT(r.order_id) / COUNT(*), 1) AS return_rate,
       COUNT(*) FILTER (WHERE says_late) AS reason_arrived_late,
       ROUND(100.0 * COUNT(*) FILTER (WHERE other_reason) / COUNT(*), 1) AS return_rate_other_reasons,
       COUNT(*) FILTER (WHERE first_return < delivery_day) AS returned_before_delivery, COUNT(*) FILTER (WHERE too_many) AS too_many_returned
FROM orders LEFT JOIN returned AS r USING (order_id) GROUP BY 1 ORDER BY 2 DESC;
-- We found: late orders have a return in 23.8% of cases (95 of 399), on-time
-- orders in 9.8% (176 of 1,804). No item was returned before its delivery, and
-- none in a larger quantity than was bought.
-- One thing is odd: 41 on-time orders have a return with the reason "arrived
-- late". The customer may have expected it earlier, or a date is wrong. If we
-- leave out that reason, the gap is still there: 18.8% against 7.8%.
-- Q2 is Needs Python: SQL gives both rates, but "bigger than chance" needs a
-- statistical test. Some customers have dozens of orders (7.4), so the test must
-- not treat all orders as independent.

-- 7.3 Q3 and Q4. We ask: is there revenue for every category in every month?
WITH lines AS (
    SELECT to_char(o.order_date::date, 'YYYY-MM') AS month, CASE p.category WHEN 'Electronic' THEN 'Electronics' ELSE p.category END AS category,
           CASE WHEN i.quantity = '999' THEN 3 ELSE i.quantity::int END * regexp_replace(i.unit_price, '[^0-9.]', '', 'g')::numeric AS amount
    FROM (SELECT DISTINCT * FROM raw_order_items) AS i
    JOIN (SELECT DISTINCT * FROM raw_orders) AS o USING (order_id)
    JOIN raw_products AS p USING (product_id)
    WHERE o.status <> 'cancelled' AND o.customer_id <> 'C0999'
)
SELECT month, ROUND(SUM(amount)) AS total, ROUND(SUM(amount) FILTER (WHERE category = 'Electronics')) AS electronics,
       ROUND(SUM(amount) FILTER (WHERE category = 'Home')) AS home, ROUND(SUM(amount) FILTER (WHERE category = 'Clothing')) AS clothing,
       ROUND(SUM(amount) FILTER (WHERE category = 'Beauty')) AS beauty, ROUND(SUM(amount) FILTER (WHERE category = 'Toys')) AS toys
FROM lines GROUP BY month ORDER BY month;
-- We found: yes, every category has revenue in all 12 months. November is the
-- highest month (583,181), but only because of the wholesale order. Without its
-- 148,400 it is 434,781. August is the lowest (326,765) because of the gap in
-- chapter 3.
-- Q3 and Q4 are Open.

-- 7.4 Q5. We ask: how do the customer problems change the repeat rate?
WITH people AS (
    SELECT customer_id, MIN(customer_id) OVER (PARTITION BY lower(trim(email))) AS person FROM raw_customers
), live AS (
    SELECT DISTINCT o.order_id, o.customer_id, COALESCE(p.person, o.customer_id) AS person
    FROM raw_orders AS o LEFT JOIN people AS p USING (customer_id) WHERE o.status <> 'cancelled'
), versions AS (
    SELECT '1 as recorded' AS version, customer_id AS who, COUNT(*) AS orders FROM live GROUP BY 2
    UNION ALL SELECT '2 one id per person', person, COUNT(*) FROM live GROUP BY 2
    UNION ALL SELECT '3 and without test', person, COUNT(*) FROM live WHERE customer_id <> 'C0999' GROUP BY 2
    UNION ALL SELECT '4 and without double entries', person, COUNT(*) FROM live
              WHERE customer_id <> 'C0999' AND order_id NOT IN ('O02392', 'O02393', 'O02394', 'O02395') GROUP BY 2
)
SELECT version, COUNT(*) AS customers, COUNT(*) FILTER (WHERE orders > 1) AS came_back,
       ROUND(100.0 * COUNT(*) FILTER (WHERE orders > 1) / COUNT(*), 1) AS repeat_rate, MAX(orders) AS most_orders
FROM versions GROUP BY version ORDER BY version;
-- We found: 56.0% as recorded (357 of 638). One id per person gives 58.2%. The
-- test account and the double entries change it by only 0.1 points each: 58.0%.
-- One customer has 61 orders, so a few people order very often.
-- Q5 is Open.

-- 7.5 Q6. We ask: does any column hold a cost?
SELECT table_name, string_agg(column_name, ', ' ORDER BY ordinal_position) AS columns
FROM information_schema.columns WHERE table_schema = 'public' AND table_name LIKE 'raw\_%' GROUP BY table_name ORDER BY table_name;
-- We found: no cost, margin or supplier price in any of the 5 tables.
-- list_price is a selling price. Q6 is Data Missing: we need the purchase cost
-- of each of the 40 products, from the owners or their supplier invoices.
