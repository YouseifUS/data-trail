# 11. Show sales by category on the Sales page

- **Status:** Done
- **Type:** Build
- **Question:** Q3
- **Tables or files:** reads the `calc` sheet; changes the `Sales` sheet
- **Depends on:** 06
- **Source:** reports/dashboard-plan.md, "Page 2: Sales" and "Visible notes and limits"

## What to do

- Two number cards for the chosen category: "Revenue (EGP, with VAT)" and "Units sold".
- Bar chart "Electronics brings in most of the revenue": revenue by category, sorted from largest.
- Bar chart "Units sold by category": sorted from largest.
- Both charts always show all five categories, with axes from zero and data labels. Bars are light blue `#9DC3E6`. The chosen category is dark blue `#003A5D` and has "▶" in its label. Both follow the dropdown through formulas.

Notes in cells beside the visuals:

- Cards: "Orders from 11 to 24 August 2025 are missing, so August and the yearly totals are too low."
- Revenue chart: "Revenue is not profit. Returns are not subtracted."
- Revenue chart: "One wholesale order (148,400.00) is in November and Toys. Without it, November is 434,780.50 (March is then the highest month) and Toys is 334,809.50, just below Beauty."
- Units chart: "Toys includes 400 units from one wholesale order."
- Bottom of the page: "Not included: 18 orders with no items (36,519.00) and 25 items with no order (18,815.00)."

## How to check

- [x] The cards refer to the "chosen" cells: 5,928,350.25 and 6,234 with All.
- [x] Revenue order: Electronics, Home, Clothing, Toys, Beauty. Units order: Toys, Electronics, Home, Clothing, Beauty.
- [x] Label and highlight cells are formulas that refer to the dropdown cell.
- [x] The build script recalculates the note amounts from `data/clean/` and gets 18 orders / 36,519.00 and 25 items / 18,815.00.
- [x] All five notes are present as written.

## Result

Done. Two cards, two sorted bar charts with the highlight, and the five notes. Each chart uses two series (chosen and other), because a bar's colour cannot follow a cell.

Revenue order: Electronics, Home, Clothing, Toys, Beauty. Units order: Toys, Electronics, Home, Clothing, Beauty. Left out: 18 orders / 36,519.00 and 25 items / 18,815.00.

Something to consider (not done): Toys leads the units chart only because of the wholesale order. Without its 400 units Toys has 970, the fewest of all five. The note says the 400 are included but not that Toys would then be last. It could read: "Toys includes 400 units from one wholesale order. Without them it has 970, the fewest."

Code: `dashboard/build_dashboard.py`, section "Ticket 11". Checks: `dashboard/check_dashboard.py`, lines marked [11].

Later change: ticket 16 extended the units note (now in `J27:J30`). This settles the point raised above. Checks for this ticket were run again and passed. No chart or card number changed.
