# 17. Say which way Tanta's large customers change its result

- **Status:** Done
- **Type:** Fix
- **Severity:** Low
- **Question:** Q1
- **Tables or files:** changes `dashboard/build_dashboard.py` (`NOTE_CITY`), `dashboard/check_dashboard.py` (the same note text) and `dashboard/shop_orders_2025.xlsx`
- **Depends on:** 09
- **Source:** reports/dashboard-review.md, problem 17

## What to do

The city note says "Tanta depends on a few large customers: check it further before you commit." An owner can read this as "a few large customers make Tanta look late". It is the other way round: 3 of the 20 customers with the most orders have 99 of Tanta's 229 orders, with a late rate of 17.2%. The other 130 orders have a late rate of 30.8% (`reports/python-report.md`, Q1).

Replace that sentence so it gives the direction, for example: "Tanta's result depends on a few large customers, who were late less often: without the 20 largest customers its late rate is 30.8%. Check it further before you commit."

## How to check

- [x] The note in `Delivery!I4` says that the large customers lower Tanta's late rate, or that it is higher without them.
- [x] Any number in the new sentence matches `reports/python-report.md` (30.8% without the 20 largest customers).
- [x] The text still fits in its merged cell, or the cell was made taller.

## Result

Done. The Tanta sentence in the city note now reads: "Tanta's result depends on a few large customers, whose orders were late less often: without the 20 customers with the most orders, its late rate is 30.8%. Check it further before you commit." I wrote "with the most orders" rather than the ticket's example "largest", which could be read as most money spent.

Tested first: 3 of the 20 are in Tanta, with 99 of its 229 orders, 17 late (17.2%). The other 130 orders: 40 late (30.8%), as in `reports/python-report.md`, Q1. Each of the three is below 30.8%. The city note is now in `I4:I15` (was `I4:I12`), and the date note moved to `I17:I20`. All 83 checks passed; layout not seen, Excel was not opened.

Something to consider (not done): the Python report says this check was chosen after seeing the first result, so it does not replace it. The note does not say that, and an owner could take 30.8% as Tanta's real rate. It could add: "This is a side check; Tanta's rate is 24.9%."

Code: `dashboard/build_dashboard.py`, `NOTE_CITY` and section "Ticket 09". Checks: `dashboard/check_dashboard.py`, section "Ticket 17".
