# 14. Check the finished workbook against the reports

- **Status:** Done
- **Type:** Build
- **Question:** All
- **Tables or files:** reads `dashboard/shop_orders_2025.xlsx`, `data/clean/`, `data/analysis/order_flags.csv`, `reports/sql-report.md`, `reports/python-report.md`
- **Depends on:** 09, 10, 11, 12, 13
- **Source:** reports/dashboard-plan.md, "KPIs"

## What to do

Check the finished file as a whole. Recalculate every KPI from the source files, not from the workbook's data sheets, and compare it with the workbook's cached values and with the reports. Run the script from the start first. Do not open Excel.

## How to check

- [x] Every KPI in the plan (late rate and days late by city, both return rates, revenue, units, monthly values, repeat rate) matches in all three places. Any difference blocks the ticket.
- [x] Every sheet, table, column and chart reference in the file exists, and no cell holds an error value.
- [x] No formula has a cached 0 or empty value where the recalculated value is not 0.
- [x] No text cell, chart cache or document property holds a customer id, order id, item id, person name, email, phone number or postal code.

## Result

Done. Built again from the start, then checked: 73 of 73 checks passed (all tickets).

Every KPI matches the source files, the workbook and the reports. All 234 formulas give their cached values, with no error value for any of the six dropdown choices. Five charts, all references exist. No ids, names, emails, phones or postal codes in the file's text. The check script caught five faults planted in copies of the workbook (wrong late count, wrong month column, cards ignoring the dropdown, chart upside down, a customer id in a note).

Schema validation: **not run** (no ECMA-376 schema version to report). .NET is on this Mac but the command was not approved, and LibreOffice is not installed. Checked instead: the ZIP archive is sound and openpyxl reads the file. Excel was not opened, so opening and layout are still unchecked.

Code: `dashboard/check_dashboard.py`. It works out the formulas with its own small evaluator, which is not Excel.

Later run, after tickets 16 to 19: built again, 83 of 83 checks passed. The planted-fault test and schema validation were not repeated.
