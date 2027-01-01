# 13. Show the repeat rate on the Customers page

- **Status:** Done
- **Type:** Build
- **Question:** Q5
- **Tables or files:** reads the `calc` sheet; changes the `Customers` sheet
- **Depends on:** 08
- **Source:** reports/dashboard-plan.md, "Page 3: Customers"

## What to do

Add one number card titled "58.1% of customers came back in 2025", showing the repeat rate with "365 of 628 customers" under it. The rate and the counts refer to `calc`.

Note beside it: "Two or more orders in 2025, even on the same day. Orders from 11 to 24 August are missing. The data cannot tell who was a first-time customer."

## How to check

- [x] The card shows 58.1% and "365 of 628 customers" from formulas.
- [x] The title and note are as above.

## Result

Done. Number card and note on Customers.

58.1% and "365 of 628 customers", both from formulas.

Code: `dashboard/build_dashboard.py`, section "Ticket 13". Checks: `dashboard/check_dashboard.py`, lines marked [13].

Later change: ticket 19 reworded the note. Checks for this ticket were run again and passed. The card is unchanged.
