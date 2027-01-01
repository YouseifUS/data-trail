# 02. Remove exact copies of order items

- **Status:** Done
- **Type:** Cleaning
- **Question:** All
- **Tables or files:** reads `raw_order_items`; creates `clean_order_items`
- **Depends on:** None
- **Source:** P6 in reports/sql-explore.md, Chapter 1 (queries 1.1, 1.2)

## What to do

Create the view `clean_order_items` with one row per `order_item_id`. It has no personal columns.

## Cleaning decision

- **Affected rows:** 20 extra rows (4,715 rows, 4,695 item ids)
- **Suggested fix:** keep one row of each set of identical rows (`SELECT DISTINCT`).
- **Reason:** every extra row equals another in all columns, including its id.
- **Alternatives:** keep the copies. Revenue and units would be too high.

## How to check

- [x] `clean_order_items` has 4,695 rows: 4,715 raw rows minus 20 copies
- [x] `order_item_id` is unique

## Result

Done. `clean_order_items` was created with one row per item.

- 4,715 raw rows - 20 exact copies = 4,695 rows, 4,695 distinct `order_item_id`.
- After ticket 10 the view has 4,680 rows: 4,715 - 20 copies - 15 test items.
- Code: `sql/02-clean.sql`, `clean_order_items`, the parts marked "ticket 02".
