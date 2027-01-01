# 18. Say what Aswan's gap is measured against

- **Status:** Done
- **Type:** Fix
- **Severity:** Low
- **Question:** Q1
- **Tables or files:** changes `dashboard/build_dashboard.py` (`NOTE_CITY`), `dashboard/check_dashboard.py` (the same note text) and `dashboard/shop_orders_2025.xlsx`
- **Depends on:** 09
- **Source:** reports/dashboard-review.md, problem 18

## What to do

The city note says "the size of its gap is uncertain (9 to 36 points)" but does not say which gap. The chart title beside it gives "All orders: 18.1%", so a reader would take 39.5 minus 18.1 = 21.4 points. The range is for Aswan against all *other* orders: 39.5% against 16.9%, a gap of 22.5 points (`reports/python-report.md`, Q1).

Change the sentence to name both rates, for example: "Aswan has only 38 customers, so the size of its gap to all other orders (39.5% against 16.9%) is uncertain (9 to 36 points)."

Ticket 17 changes the same note, so the two can be done together.

## How to check

- [x] The note in `Delivery!I4` says the gap is against all other orders, with 16.9%.
- [x] 16.9% equals late orders ÷ usable orders for all rows of `data_delivery` that are not Aswan (354 of 2,089).
- [x] The text still fits in its merged cell, or the cell was made taller.

## Result

Done. The Aswan sentence now reads: "Aswan has only 38 customers, so the size of its gap to all other orders (39.5% against 16.9%) is uncertain (9 to 36 points)."

Tested first: all other orders are 354 late of 2,089 = 16.9%; Aswan is 45 of 114 = 39.5%; the gap is 22.5 points. Changed together with ticket 17; the merged cell is `I4:I15`. All 83 checks passed; layout not seen, Excel was not opened.

Code: `dashboard/build_dashboard.py`, `NOTE_CITY` and section "Ticket 09". Checks: `dashboard/check_dashboard.py`, section "Ticket 18".
