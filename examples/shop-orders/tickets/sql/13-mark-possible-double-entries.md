# 13. Mark orders that may be entered twice

- **Status:** Done
- **Type:** Cleaning
- **Question:** Q3, Q4, Q5
- **Tables or files:** changes `clean_orders`
- **Depends on:** 01
- **Source:** P15 in reports/sql-explore.md, Chapter 1 (query 1.3)

## What to do

Add the column `is_possible_double_entry`, true for O02392, O02393, O02394 and O02395.

## Cleaning decision

- **Affected rows:** 4 orders, 3,047.00 revenue
- **Suggested fix:** keep them and mark them. They count in all results.
- **Reason:** each equals an earlier order in everything but the number, and was added out of date order. The data cannot prove that it is a double entry, and you have not decided.
- **Alternatives:** remove these 4 orders and their 5 items (I004665 to I004669), as the exploration report suggests. Revenue would drop by 3,047.00 (0.05%) and the repeat rate by about 0.1 points. If you choose this, change the expected numbers in tickets 17, 18 and 19.

## How to check

- [x] `is_possible_double_entry` is true in exactly these 4 rows
- [x] `clean_orders` has the same number of rows as before
- [x] O01337, O01338, O02025 and O02033 are not marked

## Result

Done. The 4 orders are marked and still count in all results.

- `is_possible_double_entry` is true for O02392, O02393, O02394 and O02395 only (3,047.00). They equal O01170, O00180, O00427 and O01128.
- O01337, O01338, O02025 and O02033 are not marked. The row count did not change.
- Code: `sql/02-clean.sql`, `clean_orders`, the line marked "ticket 13".
