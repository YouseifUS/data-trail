# 14. Mark items that have no order

- **Status:** Done
- **Type:** Cleaning
- **Question:** Q3, Q4
- **Tables or files:** changes `clean_order_items`; reads `clean_orders`
- **Depends on:** 01, 02
- **Source:** P11 in reports/sql-explore.md, Chapter 4 (queries 4.1, 4.2)

## What to do

Add the column `has_no_order` to `clean_order_items`.

## Cleaning decision

- **Affected rows:** 25 items (orders O90000 to O90024), 18,815.00
- **Suggested fix:** keep them and mark them. Revenue joins items to orders, so they are not counted: they have no date or status.
- **Reason:** the data cannot say what they are. Ask the owners about the O90000 numbers.
- **Alternatives:** remove them, as the exploration report suggests. The results stay the same.

## How to check

- [x] `has_no_order` is true in 25 rows, all with `order_id` O90000 to O90024
- [x] These rows add up to 18,815.00
- [x] `clean_order_items` has the same number of rows as before

## Result

Done. 25 items are marked with `has_no_order`.

- All belong to O90000 to O90024, and add up to 18,815.00. 4,680 rows, as before. They have no returns.
- One difference from "Tables or files": the view tests against `raw_orders`, not `clean_orders`. `clean_orders` already reads this view (ticket 07), and two views cannot read each other. The result is the same: 0 rows differ from a test against `clean_orders`.
- Code: `sql/02-clean.sql`, `clean_order_items`, the lines marked "ticket 14".
