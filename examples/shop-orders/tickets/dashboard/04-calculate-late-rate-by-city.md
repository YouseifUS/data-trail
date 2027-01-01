# 04. Calculate the late rate and days late by city

- **Status:** Done
- **Type:** Build
- **Question:** Q1
- **Tables or files:** reads `data_delivery`; adds a hidden `calc` sheet (or adds to it)
- **Depends on:** 01
- **Source:** reports/dashboard-plan.md, "KPIs" and "Expected values: Delivery"

## What to do

Add live Excel formulas for usable orders, late orders, late rate and average days late, for the six cities (highest late rate first), then `Unknown city`, then `All`. Give every formula its computed cached value.

KPI rules (`brief.md`):

- **Late order:** A delivered order whose `delivery_date` is at least one day after its `promised_date`.
- **Late rate:** Late orders divided by all orders with status `delivered` that have a usable delivery date. Cancelled and shipped orders are excluded. Delivered orders with an unusable delivery date are left out, and their number is reported.
- **Average days late:** The average of `delivery_date` minus `promised_date`, for late orders only.

Also add two columns that are not formulas:

- **Customers:** distinct persons per city, counted by the build script from `order_flags.person`. Written as numbers, because `data_delivery` has no person column. Not shown for `Unknown city` and `All`.
- **Bigger than chance?** (from `reports/python-report.md`, Q1): Aswan "Yes, later than the rest"; Tanta "Uncertain (not shown)"; Alexandria, Mansoura, Giza "Not shown"; Cairo "Yes, less late than the rest"; Unknown city "Not tested".

## How to check

Cached values (usable / late / rate / average days late / customers):

- [x] Aswan 114 / 45 / 39.5% / 3.53 / 38
- [x] Tanta 229 / 57 / 24.9% / 3.30 / 60
- [x] Alexandria 413 / 77 / 18.6% / 3.49 / 114
- [x] Mansoura 359 / 58 / 16.2% / 3.72 / 86
- [x] Giza 405 / 64 / 15.8% / 3.41 / 104
- [x] Cairo 660 / 94 / 14.2% / 3.54 / 205
- [x] Unknown city 23 / 4 / 17.4% / 2.75
- [x] All 2,203 / 399 / 18.1% / 3.49
- [x] The four measures are formulas that refer to `data_delivery`, not typed numbers.

## Result

Done. Formulas on the hidden `calc` sheet give usable orders, late orders, late rate and average days late. Customers and "Bigger than chance?" are typed values, as the ticket says.

Aswan 114 / 45 / 39.5% / 3.53 / 38; Tanta 229 / 57 / 24.9% / 3.30 / 60; Alexandria 413 / 77 / 18.6% / 3.49 / 114; Mansoura 359 / 58 / 16.2% / 3.72 / 86; Giza 405 / 64 / 15.8% / 3.41 / 104; Cairo 660 / 94 / 14.2% / 3.54 / 205; Unknown city 23 / 4 / 17.4% / 2.75; All 2,203 / 399 / 18.1% / 3.49.

Code: `dashboard/build_dashboard.py`, section "Ticket 04". Checks: `dashboard/check_dashboard.py`, lines marked [04].
