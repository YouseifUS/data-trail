# 05. Read item prices and quantities as numbers

- **Status:** Done
- **Type:** Cleaning
- **Question:** Q3, Q4
- **Tables or files:** changes `clean_order_items`
- **Depends on:** 02
- **Source:** P13 in reports/sql-explore.md, Chapter 5 (queries 5.1 to 5.3)

## What to do

Make `unit_price` a number and `quantity` a whole number.

## Cleaning decision

- **Affected rows:** 1,249 items with a thousands comma, 30 with `EGP ` in front
- **Suggested fix:** remove the comma and `EGP `, then convert.
- **Reason:** the `EGP ` prices fit the same discount levels as the others, so they are the same currency and unit. Only the writing differs.
- **Alternatives:** None that keeps the revenue.
- **Keep:** the 15 items with price 0 (likely gifts) and the discounted prices are valid.

## How to check

- [x] `clean_order_items` still has 4,695 rows
- [x] No `unit_price` or `quantity` is empty
- [x] 15 items have `unit_price` 0

## Result

Done. `unit_price` is a number and `quantity` a whole number.

- 4,695 rows, no empty price or quantity. 15 items have price 0.
- Removed the thousands comma in 1,249 items and `EGP ` in 30.
- Code: `sql/02-clean.sql`, `clean_order_items`, the lines marked "ticket 05".
