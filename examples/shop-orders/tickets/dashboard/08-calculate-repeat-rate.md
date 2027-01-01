# 08. Calculate the repeat rate

- **Status:** Done
- **Type:** Build
- **Question:** Q5
- **Tables or files:** reads `data_customers`; adds to the `calc` sheet
- **Depends on:** 03
- **Source:** reports/dashboard-plan.md, "KPIs"

## What to do

Add live formulas, with cached values: customers, customers who came back, and repeat rate.

KPI rules (`brief.md`):

- **Came back:** A customer with two or more orders in 2025 that are not cancelled, even on the same day.
- **Repeat rate:** Customers who came back, divided by customers with at least one order that is not cancelled.

A customer is a person (two ids of one person count once), as in `reports/sql-report.md`.

## How to check

- [x] 628 customers, 365 came back, repeat rate 58.1%.
- [x] All three are formulas that refer to `data_customers`.

## Result

Done. Repeat rate formulas are on `calc`.

628 customers, 365 came back, 58.1%.

Code: `dashboard/build_dashboard.py`, section "Ticket 08". Checks: `dashboard/check_dashboard.py`, lines marked [08].
