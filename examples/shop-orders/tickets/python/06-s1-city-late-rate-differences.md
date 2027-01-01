# 06. S1: are the differences in late rate between cities bigger than chance?

- **Status:** Done
- **Type:** Question
- **Question:** Q1 (extra question S1, added by your decision of 2027-01-01)
- **Tables or files:** reads `data/analysis/order_flags.csv`; creates `notebooks/06-late-rate-differences-between-cities.ipynb`
- **Depends on:** 01
- **Source:** reports/python-gaps.md, S1

## What to do

Compare each of the six known cities with all other orders (the other cities and "unknown city").

KPI rules from `brief.md`:

- **Late order:** "A delivered order whose `delivery_date` is at least one day after its `promised_date`."
- **Late rate:** "Late orders divided by all orders with status `delivered` that have a usable delivery date. Cancelled and shipped orders are excluded. Delivered orders with an unusable delivery date are left out, and their number is reported." (33 are left out.)

Method: linear regression of `is_late` on "order is from this city", with standard errors clustered by `person`. Adjust for six comparisons (Bonferroni): 99.17% intervals, and p-values times 6 (at most 1). "Bigger than chance" means the adjusted interval does not include zero.

Show per city: orders, people, late orders, late rate, rate of the others, difference, adjusted interval, adjusted p-value.

Say in the notebook:

- Aswan has only 38 people and Tanta 60, so their intervals are wide and less reliable than the one for Q2.
- A higher rate in a city does not show that the delivery company is the reason.
- The orders from 11 to 24 August 2025 are missing.

## How to check

- [x] The counts match the table below (the SQL report's delivered orders minus unusable dates)

| City | Orders | People | Late | Late rate | Others | Difference (points) |
|---|---|---|---|---|---|---|
| Aswan | 114 | 38 | 45 | 39.5% | 16.9% | 22.5 |
| Tanta | 229 | 60 | 57 | 24.9% | 17.3% | 7.6 |
| Alexandria | 413 | 114 | 77 | 18.6% | 18.0% | 0.7 |
| Mansoura | 359 | 86 | 58 | 16.2% | 18.5% | -2.3 |
| Giza | 405 | 104 | 64 | 15.8% | 18.6% | -2.8 |
| Cairo | 660 | 205 | 94 | 14.2% | 19.8% | -5.5 |

- [x] Six cities plus 23 "unknown city" orders give 2,203 orders and 399 late (4 late in "unknown city")
- [x] Each regression coefficient equals the city's rate minus the others' rate
- [x] For every city, "interval excludes zero" and "adjusted p below 0.05" agree

## Result

**Aswan's higher late rate and Cairo's lower one are bigger than chance. Tanta's higher rate is not shown to be.**

| City | Orders | People | Late | Late rate | Others | Difference (points) | Adjusted interval | Adjusted p | Bigger than chance |
|---|---|---|---|---|---|---|---|---|---|
| Aswan | 114 | 38 | 45 | 39.5% | 16.9% | 22.5 | 9.0 to 36.0 | 0.00007 | Yes |
| Tanta | 229 | 60 | 57 | 24.9% | 17.3% | 7.6 | -1.1 to 16.2 | 0.12 | No |
| Alexandria | 413 | 114 | 77 | 18.6% | 18.0% | 0.7 | -5.2 to 6.5 | 1 | No |
| Mansoura | 359 | 86 | 58 | 16.2% | 18.5% | -2.3 | -8.2 to 3.5 | 1 | No |
| Giza | 405 | 104 | 64 | 15.8% | 18.6% | -2.8 | -8.3 to 2.6 | 1 | No |
| Cairo | 660 | 205 | 94 | 14.2% | 19.8% | -5.5 | -10.0 to -1.1 | 0.0065 | Yes |

With 23 "unknown city" orders (4 late): 2,203 orders, 399 late.

- "Not shown" for Tanta does not mean Tanta is the same as the others.
- Aswan (38 people) and Tanta (60) have wide intervals that are less reliable than the one for Q2.
- A higher rate does not show that the delivery company is the reason. The 11 to 24 August orders are missing.
- Alternative, not run: "the others" includes Aswan, which raises the rate Tanta is compared with. Comparing Tanta with the cities other than Aswan is a different question. Choosing it now, after seeing this result, would make its p-value less trustworthy.

Code: `notebooks/06-late-rate-differences-between-cities.ipynb`, "Method" (table) and "Checks".
