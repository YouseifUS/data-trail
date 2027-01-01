# 16. Say that Toys has the fewest units without the wholesale order

- **Status:** Done
- **Type:** Fix
- **Severity:** Medium
- **Question:** Q3
- **Tables or files:** changes `dashboard/build_dashboard.py` (`NOTE_WHOLESALE_UNITS`), `dashboard/check_dashboard.py` (the same note text) and `dashboard/shop_orders_2025.xlsx`
- **Depends on:** 11
- **Source:** reports/dashboard-review.md, problem 16

## What to do

The chart "Units sold by category" shows Toys on top with 1,370 units. 400 of them are one wholesale order (O02396). Without it Toys has 970, the fewest of all five categories (Beauty, the next lowest, has 1,164). So the chart's order turns around, from first to last.

The note beside the chart only says "Toys includes 400 units from one wholesale order." It does not say that the ranking depends on it. `reports/sql-report.md` (Q3) warns "do not read Toys as your most popular category", and `brief.md` asks for a note that shows the order's effect on its categories. The revenue note does this ("just below Beauty"). Ticket 11's result raised the same point, and it was not decided.

Change the note to: "Toys includes 400 units from one wholesale order. Without it, Toys has 970, the fewest of the five categories." Keep the order in the totals and in the chart. If the longer text does not fit in `J27:J29`, make the merged cell taller.

If the owners want the short note as the plan has it, this problem can be accepted instead.

## How to check

- [x] `Sales!J27` says that without the wholesale order Toys has 970 units, the fewest of the five categories.
- [x] 970 equals the sum of `quantity` in `data_sales` for Toys rows with `is_wholesale` = false, and is lower than each of the other four categories.
- [x] The chart still shows Toys at 1,370 and the card total is still 6,234.

## Result

Done. The units note now reads: "Toys includes 400 units from one wholesale order. Without it, Toys has 970, the fewest of the five categories." The order stays in the chart and totals.

Tested first: without the order Toys has 970 units; Beauty, the next lowest, has 1,164. The chart still shows Toys at 1,370 and the card total is 6,234. The merged cell is now `J27:J30` (was `J27:J29`). All 83 checks passed; layout not seen, Excel was not opened.

Code: `dashboard/build_dashboard.py`, `NOTE_WHOLESALE_UNITS` and section "Ticket 11". Checks: `dashboard/check_dashboard.py`, section "Ticket 16".
