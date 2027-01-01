# 01. Remove exact copies of orders

- **Status:** Done
- **Type:** Cleaning
- **Question:** All
- **Tables or files:** reads `raw_orders`; creates `clean_orders`
- **Depends on:** None
- **Source:** P6 in reports/sql-explore.md, Chapter 1 (queries 1.1, 1.2)

## What to do

Create the view `clean_orders` with one row per order. It has no personal columns.

## Cleaning decision

- **Affected rows:** 35 extra rows (2,446 rows, 2,411 order numbers)
- **Suggested fix:** keep one row of each set of identical rows (`SELECT DISTINCT`).
- **Reason:** every extra row equals another in all columns, and the owners confirmed that a repeated order number is one order.
- **Alternatives:** keep the copies. Q3 and Q4 revenue would be too high, and Q5 would show false returning customers.

## How to check

- [x] `clean_orders` has 2,411 rows: 2,446 raw rows minus 35 copies
- [x] `order_id` is unique

## Result

Done. `clean_orders` was created with one row per order and no personal columns.

- 2,446 raw rows - 35 exact copies = 2,411 rows, 2,411 distinct `order_id`.
- After ticket 10 the view has 2,396 rows: 2,446 - 35 copies - 15 test orders.
- Code: `sql/02-clean.sql`, `clean_orders`, the parts marked "ticket 01".
