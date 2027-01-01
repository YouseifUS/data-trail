# 07. Calculate revenue by month

- **Status:** Done
- **Type:** Build
- **Question:** Q4
- **Tables or files:** reads `data_sales` and the dropdown cell; adds to the `calc` sheet
- **Depends on:** 02, 06
- **Source:** reports/dashboard-plan.md, "Expected values: Revenue by month"

## What to do

Add a list of the 12 months and live formulas, with cached values: revenue per month in total and for each category, and one column that follows the dropdown (for the line chart). Also calculate November without the wholesale order.

KPI rules (`brief.md`): **Revenue:** `quantity` × `unit_price` from order_items, for every order that is not cancelled (delivered and shipped). Includes VAT. Returns are not subtracted. **Month:** The month of `order_date`.

August is incomplete (11 to 24 August are missing). Do not estimate the gap.

## How to check

- [x] All 12 totals and all category values match the table in `reports/sql-report.md`, Q4 (for example Jan 535,136.25, Aug 326,765.00, Nov 583,180.50, Dec 453,736.25).
- [x] The 12 totals add up to 5,928,350.25, and in each month the five categories add up to the total.
- [x] November without wholesale is 434,780.50.
- [x] The dropdown column refers to the dropdown cell, and with All it equals the totals.

## Result

Done. Monthly totals, category values and the dropdown column are on `calc`.

12 totals and 60 category values match; they add up to 5,928,350.25. November without wholesale: 434,780.50. August is shown as it is (incomplete, not estimated).

Code: `dashboard/build_dashboard.py`, section "Ticket 07". Checks: `dashboard/check_dashboard.py`, lines marked [07].
