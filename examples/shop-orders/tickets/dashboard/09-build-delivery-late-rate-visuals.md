# 09. Show the late rate by city on the Delivery page

- **Status:** Done
- **Type:** Build
- **Question:** Q1
- **Tables or files:** reads the `calc` sheet; changes the `Delivery` sheet
- **Depends on:** 04
- **Source:** reports/dashboard-plan.md, "Page 1: Delivery"

## What to do

**Chart, top left:** horizontal bars of late rate for the six known cities, largest on top, orange `#D55E00`, data labels, axis from zero. Label Tanta "Tanta (uncertain)".
Title: "Aswan has the highest late rate (39.5%), then Tanta (24.9%). All orders: 18.1%"

**Table under it**, titled "How often and how late, by city": city, usable orders, customers, late orders, late rate, average days late, bigger than chance?. Same city order, then Unknown city and All. Cells refer to `calc`.

**Notes in cells beside the visuals:**

- "City = the city in the customer's record. Aswan has only 38 customers, so the size of its gap is uncertain (9 to 36 points). Tanta depends on a few large customers: check it further before you commit. The data does not show why orders are late, or whether another company would do better."
- "Orders from 11 to 24 August 2025 are missing. 33 delivered orders with no usable delivery date are left out."
- "Cairo has the most late orders (94) because it has the most orders."

## How to check

- [x] The chart has six categories, no Unknown city, and reads Aswan, Tanta, Alexandria, Mansoura, Giza, Cairo from top to bottom (check the axis direction too).
- [x] The chart values refer to `calc`, the bar colour is `#D55E00`, and the axis minimum is 0.
- [x] The table has eight rows with the values of ticket 04.
- [x] The title and the three notes are cell or chart text exactly as above.

## Result

Done. Chart at the top left of Delivery, table under it, three notes in column I.

Six cities, Aswan first, reversed axis, `#D55E00`, axis from 0; the table has eight rows with the values of ticket 04. How it looks was not checked: Excel was not opened.

Code: `dashboard/build_dashboard.py`, section "Ticket 09". Checks: `dashboard/check_dashboard.py`, lines marked [09].

Later change: tickets 17 and 18 reworded the city note, so the text is no longer "exactly as above". The city note is now in `I4:I15` and the date note in `I17:I20`. Checks for this ticket were run again and passed. No number on the chart or table changed.
