# 06. Fix the 999 quantity in order O00778

- **Status:** Done
- **Type:** Cleaning
- **Question:** Q3, Q4
- **Tables or files:** changes `clean_order_items`
- **Depends on:** 02
- **Source:** P1 in reports/sql-explore.md, Chapter 5 (query 5.5)

## What to do

Correct the quantity of item I001539 (order O00778) from 999 to 3, and mark it in a new column, `is_quantity_corrected`.

## Cleaning decision

- **Affected rows:** 1 item
- **Suggested fix:** put 3 in `quantity`, and set `is_quantity_corrected` to true for this item only.
- **Reason:** the order total is 2,275.00, and 3 x 670 + 265 = 2,275.00 exactly.
- **Alternatives:** empty the quantity or remove the item: revenue would be 2,010.00 too low. Keep 999: revenue would be 667,320.00 too high.
- **Keep:** the wholesale order O02396 (400 units) is real. Do not change it.

## How to check

- [x] Item I001539 has `quantity` 3, and is the only row with `is_quantity_corrected` true
- [x] The items of O00778 add up to 2,275.00
- [x] Item I004670 (order O02396) still has `quantity` 400

## Result

Done. Item I001539 has quantity 3.

- It is the only row with `is_quantity_corrected` true.
- The items of O00778 add up to 2,275.00, its order total.
- I004670 (wholesale order O02396) still has quantity 400.
- Code: `sql/02-clean.sql`, `clean_order_items`, the lines marked "ticket 06".
