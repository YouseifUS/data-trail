# 01. Build one row per order for the tests

- **Status:** Done
- **Type:** Build
- **Question:** Q1, Q2
- **Tables or files:** reads `orders.csv`, `order_items.csv`, `customers.csv`, `returns.csv` in `data/clean/`; creates `notebooks/01-build-order-table.ipynb` and `data/analysis/order_flags.csv`
- **Depends on:** None
- **Source:** reports/python-gaps.md, Q2 (method and data check)

## What to do

Build one row for each order with status `delivered` and a usable (not empty) `delivery_date`. Do not clean the data again.

| Column | Content |
|---|---|
| `order_id`, `customer_id` | from the order |
| `person` | `person_id`, or `customer_id` if the customer is not in the customer file |
| `city` | the customer's city, or "unknown city" |
| `product_lines` | number of item rows of the order, 0 if none |
| `is_late` | `delivery_date` is at least one day after `promised_date` |
| `has_return` | at least one item of the order was returned, for any reason |
| `has_return_not_late_reason` | at least one item was returned for a reason other than "arrived late" |

Use left joins, so no order is lost. Keep the 18 orders without items and the 4 possible double entries.

## How to check

- [x] Before filtering: 2,236 delivered orders, 33 with an unusable date, as in `reports/sql-report.md`
- [x] 2,203 rows, each `order_id` once
- [x] `is_late`: 399 true, 1,804 false
- [x] `has_return`: 95 of the late orders, 176 of the on-time orders
- [x] `has_return_not_late_reason`: 75 late, 141 on time
- [x] 624 different `person` values
- [x] 18 orders with 0 product lines (4 late, 14 on time); 23 orders with "unknown city"

## Result

Built `data/analysis/order_flags.csv`: one row for each of the 2,203 delivered orders with a usable date. It holds ids only, no names or contact data.

- Before filtering: 2,236 delivered, 33 unusable dates, revenue 5,928,350.25, as in `reports/sql-report.md` (`notebooks/01-build-order-table.ipynb`, Step 2).
- `is_late` 399 true, 1,804 false; `has_return` 95 late, 176 on time; without "arrived late" 75 and 141; 624 persons; 18 orders with no product lines (4 late, 14 on time); 23 with unknown city (`notebooks/01-build-order-table.ipynb`, Step 4).

Packages are listed in `notebooks/requirements.txt`; they are installed in `.venv/`.
