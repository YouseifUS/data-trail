# Python gaps: Shop orders 2025

- **Data checked:** `data/clean/`
- **SQL report:** `reports/sql-report.md`
- **Checked on:** 2027-01-01

## In short

Only Q2 needs Python: a test of the gap in return rates that allows for customers with many orders. The data is enough for it. Q6 stays `Data Missing` until there are product costs.

## Questions

| No. | Status | Method or reason | Conditions met? |
|---|---|---|---|
| Q2 | Needs Python | Difference in return rates (late minus on-time), with a 95% interval and p-value that are clustered by customer | Yes |
| Q6 | Data Missing | No file has product costs | N/A |

Q1, Q3, Q4 and Q5 are `Answered` in `brief.md`.

### Q2. Do late orders have returned items more often than on-time orders, and is the difference bigger than chance would explain?

- **Why still open:** SQL gave the two rates (23.8% of late orders have a return, 9.8% of on-time orders) but did not test the gap.
- **Analysis needed:** the difference between the two return rates, its uncertainty, and whether a gap this large could easily appear by chance.
- **Simplest method:** the difference in proportions, with a standard error clustered by person (`person_id`, or `customer_id` for customers who are not in the customer file). In practice this is a linear regression of "order has a return" on "order is late", with cluster-robust errors. A plain two-proportion or chi-square test is simpler, but it assumes that all orders are independent, and they are not: most orders come from people with more than one order.
- **Settings, fixed before testing:** two-sided, 95% interval. "Bigger than chance" means that the interval does not include zero.
- **Checks on the result:**
  - Resample whole customers (cluster bootstrap) to see that the interval is about the same.
  - Repeat without the 20 customers with the most orders.
  - Repeat without the returns with the reason "arrived late" (see "Decisions for you").
- **Conditions and data check:**

| Condition | What the data shows | Met? |
|---|---|---|
| Enough orders in both groups | 399 late and 1,804 on-time delivered orders with a usable date (2,203 in total) | Yes |
| Enough orders with and without a return | Late: 95 with, 304 without. On time: 176 with, 1,628 without | Yes |
| Independent orders | No. 358 of 624 people have more than one order, and they placed 1,937 of the 2,203 orders. 177 people have both late and on-time orders. The method allows for this | Yes, with clustering |
| Enough customers, none dominating | 624 people. The largest has 58 orders (2.6%). The 20 largest have 585 (26.6%), so the check without them is needed | Yes |
| Returns had time to arrive | Returns come 1 to 14 days after delivery. The last delivery is 2025-12-31 and the last return is 2026-01-12. The export date of the returns file is not known | Yes, as far as the data shows |
| Returns link to orders | All 296 returned items link to a delivered order. 3 are on orders with an unusable delivery date, so they are in neither group | Yes |
| Groups similar in size of order | 2.01 product lines per late order, 1.94 per on-time order | Yes |

  Small points: 18 of the 2,203 orders have no items (4 late, 14 on time), so they can never show a return. They stay in, as the return rate in `brief.md` counts all delivered orders with a usable date. The 4 possible double entries also stay. The orders from 11 to 24 August 2025 are missing, so the test covers only the orders in the export.

- **Expected result:** a small table with orders, orders with a return and return rate for each group, then the difference in percentage points with its 95% interval and p-value. The same line for each check.
- **What it cannot prove:** that lateness causes returns. Something else could raise both, such as the city, the product or the time of year. It covers 2025 and the current delivery company only.

### Q6. Which categories are the most profitable?

- **Status:** `Data Missing`. Python cannot fill this gap.
- **Data needed:** the purchase cost of each of the 40 products, ideally the cost paid in 2025, from the owners or their supplier invoices.
- **When the costs arrive:** this is a sum by category, so use `/data-tickets sql`, not Python.

## Suggested extra questions (optional)

These are not in the plan unless you agree.

- **S1. Are the differences in late rate between cities bigger than chance?** This helps the most urgent decision, and the SQL report says it was not tested. Method: each known city against all the others, with intervals clustered by customer, adjusted for making six comparisons. Aswan has 114 usable orders from only 38 people, and Tanta 229 from 60, so their intervals will be wide and less reliable than the one for Q2.
- **S2. Does the Q2 gap remain between orders from the same city with a similar number of items?** This helps to see whether the link only reflects the mix of cities or order sizes. Method: the Q2 regression with city and number of product lines added. It still would not prove a cause.

## Looks wrong, but is valid

See `reports/sql-explore.md`.

## Packages needed

None of these is installed yet, and there is no `.venv/`.

- `pandas`: read the clean CSV files and build one row per order
- `statsmodels`: the regression with clustered errors (and the adjustment in S1, if approved)
- `numpy`: the resampling check

## Decisions made

- **2027-01-01: add both S1 and S2.**
- **2027-01-01: "arrived late" returns in Q2.** They stay in the main result, as `brief.md` defines the return rate. The result without them is shown beside it.

The SQL-stage decisions of 2027-01-01 still apply, including leaving orders with an unusable delivery date out of both Q2 groups.

## Decisions for you

- **Q6.** Suggestion: ask the owners for the product costs. A possible stand-in is a rough margin per category estimated by the owners. Its weakness: the ranking would then depend on their guess and would hide differences between products.
