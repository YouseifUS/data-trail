-- =====================================================================
-- Shop orders 2025: write the clean views to data/clean/
-- Run from the project folder, after sql/02-clean.sql:
--   psql -d shop -v ON_ERROR_STOP=1 -f sql/04-export.sql
-- No view holds a name, email or phone. Missing values are written as empty.
-- True/false columns are cast to text, so that they read "true" and "false".
-- =====================================================================

\set ON_ERROR_STOP on
\! mkdir -p data/clean

\copy (SELECT order_id, customer_id, order_date, channel, status, promised_date, delivery_date, delivery_date_issue, order_total, is_order_total_corrected::text, is_possible_double_entry::text FROM clean_orders ORDER BY order_id) TO 'data/clean/orders.csv' WITH (FORMAT csv, HEADER true)
\copy (SELECT order_item_id, order_id, product_id, quantity, unit_price, is_quantity_corrected::text, has_no_order::text FROM clean_order_items ORDER BY order_item_id) TO 'data/clean/order_items.csv' WITH (FORMAT csv, HEADER true)
\copy (SELECT product_id, product_name, category, list_price, is_category_corrected::text FROM clean_products ORDER BY product_id) TO 'data/clean/products.csv' WITH (FORMAT csv, HEADER true)
\copy (SELECT customer_id, person_id, city, is_city_corrected::text, is_city_filled::text, postal_code, signup_date FROM clean_customers ORDER BY customer_id) TO 'data/clean/customers.csv' WITH (FORMAT csv, HEADER true)
\copy (SELECT return_id, order_item_id, return_date, quantity, reason FROM clean_returns ORDER BY return_id) TO 'data/clean/returns.csv' WITH (FORMAT csv, HEADER true)
