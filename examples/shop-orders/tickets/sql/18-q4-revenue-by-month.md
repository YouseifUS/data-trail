# 18. Q4: revenue by month, in total and by category

- **Status:** Done
- **Type:** Question
- **Question:** Q4
- **Tables or files:** reads `clean_orders`, `clean_order_items`, `clean_products`; adds to `sql/03-answers.sql`
- **Depends on:** 01, 02, 03, 05, 06, 08, 10
- **Source:** reports/sql-explore.md, Questions, Chapter 7 (query 7.3)

## What to do

How did revenue change by month in 2025, in total and by category?

KPI rules from `brief.md`:

- **Revenue:** "`quantity` × `unit_price` from order_items, for every order that is not cancelled (delivered and shipped). Includes VAT. Returns are not subtracted."
- **Month:** "The month of `order_date`."

Add these notes to the result:

- "The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low." Do not fill the gap with estimates.
- November includes the wholesale order O02396 (148,400.00, Toys). Show November and Toys with and without it.

## How to check

- [x] 12 months, and every category has revenue in each
- [x] The months add up to 5,928,350.25, and the categories of each month add up to its total
- [x] November is about 583,181 (434,781 without the wholesale order)
- [x] August is the lowest month, about 326,765

## Result

Done. Revenue for every month and category is in chapter Q4.

| Month | Revenue | Change |
|---|---|---|
| 2025-01 | 535,136.25 | |
| 2025-02 | 426,316.25 | -20.3% |
| 2025-03 | 580,463.00 | +36.2% |
| 2025-04 | 498,784.25 | -14.1% |
| 2025-05 | 445,522.50 | -10.7% |
| 2025-06 | 522,094.75 | +17.2% |
| 2025-07 | 532,072.25 | +1.9% |
| 2025-08 | 326,765.00 | -38.6% |
| 2025-09 | 525,349.50 | +60.8% |
| 2025-10 | 498,929.75 | -5.0% |
| 2025-11 | 583,180.50 | +16.9% |
| 2025-12 | 453,736.25 | -22.2% |

Notes:
- The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low. Nothing is estimated.
- November includes the wholesale order O02396 (148,400.00). Without it November is 434,780.50. Toys in November: 170,653.00 with it, 22,253.00 without.

Checks: 12 months, every category in each. The months add up to 5,928,350.25, and no month has a difference between its total and its categories. August is the lowest.
- Code: `sql/03-answers.sql`, chapter Q4.
