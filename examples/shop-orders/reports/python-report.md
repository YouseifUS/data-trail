# Python report: Shop orders 2025

- **For:** the two owners
- **Date:** 2027-01-01
- **Stage:** python
- **Review:** `reports/python-review.md` (Ready for report)

## Main answer

**Start the delivery company review with Aswan, and keep Tanta in it.** Aswan's higher late rate is bigger than chance would explain. Tanta's is uncertain: the data neither shows nor rules out that it is more than chance. Late orders also had returns more often than on-time orders (23.8% against 9.8%), and that gap is bigger than chance. This is a link, not proof that lateness causes returns.

**How to read the figures.** A "point" is a percentage point: from 10% to 12% is 2 points. A "likely range" (a 95% or stricter confidence interval) shows how far the true gap could reasonably be from the figure measured. If the range includes zero, the gap is not shown to be bigger than chance.

## Findings by question

### Q1. Which cities had the highest late rate in 2025, and how many days late were those orders on average?

The SQL report ranked the cities: late orders were 3.3 to 3.7 days late on average in every known city (`reports/sql-report.md`, Q1). This stage tested the extra question you approved: **are the differences between cities bigger than chance?**

- **Finding:**
  - **Aswan:** yes, later than the rest. 39.5% of its orders were late, against 16.9% of all other orders.
  - **Cairo:** yes, less late than the rest. 14.2% against 19.8%.
  - **Tanta:** uncertain. 24.9% against 17.3%, but the likely range includes zero.
  - **Alexandria, Mansoura, Giza:** no difference bigger than chance was shown. This does not prove they are the same as the others.
- **What it means:** Aswan is the clearest place to act. It has only 38 customers, so the size of its gap is much less certain than the fact that there is one (anywhere from 9 to 36 points). "Not shown" for Tanta is not a reason to leave it out. None of this shows that the delivery company is the reason, or that another one would do better.
- **Recommendation (suggestion):** review Aswan first. Keep Tanta as the second city, but check it further before you commit: ask the delivery company for its record there, and follow Tanta's late rate in early 2026. These results give no reason to start with Cairo, although it has the most late orders (94) because it has the most orders.

| City | Usable orders | Customers | Late orders | Late rate | All other orders | Gap (points) | Likely range of the gap | Bigger than chance |
|---|---|---|---|---|---|---|---|---|
| Aswan | 114 | 38 | 45 | 39.5% | 16.9% | +22.5 | 9.0 to 36.0 | Yes |
| Tanta | 229 | 60 | 57 | 24.9% | 17.3% | +7.6 | -1.1 to 16.2 | Not shown (uncertain) |
| Alexandria | 413 | 114 | 77 | 18.6% | 18.0% | +0.7 | -5.2 to 6.5 | Not shown |
| Mansoura | 359 | 86 | 58 | 16.2% | 18.5% | -2.3 | -8.2 to 3.5 | Not shown |
| Giza | 405 | 104 | 64 | 15.8% | 18.6% | -2.8 | -8.3 to 2.6 | Not shown |
| Cairo | 660 | 205 | 94 | 14.2% | 19.8% | -5.5 | -10.0 to -1.1 | Yes |

- In total there are 2,203 usable orders, 399 of them late. This includes 23 orders with an unknown city (4 late). "All other orders" means this total without the city's own orders.
- "Usable orders" are delivered orders with a usable delivery date. The counts are lower than "Delivered orders" in the SQL report's table, which still includes the 33 orders without one.
- The ranges here are stricter than usual (99.17%), because six cities were tested at once.

**Why Tanta is uncertain.** A few large customers affect it a lot. As a check, the 20 customers with the most orders were removed from all cities:

| City | Usable orders | Late orders | Late rate | All other orders | Gap (points) | Likely range of the gap | Bigger than chance |
|---|---|---|---|---|---|---|---|
| Aswan | 93 | 33 | 35.5% | 16.7% | +18.8 | 6.0 to 31.7 | Yes |
| Tanta | 130 | 40 | 30.8% | 16.6% | +14.2 | 3.0 to 25.4 | Yes |
| Alexandria | 329 | 63 | 19.1% | 17.4% | +1.8 | -5.2 to 8.7 | Not shown |
| Mansoura | 248 | 36 | 14.5% | 18.3% | -3.8 | -11.2 to 3.6 | Not shown |
| Giza | 254 | 36 | 14.2% | 18.4% | -4.2 | -10.5 to 2.1 | Not shown |
| Cairo | 541 | 75 | 13.9% | 19.7% | -5.8 | -11.1 to -0.6 | Yes |

- This check leaves 1,618 orders from 604 customers. "All other orders" means the rest of these.
- Three of the 20 are in Tanta, with 99 of its 229 orders. Only 17 of those 99 were late (17.2%), against 30.8% of the other 130.
- We chose this check **after** seeing the first result, so it does not replace that result. It shows how much it depends on a few customers.
- The review also worked out Tanta's range a second way, by resampling customers, and that way found the gap bigger than chance. This is another sign that Tanta is a borderline case.

*Source: `notebooks/06-late-rate-differences-between-cities.ipynb`, "Method" and "Check: without the 20 people with the most orders". The second way for Tanta: `reports/python-review.md`, "Recalculated numbers".*

### Q2. Do late orders have returned items more often than on-time orders, and is the difference bigger than chance would explain?

- **Finding:** **yes.** 95 of 399 late orders had a return (23.8%), against 176 of 1,804 on-time orders (9.8%). The gap is 14.05 points, with a likely range of 10.02 to 18.09, well above zero.
- **What it means:** the link you suspected is there, and it is not just chance. It does **not** prove that lateness causes returns: something else, such as the product or the time of year, could raise both. Most orders with a return were still on time (176, against 95 late), so returns are not only a delivery matter.
- **Recommendation (suggestion to test):** if you change the delivery company in a city, follow both the late rate and the return rate there, and compare them over the same months with cities where nothing changed. If late orders fall and returns fall too, that is stronger evidence than this data can give. Do not count on fewer returns in your 2026 plan before then.

| What was compared | Late orders with a return | On-time orders with a return | Gap (points) | Likely range of the gap |
|---|---|---|---|---|
| **Main result: all return reasons** | 95 of 399 (23.8%) | 176 of 1,804 (9.8%) | **14.05** | 10.02 to 18.09 |
| Returns for "arrived late" not counted | 75 of 399 (18.8%) | 141 of 1,804 (7.8%) | 10.98 | 7.10 to 14.87 |
| Without the 20 customers with the most orders | 73 of 287 (25.4%) | 137 of 1,331 (10.3%) | 15.14 | 10.28 to 20.00 |

- The gap remains in all three lines. It also remains when the range is worked out by resampling whole customers (10.06 to 18.28).
- It is not just a matter of which city or how big the order was. Comparing orders from the same city with the same number of product lines, the gap is 13.69 points (9.66 to 17.72).

*Source: `notebooks/02-late-orders-and-returns.ipynb`, "Result: main (all return reasons)" and the three "Check" sections; `notebooks/07-return-gap-same-city-and-size.ipynb`, "Method".*

## Cleaning decisions and limits

### Cleaning decisions

The original files were not changed.

| Decision | Effect on these results |
|---|---|
| 33 delivered orders with an unusable delivery date are left out (your decision) | They are in neither the city tests nor the return test. In extreme cases they could change two city results, see below |
| Returns for "arrived late" are kept in the main result (your decision) | Without them the gap is 10.98 points instead of 14.05 |
| One person with two customer ids is counted as one customer | Used to group orders by customer. The effect on these results was not measured |
| The delivery city is the city in the customer's record (confirmed by you) | 23 usable orders have an unknown city |

### Small groups and certainty

- **Aswan** (38 customers) and **Tanta** (60) are small groups. Their ranges are wide and less reliable than the range for Q2.
- **The unusable delivery dates** matter for the city tests. The review tried extreme cases for these orders. In one, Cairo's lower rate is no longer bigger than chance. In another, Tanta's higher rate becomes bigger than chance. Aswan's result holds either way. No notebook produces these figures yet; a new ticket can add them.
- **Aswan** is the city result that held in every check the review made.
- **Q2** is a link, not a cause. The check by city and order size did not look at product or time of year.

### Open problems

- **Orders from 11 to 24 August 2025 are missing** from the export. Both the city tests and the return test cover only the orders in the export.
- **The results cover 2025 and the current delivery company only.**
- **The review did not run the notebooks again from start to end.** It recalculated the orders table and the gaps and ranges by other means, and they matched.
- **`data/clean/customers.csv` still has postal codes**, which can point to one customer. Remove them before sharing that folder.

## Unanswered questions

| No. | Question | Status | Reason and what is needed |
|---|---|---|---|
| Q6 | Which categories are the most profitable? | Data Missing | No file has product costs. We need the purchase cost of each of the 40 products, from you or your supplier invoices. |
