# 02. Q2: test the gap in return rates between late and on-time orders

- **Status:** Done
- **Type:** Question
- **Question:** Q2
- **Tables or files:** reads `data/analysis/order_flags.csv`; creates `notebooks/02-late-orders-and-returns.ipynb`
- **Depends on:** 01
- **Source:** reports/python-gaps.md, Q2

## What to do

Do late orders have returned items more often than on-time orders, and is the difference bigger than chance would explain?

KPI rules from `brief.md`:

- **Late order:** "A delivered order whose `delivery_date` is at least one day after its `promised_date`."
- **Return rate:** "Delivered orders with at least one returned item, for any reason, divided by all delivered orders. Compared between late and on-time orders; orders with an unusable delivery date are in neither group."

This is the **main result**. It counts all return reasons, including "arrived late" (your decision of 2027-01-01).

Method: linear regression of `has_return` on `is_late`, with standard errors clustered by `person`. The coefficient is the late rate minus the on-time rate. A plain two-proportion or chi-square test is not enough, because many orders come from the same person.

Settings, fixed before testing: two-sided, 95% interval. "Bigger than chance" means the interval does not include zero.

Show for each group: orders, orders with a return, return rate. Then the difference in percentage points, its 95% interval and its p-value.

Say in the notebook:

- The result shows a link, not that lateness causes returns. City, product or time of year could raise both.
- It covers only the orders in the export (11 to 24 August 2025 are missing) and the current delivery company.

## How to check

- [x] Late: 95 of 399 (23.8%). On time: 176 of 1,804 (9.8%). Same as `reports/sql-report.md`
- [x] The regression coefficient is 14.05 percentage points, the same as one rate minus the other
- [x] The model uses 2,203 orders in 624 clusters
- [x] The interval contains 14.05, and the "bigger than chance" answer agrees with whether it includes zero

## Result

**Yes: late orders have returns more often, and the gap is bigger than chance would explain.** This is a link, not proof that lateness causes returns.

| Group | Orders | With a return | Return rate |
|---|---|---|---|
| Late | 399 | 95 | 23.8% |
| On time | 1,804 | 176 | 9.8% |

Difference **14.05 points**, 95% interval 10.02 to 18.09, p = 1.9e-11. 2,203 orders in 624 clusters.

Limits: only the orders in the export (11 to 24 August 2025 are missing) and the current delivery company.

Code: `notebooks/02-late-orders-and-returns.ipynb`, "Result: main (all return reasons)".
