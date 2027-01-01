# 07. S2: does the return gap remain within the same city and order size?

- **Status:** Done
- **Type:** Question
- **Question:** Q2 (extra question S2, added by your decision of 2027-01-01)
- **Tables or files:** reads `data/analysis/order_flags.csv`; creates `notebooks/07-return-gap-same-city-and-size.ipynb`
- **Depends on:** 01
- **Source:** reports/python-gaps.md, S2

## What to do

See whether the link between late orders and returns only reflects the mix of cities or order sizes.

KPI rules from `brief.md`:

- **Late order:** "A delivered order whose `delivery_date` is at least one day after its `promised_date`."
- **Return rate:** "Delivered orders with at least one returned item, for any reason, divided by all delivered orders. Compared between late and on-time orders; orders with an unusable delivery date are in neither group."

Method: linear regression of `has_return` on `is_late`, `city` and `product_lines`, both as categories (7 cities including "unknown city"; 0 to 4 lines). Standard errors clustered by `person`, two-sided 95% interval.

Show the difference with and without city and size: points, interval, p-value. Say that other things could still explain the link, so this does not prove a cause.

## How to check

- [x] The model uses all 2,203 orders
- [x] Without city and size, the difference is 14.05 points
- [x] Second way: take the late minus on-time gap inside each group of same city and same number of lines that has both kinds of order (30 groups, 398 of the 399 late orders). Their average, weighted by late orders, is within 2 points of the regression and has the same sign

## Result

The gap remains within the same city and order size, so the mix of cities or order sizes does not explain it.

| Line | Difference (points) | 95% interval | p-value |
|---|---|---|---|
| Without city and size | 14.05 | 10.02 to 18.09 | 1.9e-11 |
| Same city and number of product lines | 13.69 | 9.66 to 17.72 | 5.7e-11 |

All 2,203 orders used. Second way (30 groups, 398 of 399 late orders): 14.06 points, 0.38 from the regression, same sign.

Other things, such as product or time of year, could still explain the link. This does not prove a cause.

Code: `notebooks/07-return-gap-same-city-and-size.ipynb`, "Method" and "Check: a second way".
