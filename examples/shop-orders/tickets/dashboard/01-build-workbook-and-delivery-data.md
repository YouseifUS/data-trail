# 01. Create the workbook and the delivery data sheet

- **Status:** Done
- **Type:** Build
- **Question:** All
- **Tables or files:** reads `data/analysis/order_flags.csv` and `data/clean/orders.csv`; creates `dashboard/build_dashboard.py` and `dashboard/shop_orders_2025.xlsx`
- **Depends on:** None
- **Source:** reports/dashboard-plan.md, "Data model" and "Pages and visuals"

## What to do

Create a build script that writes the Excel workbook (it must open in Excel for Mac). Later tickets add to the same script.

- Three visible sheets in this order: `Delivery` (opens first), `Sales`, `Customers`. Each has its name as the title and, under it, "Orders dated 2025. Not refreshed."
- A hidden sheet `data_delivery` (hidden, not protected) with an Excel table, one row per usable delivered order. Columns: `city`, `is_late`, `days_late`, `has_return`, `has_return_not_late_reason`.
- `days_late` = `delivery_date` − `promised_date` from `orders.csv`, filled for late orders only.
- Write the source value `unknown city` as `Unknown city`.
- No customer ids, order ids or other personal fields.

## How to check

- [x] `data_delivery` has 2,203 data rows and exactly the five columns above.
- [x] `is_late` is true on 399 rows. `days_late` is filled on those 399 and empty on the other 1,804, and its average is 3.49.
- [x] 114 rows are Aswan and 23 are `Unknown city`.
- [x] The visible sheets are `Delivery`, `Sales`, `Customers` in that order, `Delivery` is the active sheet, and `data_delivery` is hidden.

## Result

Done. The workbook has the three visible sheets (Delivery opens first) and the hidden sheet `data_delivery`.

2,203 rows, five columns. 399 late, `days_late` filled on those only, average 3.49. 114 Aswan, 23 `Unknown city`. The rows also equal the source files as a set.

Code: `dashboard/build_dashboard.py`, section "Ticket 01". Checks: `dashboard/check_dashboard.py`, lines marked [01].
