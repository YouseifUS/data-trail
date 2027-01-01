# 08. S1: show that Tanta's result depends on a few large customers

- **Status:** Done
- **Type:** Fix
- **Severity:** Medium
- **Question:** Q1 (extra question S1)
- **Tables or files:** reads `data/analysis/order_flags.csv`; adds to `notebooks/06-late-rate-differences-between-cities.ipynb`
- **Depends on:** 06
- **Source:** reports/python-review.md, problem 08

## What to do

Ticket 06 says that Tanta's higher late rate is not shown to be bigger than chance, and gives only its 60 people and wide interval as the reason for caution. The result also turns on very few customers. With ticket 06's own method (clustered by person, 99.17% intervals):

- All orders: difference 7.6 points, -1.1 to 16.2. Includes zero.
- Without one customer, `C0190` (40 of Tanta's 229 orders, 6 late): 9.7 points, 0.4 to 19.0. Excludes zero.
- Without the 20 people with the most orders: 14.2 points, 3.0 to 25.4. Excludes zero.

The owners could read "not shown" as a reason to leave Tanta out of the delivery company review.

Add the comparison without the 20 people with the most orders (same rule as ticket 05: most orders first, then `person` A to Z), for all six cities, beside the main table. Keep the main result as it is: its method was fixed before testing, and the new line was chosen after seeing the result, so it is a check and not a new answer. Say in the notebook and in this ticket's result that Tanta's result is uncertain: the data neither shows nor rules out that its rate is higher than chance would explain.

## How to check

- [x] 585 orders are removed; 1,618 orders from 604 people remain
- [x] The values without the top 20 people match this table (points, 99.17% intervals)

| City | Orders | Late | Late rate | Others | Difference | Interval | Bigger than chance |
|---|---|---|---|---|---|---|---|
| Aswan | 93 | 33 | 35.5% | 16.7% | 18.8 | 6.0 to 31.7 | Yes |
| Tanta | 130 | 40 | 30.8% | 16.6% | 14.2 | 3.0 to 25.4 | Yes |
| Alexandria | 329 | 63 | 19.1% | 17.4% | 1.8 | -5.2 to 8.7 | No |
| Mansoura | 248 | 36 | 14.5% | 18.3% | -3.8 | -11.2 to 3.6 | No |
| Giza | 254 | 36 | 14.2% | 18.4% | -4.2 | -10.5 to 2.1 | No |
| Cairo | 541 | 75 | 13.9% | 19.7% | -5.8 | -11.1 to -0.6 | Yes |

- [x] The main table is unchanged from ticket 06 (Tanta 7.6, -1.1 to 16.2)
- [x] The notebook's "What it means" says that Tanta's result changes without the largest customers

## Result

**Tanta's result is uncertain: the data neither shows nor rules out that its rate is higher than chance would explain.** The main result is unchanged (7.6 points, -1.1 to 16.2). Without the 20 people with the most orders it is 14.2 points (3.0 to 25.4), which excludes zero. Do not read "not shown" as a reason to leave Tanta out of the delivery company review.

| City | Main: difference, interval | Without top 20: difference, interval | Bigger than chance (main / check) |
|---|---|---|---|
| Aswan | 22.5 (9.0 to 36.0) | 18.8 (6.0 to 31.7) | Yes / Yes |
| Tanta | 7.6 (-1.1 to 16.2) | 14.2 (3.0 to 25.4) | **No / Yes** |
| Alexandria | 0.7 (-5.2 to 6.5) | 1.8 (-5.2 to 8.7) | No / No |
| Mansoura | -2.3 (-8.2 to 3.5) | -3.8 (-11.2 to 3.6) | No / No |
| Giza | -2.8 (-8.3 to 2.6) | -4.2 (-10.5 to 2.1) | No / No |
| Cairo | -5.5 (-10.0 to -1.1) | -5.8 (-11.1 to -0.6) | Yes / Yes |

- Differences are in percentage points, with 99.17% intervals. 585 orders removed; 1,618 orders from 604 people remain.
- Why Tanta moves: 3 of the 20 people are in Tanta, with 99 of its 229 orders, 17 of them late (17.2%). The other 130 orders have a late rate of 30.8%.
- The check was chosen after seeing the main result, so it is not a new answer.
- The one-customer figure in "What to do" was checked too, but is not in the notebook: without `C0190` the difference is 9.7 points, 0.4 to 18.9 (the ticket says 19.0). The conclusion is the same.
- All four Python notebooks ran from start to end, and the data files are unchanged.

Code: `notebooks/06-late-rate-differences-between-cities.ipynb`, "Check: without the 20 people with the most orders" and "What it means". The main calculation is now a function used by both tables; its output is identical to before.
