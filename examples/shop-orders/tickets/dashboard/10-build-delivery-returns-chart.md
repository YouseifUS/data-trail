# 10. Show the return rates on the Delivery page

- **Status:** Done
- **Type:** Build
- **Question:** Q2
- **Tables or files:** reads the `calc` sheet; changes the `Delivery` sheet
- **Depends on:** 05
- **Source:** reports/dashboard-plan.md, "Page 1: Delivery"

## What to do

Add a bar chart with two bars, "Late" (orange `#D55E00`) and "On time" (grey `#8C8C8C`), axis from zero. Data labels: "23.8% (95 of 399)" and "9.8% (176 of 1,804)".

Title: "Late orders had returns more often (23.8% against 9.8%)"

Place it below the city table or to its right, not over other content.

Note beside it: "The gap (14.05 points, likely range 10.02 to 18.09) is bigger than chance. It is a link, not proof that lateness causes returns. Without 'arrived late' returns: 18.8% against 7.8%."

## How to check

- [x] The chart has two points that refer to `calc`: 23.8% and 9.8%.
- [x] Bar colours, axis labels, data labels, axis minimum 0, title and note are as above.

## Result

Done. Two-bar chart below the city table, note beside it.

23.8% (95 of 399) in orange, 9.8% (176 of 1,804) in grey. The value axis runs from 0 to a fixed 35%, to leave room for the labels (my choice; the ticket only asks for a zero start).

Code: `dashboard/build_dashboard.py`, section "Ticket 10". Checks: `dashboard/check_dashboard.py`, lines marked [10].
