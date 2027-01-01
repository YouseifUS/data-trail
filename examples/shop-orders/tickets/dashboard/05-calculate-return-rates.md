# 05. Calculate return rates of late and on-time orders

- **Status:** Done
- **Type:** Build
- **Question:** Q2
- **Tables or files:** reads `data_delivery`; adds to the `calc` sheet
- **Depends on:** 01
- **Source:** reports/dashboard-plan.md, "KPIs" and "Visible notes and limits"

## What to do

Add live formulas, with cached values, for late and on-time orders: orders, orders with a return, and return rate. Do the same a second time without "arrived late" returns (`has_return_not_late_reason`), for the note under the chart.

KPI rule (`brief.md`): **Return rate:** Delivered orders with at least one returned item, for any reason, divided by all delivered orders. Compared between late and on-time orders; orders with an unusable delivery date are in neither group.

The test itself is not repeated in Excel. The gap's likely range (10.02 to 18.09) comes from `reports/python-report.md`.

## How to check

- [x] Late: 95 of 399 = 23.8%. On time: 176 of 1,804 = 9.8%.
- [x] Without "arrived late": 75 of 399 = 18.8%, and 141 of 1,804 = 7.8%.
- [x] Late rate minus on-time rate is 14.05 points, as in the Python report.

## Result

Done. Return rates are formulas on `calc`.

Late 95 of 399 = 23.8%; on time 176 of 1,804 = 9.8%; gap 14.05 points. Without "arrived late": 75 of 399 = 18.8% and 141 of 1,804 = 7.8%. The test and the likely range (10.02 to 18.09) were not recalculated; they come from `reports/python-report.md`.

Code: `dashboard/build_dashboard.py`, section "Ticket 05". Checks: `dashboard/check_dashboard.py`, lines marked [05].
