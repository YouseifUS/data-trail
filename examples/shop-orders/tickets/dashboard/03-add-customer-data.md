# 03. Add the customer data sheet

- **Status:** Done
- **Type:** Build
- **Question:** Q5
- **Tables or files:** reads `data/clean/orders.csv` and `customers.csv`; adds `data_customers` to the workbook
- **Depends on:** 01
- **Source:** reports/dashboard-plan.md, "Relationships" and "Data sheets in the workbook"

## What to do

Add a hidden sheet `data_customers` with an Excel table, one row per person with at least one order that is not cancelled. The only column is `order_count` (their orders that are not cancelled).

A person is `customers.person_id`, because one person can have two customer ids. A customer id that is not in `customers.csv` (C7000 to C7009) counts as its own person.

## How to check

- [x] `data_customers` has 628 data rows and one column, `order_count`.
- [x] 365 rows have `order_count` of 2 or more.
- [x] `order_count` adds up to the number of rows in `orders.csv` whose `status` is not `cancelled`.

## Result

Done. `data_customers` has 628 rows and one column, `order_count`.

365 rows have 2 or more. The column adds up to 2,262, the number of orders not cancelled.

Code: `dashboard/build_dashboard.py`, section "Ticket 03". Checks: `dashboard/check_dashboard.py`, lines marked [03].
