# 03. Read order dates and set order column types

- **Status:** Done
- **Type:** Cleaning
- **Question:** All
- **Tables or files:** changes `clean_orders`
- **Depends on:** 01
- **Source:** P14 in reports/sql-explore.md, Chapter 2 (queries 2.1, 2.2)

## What to do

Set the types in `clean_orders`: `order_date` and `promised_date` as dates, `order_total` as a number. Ids, `channel` and `status` stay text. `delivery_date` is ticket 04.

## Cleaning decision

- **Affected rows:** 630 app orders use day/month/year. All others use year-month-day.
- **Suggested fix:** convert each format with an explicit pattern (`to_date` with `DD/MM/YYYY` for slash dates). Do not rely on the `datestyle` setting.
- **Reason:** the first part of the slash dates goes up to 31 and the second only to 12.
- **Alternatives:** None. Month/day/year does not fit the data.

## How to check

- [x] `clean_orders` still has 2,411 rows
- [x] No `order_date`, `promised_date` or `order_total` is empty
- [x] All order dates are in 2025
- [x] `promised_date` minus `order_date` is 5 days for every order, including all 630 app orders

## Result

Done. The dates and `order_total` have their types.

- 2,411 rows. No empty `order_date`, `promised_date` or `order_total`.
- Order dates run from 2025-01-01 to 2025-12-31.
- `promised_date` - `order_date` is 5 days in all 2,411 orders, including all 630 app orders.
- Code: `sql/02-clean.sql`, `clean_orders`, the parts marked "ticket 03".
