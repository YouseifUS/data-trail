-- =====================================================================
-- Shop orders 2025: clean views
-- Database: PostgreSQL 18, database "shop"
-- Run from the project folder: psql -d shop -v ON_ERROR_STOP=1 -f sql/02-clean.sql
--
-- Safe to run again: it drops the clean views, and only those, and creates
-- them again in one transaction. The raw tables are never changed.
-- =====================================================================

\set ON_ERROR_STOP on

BEGIN;

DROP VIEW IF EXISTS clean_returns;
DROP VIEW IF EXISTS clean_orders;        -- reads clean_order_items
DROP VIEW IF EXISTS clean_order_items;
DROP VIEW IF EXISTS clean_customers;
DROP VIEW IF EXISTS clean_products;


-- =====================================================================
-- clean_products
-- =====================================================================
-- Ticket 08 (Q3, Q4): one Electronics category. list_price as a number.
CREATE VIEW clean_products AS
SELECT product_id,
       product_name,
       CASE category WHEN 'Electronic' THEN 'Electronics' ELSE category END AS category,
       list_price::numeric(12,2) AS list_price,
       category = 'Electronic' AS is_category_corrected
FROM raw_products;


-- =====================================================================
-- clean_customers (no name, email or phone)
-- =====================================================================
-- Ticket 09 (Q1): one spelling per city. "N/A" and "-" become empty.
-- Ticket 10 (all): the shop's own test account C0999 is left out.
-- Ticket 11 (Q5): person_id links two ids of one person. The name, email and
--                 phone are used to match, but the view does not show them.
-- Ticket 12 (Q1): C0030 gets the city of the same person's other id, C0886.
CREATE VIEW clean_customers AS
WITH spelled AS (
    SELECT customer_id,
           city AS written_city,
           CASE lower(btrim(city))
               WHEN 'alex' THEN 'Alexandria'
               WHEN 'alexandria' THEN 'Alexandria'
               WHEN 'aswan' THEN 'Aswan'
               WHEN 'cairo' THEN 'Cairo'
               WHEN 'giza' THEN 'Giza'
               WHEN 'mansoura' THEN 'Mansoura'
               WHEN 'tanta' THEN 'Tanta'
               WHEN 'n/a' THEN NULL
               WHEN '-' THEN NULL
               ELSE city          -- an unknown value stays visible, never silently emptied
           END AS city,
           postal_code,
           to_date(signup_date, 'YYYY-MM-DD') AS signup_date,
           -- ticket 11: the lowest id with the same email, phone and name
           MIN(customer_id) OVER (
               PARTITION BY lower(replace(email, ' ', '')),
                            right(regexp_replace(phone, '[^0-9]', '', 'g'), 10),
                            lower(regexp_replace(btrim(full_name), '\s+', ' ', 'g'))
           ) AS person_id
    FROM raw_customers
), filled AS (
    -- ticket 12: only C0030, only while its own city is empty, and only from C0886
    SELECT s.*, other.city AS filled_city
    FROM spelled AS s
    LEFT JOIN spelled AS other
           ON s.customer_id = 'C0030' AND s.city IS NULL
          AND other.customer_id = 'C0886' AND other.person_id = s.person_id
)
SELECT customer_id,
       person_id,                                                      -- ticket 11
       COALESCE(city, filled_city) AS city,                            -- ticket 12
       COALESCE(city <> written_city, false) AS is_city_corrected,
       filled_city IS NOT NULL AS is_city_filled,                      -- ticket 12
       postal_code,
       signup_date
FROM filled
WHERE customer_id <> 'C0999';                                          -- ticket 10


-- =====================================================================
-- clean_order_items
-- =====================================================================
-- Ticket 02 (all): one row per order_item_id (exact copies removed).
-- Ticket 05 (Q3, Q4): price and quantity as numbers.
-- Ticket 06 (Q3, Q4): quantity of item I001539 corrected from 999 to 3.
-- Ticket 10 (all): items of the test account's orders are left out.
-- Ticket 14 (Q3, Q4): items whose order number is in no order are marked.
--                 The test uses raw_orders, because clean_orders reads this view.
CREATE VIEW clean_order_items AS
WITH items AS (
    SELECT DISTINCT * FROM raw_order_items                            -- ticket 02
)
SELECT i.order_item_id,
       i.order_id,
       i.product_id,
       CASE WHEN i.order_item_id = 'I001539' AND i.quantity = '999' THEN 3   -- ticket 06
            ELSE i.quantity::integer END AS quantity,                        -- ticket 05
       regexp_replace(i.unit_price, '^EGP |,', '', 'g')::numeric(12,2) AS unit_price,  -- ticket 05
       i.order_item_id = 'I001539' AND i.quantity = '999' AS is_quantity_corrected,    -- ticket 06
       NOT EXISTS (SELECT 1 FROM raw_orders AS o WHERE o.order_id = i.order_id) AS has_no_order  -- ticket 14
FROM items AS i
WHERE NOT EXISTS (SELECT 1 FROM raw_orders AS t                        -- ticket 10
                  WHERE t.order_id = i.order_id AND t.customer_id = 'C0999');


-- =====================================================================
-- clean_orders
-- =====================================================================
-- Ticket 01 (all): one row per order (exact copies removed).
-- Ticket 03 (all): dates and totals get their types. Slash dates are day/month/year.
-- Ticket 04 (Q1, Q2): unusable delivery dates are emptied, with the reason.
-- Ticket 07 (all): totals that are exactly 10 times the items are corrected.
-- Ticket 10 (all): the orders of the test account C0999 are left out.
-- Ticket 13 (Q3, Q4, Q5): four orders that may be entered twice are marked.
--                 They stay, and count in all results.
CREATE VIEW clean_orders AS
WITH orders AS (
    SELECT DISTINCT * FROM raw_orders                                 -- ticket 01
    WHERE customer_id <> 'C0999'                                      -- ticket 10
), typed AS (
    SELECT order_id,
           customer_id,
           CASE WHEN order_date LIKE '%/%' THEN to_date(order_date, 'DD/MM/YYYY')        -- ticket 03
                ELSE to_date(order_date, 'YYYY-MM-DD') END AS order_date,
           channel,
           status,
           CASE WHEN promised_date LIKE '%/%' THEN to_date(promised_date, 'DD/MM/YYYY')  -- ticket 03
                ELSE to_date(promised_date, 'YYYY-MM-DD') END AS promised_date,
           delivery_date AS written_delivery,
           -- ticket 04: rewrite day/month/year as year-month-day, which can be tested safely
           regexp_replace(delivery_date, '^(\d{2})/(\d{2})/(\d{4})$', '\3-\2-\1') AS delivery_iso,
           order_total::numeric(12,2) AS order_total                                     -- ticket 03
    FROM orders
), delivery AS (
    SELECT t.*,
           CASE WHEN pg_input_is_valid(delivery_iso, 'date') THEN delivery_iso::date END AS delivery_day
    FROM typed AS t
), checked AS (
    SELECT d.*,
           CASE WHEN written_delivery IS NULL THEN NULL                                  -- ticket 04
                WHEN delivery_iso = '9999-12-31' THEN 'missing_code'
                WHEN delivery_day IS NULL THEN 'not_a_date'
                WHEN delivery_day < order_date THEN 'before_order'
           END AS delivery_date_issue
    FROM delivery AS d
), item_sums AS (
    SELECT order_id, SUM(quantity * unit_price) AS items_sum          -- ticket 07
    FROM clean_order_items
    GROUP BY order_id
)
SELECT c.order_id,
       c.customer_id,
       c.order_date,
       c.channel,
       c.status,
       c.promised_date,
       CASE WHEN c.delivery_date_issue IS NULL THEN c.delivery_day END AS delivery_date,  -- ticket 04
       c.delivery_date_issue,
       CASE WHEN c.order_total = 10 * s.items_sum THEN s.items_sum::numeric(12,2)        -- ticket 07
            ELSE c.order_total END AS order_total,
       COALESCE(c.order_total = 10 * s.items_sum AND s.items_sum <> 0, false) AS is_order_total_corrected,
       c.order_id IN ('O02392', 'O02393', 'O02394', 'O02395') AS is_possible_double_entry   -- ticket 13
FROM checked AS c
LEFT JOIN item_sums AS s USING (order_id);


-- =====================================================================
-- clean_returns
-- =====================================================================
-- Ticket 15 (Q2): correct types. All returns are kept.
CREATE VIEW clean_returns AS
SELECT return_id,
       order_item_id,
       to_date(return_date, 'YYYY-MM-DD') AS return_date,
       quantity::integer AS quantity,
       reason
FROM raw_returns;

COMMIT;
