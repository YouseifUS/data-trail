# 05. Q2: repeat without the 20 customers with the most orders

- **Status:** Done
- **Type:** Question
- **Question:** Q2
- **Tables or files:** reads `data/analysis/order_flags.csv`; adds to `notebooks/02-late-orders-and-returns.ipynb`
- **Depends on:** 02
- **Source:** reports/python-gaps.md, Q2, checks on the result

## What to do

Check that a few large customers do not drive the result. Count the rows per `person` in the table, remove the 20 people with the most orders, and repeat ticket 02 (all return reasons). Show it next to the main result.

Four people tie at 16 orders and only one of them fits in the 20. Sort by number of orders (most first), then by `person` (A to Z).

## How to check

- [x] 585 orders are removed; 1,618 orders from 604 people remain
- [x] Late: 73 of 287 (25.4%). On time: 137 of 1,331 (10.3%). Difference 15.14 points
- [x] The interval and p-value are shown beside the main result

## Result

The result does not come from a few large customers. 585 orders removed; 1,618 orders from 604 people remain.

| Line | Late | On time | Difference (points) | 95% interval | p-value |
|---|---|---|---|---|---|
| Main: all reasons | 95 of 399 (23.8%) | 176 of 1,804 (9.8%) | 14.05 | 10.02 to 18.09 | 1.9e-11 |
| Without top 20 people | 73 of 287 (25.4%) | 137 of 1,331 (10.3%) | 15.14 | 10.28 to 20.00 | 1.7e-09 |

Code: `notebooks/02-late-orders-and-returns.ipynb`, "Check: without the 20 people with the most orders".
