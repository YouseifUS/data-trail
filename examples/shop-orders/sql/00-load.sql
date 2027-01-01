-- =====================================================================
-- Load the raw CSV files, exactly as they are.
-- Database: PostgreSQL 18, database "shop"
-- Run from the project folder: psql -d shop -v ON_ERROR_STOP=1 -f sql/00-load.sql
--
-- Every column is TEXT, so that no bad value is rejected or changed.
-- There is no DROP: if the tables already exist, this file stops with an
-- error and changes nothing. Everything runs in one transaction.
-- =====================================================================

\set ON_ERROR_STOP on

BEGIN;

CREATE TABLE raw_customers (
    customer_id TEXT,
    full_name   TEXT,
    email       TEXT,
    phone       TEXT,
    city        TEXT,
    postal_code TEXT,
    signup_date TEXT
);

CREATE TABLE raw_products (
    product_id   TEXT,
    product_name TEXT,
    category     TEXT,
    list_price   TEXT
);

CREATE TABLE raw_orders (
    order_id      TEXT,
    customer_id   TEXT,
    order_date    TEXT,
    channel       TEXT,
    status        TEXT,
    promised_date TEXT,
    delivery_date TEXT,
    order_total   TEXT
);

CREATE TABLE raw_order_items (
    order_item_id TEXT,
    order_id      TEXT,
    product_id    TEXT,
    quantity      TEXT,
    unit_price    TEXT
);

CREATE TABLE raw_returns (
    return_id     TEXT,
    order_item_id TEXT,
    return_date   TEXT,
    quantity      TEXT,
    reason        TEXT
);

\copy raw_customers FROM 'data/raw/customers.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy raw_products FROM 'data/raw/products.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy raw_orders FROM 'data/raw/orders.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy raw_order_items FROM 'data/raw/order_items.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy raw_returns FROM 'data/raw/returns.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')

COMMIT;

-- Row counts, to compare with the records a CSV parser counts in each file:
-- customers 893, products 40, orders 2446, order_items 4715, returns 296.
SELECT 'raw_customers' AS table_name, COUNT(*) AS row_count FROM raw_customers
UNION ALL SELECT 'raw_products',    COUNT(*) FROM raw_products
UNION ALL SELECT 'raw_orders',      COUNT(*) FROM raw_orders
UNION ALL SELECT 'raw_order_items', COUNT(*) FROM raw_order_items
UNION ALL SELECT 'raw_returns',     COUNT(*) FROM raw_returns
ORDER BY table_name;
