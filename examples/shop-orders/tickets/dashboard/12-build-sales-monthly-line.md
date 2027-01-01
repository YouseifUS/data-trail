# 12. Show revenue by month on the Sales page

- **Status:** Done
- **Type:** Build
- **Question:** Q4
- **Tables or files:** reads the `calc` sheet; changes the `Sales` sheet
- **Depends on:** 07
- **Source:** reports/dashboard-plan.md, "Page 2: Sales"

## What to do

Add a line chart of the 12 months that follows the dropdown: dark blue `#003A5D`, axis from zero, months Jan to Dec with "Aug*".

Use a cell above the chart as its heading, with a formula: "Revenue by month: <chosen category>".

Notes beside it:

- "Orders from 11 to 24 August 2025 are missing, so August and the yearly totals are too low."
- "One wholesale order (148,400.00) is in November and Toys. Without it, November is 434,780.50 (March is then the highest month) and Toys is 334,809.50, just below Beauty."

## How to check

- [x] The chart values refer to the dropdown column on `calc`: 12 points, Jan 535,136.25 and Nov 583,180.50 with All.
- [x] The August label is "Aug*" and the axis minimum is 0.
- [x] The heading is a formula that refers to the dropdown cell.
- [x] Both notes are present.

## Result

Done. Line chart with a formula heading and both notes.

12 points from the dropdown column (All: Jan 535,136.25, Nov 583,180.50), "Aug*", axis from 0, `#003A5D`.

Code: `dashboard/build_dashboard.py`, section "Ticket 12". Checks: `dashboard/check_dashboard.py`, lines marked [12].
