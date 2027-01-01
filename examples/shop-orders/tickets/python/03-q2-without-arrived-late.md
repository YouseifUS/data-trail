# 03. Q2: show the result without "arrived late" returns beside it

- **Status:** Done
- **Type:** Question
- **Question:** Q2
- **Tables or files:** reads `data/analysis/order_flags.csv`; adds to `notebooks/02-late-orders-and-returns.ipynb`
- **Depends on:** 02
- **Source:** reports/python-gaps.md, Q2, checks on the result

## What to do

Repeat ticket 02 with `has_return_not_late_reason`: same method, settings and orders. Only the returns with the reason "arrived late" no longer count, in both groups. No order is removed, and an order that also has a return for another reason still counts.

Show it next to the main result, in the same table. By your decision of 2027-01-01, the main result keeps all reasons, as `brief.md` says ("for any reason"), and this line is only a check. Say in the notebook that "arrived late" returns in late orders are partly what is being tested.

## How to check

- [x] Late: 75 of 399 (18.8%). On time: 141 of 1,804 (7.8%). Difference 10.98 points
- [x] Both lines are in one table with their intervals and p-values, and the main line is unchanged from ticket 02
- [x] Note for checking: 35 on-time orders lose their return flag, not 41, because 6 of the 41 also have a return for another reason

## Result

Without "arrived late" returns the gap is smaller but still bigger than chance. The main result is unchanged.

| Line | Late | On time | Difference (points) | 95% interval | p-value |
|---|---|---|---|---|---|
| Main: all reasons | 95 of 399 (23.8%) | 176 of 1,804 (9.8%) | 14.05 | 10.02 to 18.09 | 1.9e-11 |
| Without "arrived late" | 75 of 399 (18.8%) | 141 of 1,804 (7.8%) | 10.98 | 7.10 to 14.87 | 4.2e-08 |

Confirmed: 41 on-time orders have an "arrived late" return, 6 of them also another reason, so 35 lose their flag.

Code: `notebooks/02-late-orders-and-returns.ipynb`, "Check: \"arrived late\" returns not counted".
