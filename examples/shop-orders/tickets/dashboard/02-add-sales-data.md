# 02. Add the sales data sheet

- **Status:** Done
- **Type:** Build
- **Question:** Q3, Q4
- **Tables or files:** reads `data/clean/order_items.csv`, `orders.csv`, `products.csv`; adds `data_sales` to the workbook
- **Depends on:** 01
- **Source:** reports/dashboard-plan.md, "Data sheets in the workbook"

## What to do

Add a hidden sheet `data_sales` with an Excel table, one row per item line of an order that is not cancelled. Leave out items with `has_no_order` = true.

Columns: `month` (1 to 12, from `orders.order_date`), `category` (from `products`), `quantity`, `revenue` (`quantity` × `unit_price`), `is_wholesale` (true for order `O02396`). No ids.

## How to check

- [x] `data_sales` has 4,406 data rows and exactly the five columns above.
- [x] `revenue` adds up to 5,928,350.25 and `quantity` to 6,234.
- [x] Revenue and units by category: Electronics 3,666,585.50 / 1,285; Home 865,635.00 / 1,218; Clothing 575,822.75 / 1,197; Toys 483,209.50 / 1,370; Beauty 337,097.50 / 1,164.
- [x] One row has `is_wholesale` = true: month 11, Toys, quantity 400, revenue 148,400.00.

## Result

Done. `data_sales` has 4,406 rows and five columns.

Revenue 5,928,350.25, units 6,234; the five categories match the ticket. One wholesale row: month 11, Toys, 400 units, 148,400.00.

Code: `dashboard/build_dashboard.py`, section "Ticket 02". Checks: `dashboard/check_dashboard.py`, lines marked [02].
