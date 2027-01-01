# Data review: Shop orders 2025 (dashboard)

- **Stage:** dashboard
- **Reviewed on:** 2027-01-01
- **Run:** 2nd review, after fixes
- **Verdict:** Ready for report

## Summary

The workbook's numbers are reliable: the three data sheets match a rebuild from the raw files, every recalculated value matches, and no personal data was found in the file. The four fixes (tickets 16 to 19) work, and no sign was found that they broke anything else. No new tickets were opened. The file has still not been opened in Excel, and the build and check scripts were not run in this review.

## What was checked

- **Method:**
  - The `.xlsx` was read directly from its XML with separate Python scripts (standard library only), without using the build or check script.
  - Cleaning and KPIs were rebuilt from `data/raw/`. The rows of all three data sheets equal the rebuilt rows. People for Q5 were matched on email or phone.
  - All 234 formulas were worked out with the review's own evaluator and match their cached values. The cards, monthly values and highlighted bars were checked for all six dropdown choices and for an empty cell. This evaluator is not Excel.
  - The cached values of all 5 charts match the cells they refer to.
  - The likely ranges for Q2 and Aswan were recalculated with errors clustered by customer.
  - Tickets 16 to 19 were each verified against the workbook text and the recalculated figures. For ticket 17, ties in the "20 customers with the most orders" do not touch any Tanta customer, so 30.8% does not depend on them.
  - The ten note texts in `build_dashboard.py` were read from the source, without running it, and all are in the workbook.
  - Merged note cells do not overlap each other, and no chart reaches a note column. Whether the longer notes fit was judged from cell sizes only.
  - Privacy: no customer, order, item or return id, email, phone number, customer name or local file path was found in the workbook. A search of the reports, tickets, code, notebooks and `data/` folders outside `data/raw/` found no email, customer name, phone number or password.
- **Scope:** tickets 01 to 19, `dashboard/shop_orders_2025.xlsx`, `dashboard/build_dashboard.py`, `dashboard/check_dashboard.py` (read only), `dashboard/README.md`, `reports/dashboard-plan.md`, `reports/sql-report.md`, `reports/python-report.md`.
- **Could not check:**
  - Running `build_dashboard.py` and `check_dashboard.py`: both commands needed an approval they did not get. So it is not proven that the script recreates this file, and the "83 of 83 checks passed" in the ticket results was not repeated.
  - How the file opens and looks in Excel for Mac (see the layout checklist).
  - Validation against the official file schema. It was not run in ticket 14 either.

## Recalculated numbers

| Question | Reported value | Recalculated value | Method | Match |
|---|---|---|---|---|
| Q1 late rate: Aswan, Tanta, Alexandria | 39.5%, 24.9%, 18.6% | 45/114, 57/229, 77/413 | Python from raw CSV | Yes |
| Q1 late rate: Mansoura, Giza, Cairo | 16.2%, 15.8%, 14.2% | 58/359, 64/405, 94/660 | Python from raw CSV | Yes |
| Q1 unknown city, all | 4 of 23 (17.4%), 399 of 2,203 (18.1%), 33 left out | Same | Python from raw CSV | Yes |
| Q1 average days late | 3.53, 3.30, 3.49, 3.72, 3.41, 3.54, 2.75, all 3.49 | Same | Python from raw CSV | Yes |
| Q1 customers per city | 38, 60, 114, 86, 104, 205 | Same | People matched on email or phone | Yes |
| Q1 Aswan gap and range | 39.5% against 16.9%, 9 to 36 points | 354/2,089 = 16.9%; gap 22.5, 9.0 to 36.0 | Python from raw CSV, clustered formula | Yes |
| Q1 Tanta without the 20 customers with the most orders | 30.8% | 40/130 = 30.8% (the 3 removed Tanta customers: 17/99) | Python from raw CSV | Yes |
| Q2 return rates | 95 of 399 (23.8%), 176 of 1,804 (9.8%) | Same | Python from raw CSV | Yes |
| Q2 gap and range | 14.05, 10.02 to 18.09 | 14.05, 10.02 to 18.09 | Clustered formula | Yes |
| Q2 without "arrived late" | 18.8% against 7.8% | 75 of 399, 141 of 1,804 | Python from raw CSV | Yes |
| Q3 revenue and units | 5,928,350.25 and 6,234 | Same | Python from raw CSV | Yes |
| Q3 five categories, revenue and units | Table in the SQL report | Same in all ten values | Python from raw CSV | Yes |
| Q3 Toys without wholesale | 970 units (fewest); 334,809.50, below Beauty | 970 against Beauty 1,164; 334,809.50 against 337,097.50 | Python from raw CSV | Yes |
| Q3 left out of revenue | 18 orders (36,519.00), 25 items (18,815.00) | Same | Python from raw CSV | Yes |
| Q4 months, total and by category | Table in the SQL report | Same in all 12 totals and 60 category values | Python from raw CSV | Yes |
| Q4 November without wholesale | 434,780.50, March highest | 434,780.50; March 580,463.00 | Python from raw CSV | Yes |
| Q5 repeat rate | 365 of 628 (58.1%) | Same (381 of 649 if cancelled orders counted) | People matched on email or phone | Yes |

## Problems found

No new problems. The four from the 1st review are fixed:

| Ticket | Severity | Summary | Status |
|---|---|---|---|
| 16 | Medium | The units note now says Toys has the fewest units (970) without the wholesale order | Done |
| 17 | Low | The city note now says Tanta's large customers were late less often | Done |
| 18 | Low | The city note now says Aswan's gap is against all other orders (16.9%) | Done |
| 19 | Low | The customer note now says cancelled orders do not count | Done |

## Blocked or Open tickets

None

## Open problems for the report

- **The dashboard has not been opened in Excel.** Opening without a repair message, the layout and the dropdown are unchecked until you do the checklist below.
- **The 30.8% for Tanta is a side check.** It was chosen after seeing the first result and does not replace Tanta's rate of 24.9% (`reports/python-report.md`, Q1). The city note does not say this. No ticket was opened, because the note says the figure is without those 20 customers, and the chart and table still show 24.9% as uncertain.
- **The build and check scripts were not run in this review,** so the workbook is verified as it is, not as something the script is proven to recreate.
- **Q6** is `Data Missing`: no file has product costs.
- **Missing orders, 11 to 24 August,** affect all pages.
- **`data/clean/customers.csv`** still has `postal_code`, as noted in the earlier reviews. The dashboard does not contain it. Remove it before sharing that folder.

## Layout checklist (dashboard stage only)

- [ ] The file opens in Excel for Mac with no repair message, on the Delivery sheet.
- [ ] The formulas show numbers, not blanks or errors.
- [ ] All five charts show data, although their source sheets are hidden.
- [ ] Late rate chart: Aswan at the top, Cairo at the bottom, "Tanta (uncertain)" readable, value axis at the bottom, full title visible.
- [ ] Return chart: two bars with "23.8% (95 of 399)" and "9.8% (176 of 1,804)", not cut off.
- [ ] Category charts: one label per bar, no stray zeros.
- [ ] Choosing each category changes the two cards, the monthly line, its heading and the "▶" highlight. "All" brings the totals back.
- [ ] Every grey note shows its full text, especially the longer city note (Delivery, column I), units note (Sales, column J) and customer note (Customers, column F). No chart covers a note or the city table.
- [ ] Money, percentages and units are clearly formatted.
- [ ] The key numbers match `dashboard/README.md`: Aswan 39.5%, revenue 5,928,350.25, repeat rate 58.1%. Also Tanta 24.9% and units 6,234.
