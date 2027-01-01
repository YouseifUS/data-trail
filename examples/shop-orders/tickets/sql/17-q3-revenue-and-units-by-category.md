# 17. Q3: revenue and units by category

- **Status:** Done
- **Type:** Question
- **Question:** Q3
- **Tables or files:** reads `clean_orders`, `clean_order_items`, `clean_products`; adds to `sql/03-answers.sql`
- **Depends on:** 01, 02, 05, 06, 08, 10
- **Source:** reports/sql-explore.md, Questions, Chapter 6 (query 6.3)

## What to do

How much revenue and how many units did each category sell in 2025?

KPI rules from `brief.md`:

- **Revenue:** "`quantity` × `unit_price` from order_items, for every order that is not cancelled (delivered and shipped). Includes VAT. Returns are not subtracted."
- **Units sold:** "The sum of `quantity`, for the same orders as revenue."

Add these notes to the result:

- "The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low."
- The wholesale order O02396 (148,400.00) is 30.7% of Toys. Without it, Toys falls just below Beauty.
- The 15 free units are counted as units sold (the brief counts every unit).
- 18 live orders have no items. Show their total, 36,519.00, as a separate line. It belongs to no category and is not added to revenue, because revenue comes from the items.

## How to check

- [x] Total revenue is 5,928,350.25
- [x] Electronics 3,666,585.50, Home 865,635.00, Clothing 575,822.75, Toys 483,209.50, Beauty 337,097.50
- [x] Second way, from the raw total: 7,013,455.50 - 132,035.25 (copies) - 667,320.00 (999) - 285,750.00 (test) = 5,928,350.25
- [x] Units by category add up to the units counted without the product join

## Result

Done. Total revenue was 5,928,350.25, from 6,234 units.

| Category | Revenue | Units |
|---|---|---|
| Electronics | 3,666,585.50 | 1,285 |
| Home | 865,635.00 | 1,218 |
| Clothing | 575,822.75 | 1,197 |
| Toys | 483,209.50 | 1,370 |
| Beauty | 337,097.50 | 1,164 |
| All | 5,928,350.25 | 6,234 |

Notes:
- The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low.
- The wholesale order O02396 (148,400.00) is 30.7% of Toys. Without it, Toys (334,809.50) falls just below Beauty (337,097.50).
- The 15 free units are counted as units sold.
- 18 live orders have no items. Their total, 36,519.00, is shown separately, belongs to no category and is not in revenue.

Checks:
- Second way from the raw total: 7,013,455.50 - 132,035.25 (copies) - 667,320.00 (999) - 285,750.00 (test) = 5,928,350.25 (`sql/01-explore.sql`, queries 1.2, 1.5, 6.3).
- The corrected order totals of live orders with items also give 5,928,350.25.
- Units by category add up to 6,234, the count without the product join.
- Code: `sql/03-answers.sql`, chapter Q3.
