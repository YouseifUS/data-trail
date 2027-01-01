# 15. Write the dashboard instructions

- **Status:** Done
- **Type:** Build
- **Question:** All
- **Tables or files:** creates `dashboard/README.md`
- **Depends on:** 09, 10, 11, 12, 13
- **Source:** reports/dashboard-plan.md, "Manual steps and user checks"

## What to do

Write `dashboard/README.md` for someone who has never seen the project:

1. Open `shop_orders_2025.xlsx` in Excel for Mac.
2. The data is inside the file and is not refreshed. Say how to create the file again with the build script, and what to change if the folder moves.
3. Steps to finish by hand (none are expected).
4. Numbers to expect: Aswan late rate 39.5%, revenue 5,928,350.25, repeat rate 58.1%.
5. The user checks: no repair message and opens on Delivery; formulas show numbers; no overlapping labels or charts; each category choice changes the cards, line and highlight, and All brings the totals back; Aswan 39.5%, Tanta 24.9%, revenue 5,928,350.25, units 6,234, repeat rate 58.1%.

## How to check

- [x] All five parts are in the file.
- [x] Every file name and command in it exists, and the numbers equal the workbook's cached values.

## Result

Done. `dashboard/README.md` has the five parts; `dashboard/requirements.txt` lists the three libraries.

The numbers in it equal the workbook's values. The build and check commands were run. The two setup commands were tried on a throwaway folder (they installed without errors), but the scripts were not run from that folder.

`xlsxwriter` 3.3.8 and `openpyxl` 3.1.5 were added to the project's `.venv` for this stage.
