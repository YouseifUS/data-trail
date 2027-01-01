# 06. Add the category dropdown and calculate sales by category

- **Status:** Done
- **Type:** Build
- **Question:** Q3
- **Tables or files:** reads `data_sales`; adds a dropdown cell on `Sales` and formulas on the `calc` sheet
- **Depends on:** 02
- **Source:** reports/dashboard-plan.md, "Page 2: Sales"

## What to do

Add one dropdown cell "Category" on `Sales` with All, Electronics, Home, Clothing, Toys, Beauty (default All).

Add live formulas, with cached values: revenue and units for each of the five categories; revenue and units for the chosen category; Toys revenue without the wholesale order.

KPI rules (`brief.md`):

- **Revenue:** `quantity` × `unit_price` from order_items, for every order that is not cancelled (delivered and shipped). Includes VAT. Returns are not subtracted.
- **Units sold:** The sum of `quantity`, for the same orders as revenue.

The wholesale order is a real sale and stays in all results.

## How to check

- [x] With All: revenue 5,928,350.25 and units 6,234.
- [x] The five categories match the values in `reports/sql-report.md`, Q3.
- [x] Toys without wholesale is 334,809.50.
- [x] The dropdown has exactly the six choices, and the two "chosen" formulas refer to its cell.
- [x] Recalculated in Python for Toys: 483,209.50 and 1,370. That Excel shows these after choosing Toys is a check for the user.

## Result

Done. Dropdown in `Sales!B4` (default All), with the formulas on `calc`. If the cell is emptied, the formulas treat it as All.

All: 5,928,350.25 and 6,234. Toys: 483,209.50 and 1,370. Toys without wholesale: 334,809.50. The formulas were worked out for all six choices by the check script, not by Excel.

Code: `dashboard/build_dashboard.py`, section "Ticket 06". Checks: `dashboard/check_dashboard.py`, lines marked [06].
