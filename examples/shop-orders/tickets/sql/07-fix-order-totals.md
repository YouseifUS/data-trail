# 07. Fix order totals that are 10 times too high

- **Status:** Done
- **Type:** Cleaning
- **Question:** All
- **Tables or files:** changes `clean_orders`; reads `clean_order_items`
- **Depends on:** 01, 02, 03, 05
- **Source:** P12 in reports/sql-explore.md, Chapter 5 (query 5.4)

## What to do

Where `order_total` is exactly 10 times the sum of the items, replace it with that sum, and mark the row in a new column, `is_order_total_corrected`. Revenue in Q3 and Q4 comes from the items, so this protects later uses of `order_total`.

## Cleaning decision

- **Affected rows:** 22 orders
- **Suggested fix:** correct the total as above.
- **Reason:** the owners said the total equals the sum of the items, and 2,370 orders agree. A factor of exactly 10 is a misplaced decimal point.
- **Alternatives:** empty these totals (a sum of `order_total` would miss these orders), or keep them (a sum would be 574,337.25 too high).
- **Keep:** the 18 orders without items keep their total. O00778 has a wrong quantity, not a wrong total (ticket 06).

## How to check

- [x] `is_order_total_corrected` is true in 22 rows
- [x] In each of these rows, `order_total` equals the sum of its items
- [x] The sum of `order_total` is 574,337.25 lower than before this ticket
- [x] `clean_orders` has the same number of rows as before

## Result

Done. 22 order totals were 10 times their items and are corrected.

- `is_order_total_corrected` is true in 22 rows, and each equals the sum of its items.
- The sum of `order_total` went from 7,092,222.25 to 6,517,885.00 (574,337.25 lower), measured before ticket 10.
- 2,411 rows, as before. The 18 orders without items keep their totals (36,519.00).
- Code: `sql/02-clean.sql`, `clean_orders`, the parts marked "ticket 07".
