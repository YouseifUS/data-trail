# 19. Say that cancelled orders do not count for "came back"

- **Status:** Done
- **Type:** Fix
- **Severity:** Low
- **Question:** Q5
- **Tables or files:** changes `dashboard/build_dashboard.py` (`NOTE_CUSTOMERS`), `dashboard/check_dashboard.py` (the same note text) and `dashboard/shop_orders_2025.xlsx`
- **Depends on:** 13
- **Source:** reports/dashboard-review.md, problem 19

## What to do

The note on Customers says "Two or more orders in 2025, even on the same day." `brief.md` defines "came back" as two or more orders that are **not cancelled**. With cancelled orders counted, the result would be 381 of 649 (58.7%), not 365 of 628 (58.1%).

Start the note with: "Two or more orders in 2025 that were not cancelled, even on the same day."

## How to check

- [x] The note in `Customers!F4` says that cancelled orders are not counted.
- [x] The card still shows 58.1% and "365 of 628 customers".

## Result

Done. The customer note now starts: "Two or more orders in 2025 that were not cancelled, even on the same day."

Tested first: with cancelled orders counted the result would be 381 of 649 (58.7%). The card still shows 58.1% and "365 of 628 customers". The note still fits `F4:F8` by estimate. All 83 checks passed; layout not seen, Excel was not opened.

Code: `dashboard/build_dashboard.py`, `NOTE_CUSTOMERS`. Checks: `dashboard/check_dashboard.py`, section "Ticket 19".
