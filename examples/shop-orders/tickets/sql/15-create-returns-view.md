# 15. Create the returns view with correct types

- **Status:** Done
- **Type:** Build
- **Question:** Q2
- **Tables or files:** reads `raw_returns`; creates `clean_returns`
- **Depends on:** None
- **Source:** reports/sql-explore.md, Tables, Chapters 4 and 7 (query 7.2). No problems found.

## What to do

Create `clean_returns` with `return_date` as a date and `quantity` as a whole number. Ids and `reason` stay text. No personal columns. Q2 is answered later in Python, which needs this view.

Keep all returns, including the 41 "arrived late" returns on orders that were on time. The report suggests keeping them.

## How to check

- [x] `clean_returns` has 296 rows and `return_id` is unique
- [x] No `return_date` or `quantity` is empty
- [x] Every `order_item_id` exists in `raw_order_items`

## Result

Done. `clean_returns` was created.

- 296 rows, 296 distinct `return_id`, no empty date or quantity.
- Every `order_item_id` is in `raw_order_items`, and also in `clean_order_items`.
- The 41 "arrived late" returns on on-time orders are kept.
- Code: `sql/02-clean.sql`, `clean_returns`.
