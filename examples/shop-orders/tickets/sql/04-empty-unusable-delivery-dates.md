# 04. Empty the unusable delivery dates

- **Status:** Done
- **Type:** Cleaning
- **Question:** Q1, Q2
- **Tables or files:** changes `clean_orders`
- **Depends on:** 01, 03
- **Source:** P3 in reports/sql-explore.md, Chapter 2 (queries 2.3, 2.4)

## What to do

Make `delivery_date` a date. Empty the values that cannot be right, and say why in a new column, `delivery_date_issue` (`missing_code`, `not_a_date`, `before_order`, otherwise empty). The column is exported too.

## Cleaning decision

- **Affected rows:** 33 delivered orders: 20 are `9999-12-31`, 5 are dates that do not exist, 8 are before the order date
- **Suggested fix:** keep the orders, set `delivery_date` to `NULL`, and fill `delivery_date_issue`. Read both date formats (some app delivery dates use year-month-day). Test a value before converting it, because a bad date stops PostgreSQL.
- **Reason:** the rest of each order is good and counts in revenue. You decided on 2027-01-01 to leave these orders out of the late rate.
- **Alternatives:** remove the orders (revenue would be too low), or count them as on time (the late rate would be too low).

## How to check

- [x] `clean_orders` still has 2,411 rows
- [x] `delivery_date_issue` is filled in 33 rows: 20 `missing_code`, 5 `not_a_date`, 8 `before_order`
- [x] `delivery_date` is empty in 193 rows: 33 here, 134 cancelled and 26 shipped
- [x] No `delivery_date` is before its `order_date`

## Result

Done. 33 unusable delivery dates are empty, and `delivery_date_issue` says why.

- 20 `missing_code`, 5 `not_a_date`, 8 `before_order`. All are delivered orders.
- `delivery_date` is empty in 193 rows: 33 + 134 cancelled + 26 shipped. No other delivered order lost its date.
- No `delivery_date` is before its `order_date`. 2,411 rows.
- `brief.md` still divides the late rate by all delivered orders. Your decision of 2027-01-01 replaces that.
- Code: `sql/02-clean.sql`, `clean_orders`, the parts marked "ticket 04".
