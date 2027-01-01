# 04. Q2: check the interval by resampling whole customers

- **Status:** Done
- **Type:** Question
- **Question:** Q2
- **Tables or files:** reads `data/analysis/order_flags.csv`; adds to `notebooks/02-late-orders-and-returns.ipynb`
- **Depends on:** 02
- **Source:** reports/python-gaps.md, Q2, checks on the result

## What to do

Check the main result of ticket 02 with a cluster bootstrap: draw 624 people with replacement, take all their orders, and compute the late minus on-time return rate. Repeat 10,000 times with seed 2025. The 95% interval is the 2.5th to 97.5th percentile.

## How to check

- [x] Each draw picks 624 people (whole people, not single orders)
- [x] Both ends of the interval are within 1.5 percentage points of the ticket 02 interval
- [x] Both intervals give the same answer on whether zero is inside
- [x] A second run gives the same interval

## Result

The bootstrap agrees with ticket 02: **10.06 to 18.28 points**, against 10.02 to 18.09. The ends are 0.04 and 0.19 points apart (limit 1.5). Neither interval includes zero.

10,000 draws of 624 whole people, seed 2025. The same interval came out of a second draw inside the notebook and of a second full run.

Code: `notebooks/02-late-orders-and-returns.ipynb`, "Check: resample whole customers (cluster bootstrap)".
