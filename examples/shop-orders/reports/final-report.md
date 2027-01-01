# Final report: Shop orders 2025

- **For:** the two owners
- **Date:** 2027-01-01
- **Reports combined:** `reports/sql-report.md`, `reports/python-report.md`, `dashboard/README.md`
- **Review:** `reports/dashboard-review.md` (Ready for report)

All money is in EGP and includes VAT.

## Main answer

**Start the delivery company review with Aswan, and keep Tanta in it.** In Aswan 39.5% of orders were late (45 of 114), and that is more than chance would explain. Tanta comes second at 24.9% (57 of 229), but it is uncertain whether that is more than chance. You were right that late orders had returns more often (23.8% against 9.8%), although this does not prove that lateness causes returns. For 2026 planning: revenue was 5,928,350.25, mostly from Electronics, and 58.1% of customers came back. Profit by category cannot be worked out, because there are no product costs.

Two weeks of August orders are missing from the data, so the yearly totals are too low.

## Findings by question

**Two terms used below.** A "point" is a percentage point: from 10% to 12% is 2 points. A "likely range" shows how far the true gap could reasonably be from the measured one. If the range includes zero, the gap is not shown to be bigger than chance.

### Q1. Which cities had the highest late rate in 2025, and how many days late were those orders on average?

- **Finding:** Aswan had the highest late rate and Tanta the second highest. Late orders were 3.3 to 3.7 days late on average in every known city, so the cities differ much more in how often orders are late than in how late they are.
  - **Aswan:** later than the rest, and more than chance: 39.5% against 16.9% for all other orders.
  - **Tanta:** 24.9% against 17.3%, uncertain.
  - **Cairo:** less late than the rest, and more than chance: 14.2% against 19.8%. It still has the most late orders (94), because it has the most orders.
  - **Alexandria, Mansoura, Giza:** no difference bigger than chance was shown.
- **What it means:** Aswan is the clearest place to act. It has only 38 customers, so the size of its gap is much less certain than the fact that there is one: anywhere from 9 to 36 points. The data does not show why orders are late, or whether another delivery company would do better.
- **Recommendation (suggestion):** review Aswan first, then Tanta. Check Tanta further before you commit. Ask the other delivery company for its record in these cities, and compare late rates after a trial period.

| City | Delivered orders | Left out (unusable date) | Orders used for the rate | Late orders | Late rate | Average days late | Customers | Bigger than chance? |
|---|---|---|---|---|---|---|---|---|
| Aswan | 115 | 1 | 114 | 45 | **39.5%** | 3.53 | 38 | Yes, later |
| Tanta | 233 | 4 | 229 | 57 | **24.9%** | 3.30 | 60 | Uncertain |
| Alexandria | 419 | 6 | 413 | 77 | 18.6% | 3.49 | 114 | Not shown |
| Mansoura | 369 | 10 | 359 | 58 | 16.2% | 3.72 | 86 | Not shown |
| Giza | 410 | 5 | 405 | 64 | 15.8% | 3.41 | 104 | Not shown |
| Cairo | 667 | 7 | 660 | 94 | 14.2% | 3.54 | 205 | Yes, less late |
| Unknown city | 23 | 0 | 23 | 4 | 17.4% | 2.75 | | Not tested |
| **All** | **2,236** | **33** | **2,203** | **399** | **18.1%** | **3.49** | | |

**About Tanta.** A few large customers affect its result. As a side check, the 20 customers with the most orders were removed from all cities. Tanta's late rate was then 30.8% (40 of 130) and bigger than chance, and Aswan's was 35.5% (33 of 93). This check was chosen after seeing the first result, so **30.8% does not replace Tanta's rate of 24.9%.** The note in the dashboard mentions 30.8%; read it the same way.

*Source: `sql/03-answers.sql`, chapter Q1; `notebooks/06-late-rate-differences-between-cities.ipynb`, "Method" and "Check: without the 20 people with the most orders".*

### Q2. Do late orders have returned items more often than on-time orders, and is the difference bigger than chance would explain?

- **Finding:** **yes.** The gap is 14.05 points, with a likely range of 10.02 to 18.09, well above zero.
- **What it means:** the link you suspected is there, and it is not just chance. It does **not** prove that lateness causes returns: something else, such as the product or the time of year, could raise both. Most orders with a return were still on time (176, against 95 late), so returns are not only a delivery matter.
- **Recommendation (suggestion to test):** if you change the delivery company in a city, follow both the late rate and the return rate there, and compare them over the same months with cities where nothing changed. Do not count on fewer returns in your 2026 plan before then.

| What was compared | Late orders with a return | On-time orders with a return | Gap (points) | Likely range of the gap |
|---|---|---|---|---|
| **All return reasons (main result)** | 95 of 399 (23.8%) | 176 of 1,804 (9.8%) | **14.05** | 10.02 to 18.09 |
| "Arrived late" returns not counted | 75 of 399 (18.8%) | 141 of 1,804 (7.8%) | 10.98 | 7.10 to 14.87 |
| Without the 20 customers with the most orders | 73 of 287 (25.4%) | 137 of 1,331 (10.3%) | 15.14 | 10.28 to 20.00 |

The gap also stays when orders from the same city with the same number of product lines are compared: 13.69 points (9.66 to 17.72).

*Source: `notebooks/02-late-orders-and-returns.ipynb`, "Result: main" and the "Check" sections; `notebooks/07-return-gap-same-city-and-size.ipynb`, "Method".*

### Q3. How much revenue and how many units did each category sell in 2025?

> The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low.

- **Finding:** revenue was 5,928,350.25 from 6,234 units. Electronics brought in far the most money.
- **What it means:** Electronics carries the revenue, although its number of units is close to that of the other categories. Toys shows the most units only because of one wholesale order of 400 units. Without it Toys has 970, the **fewest** of the five. Revenue is not profit.
- **Recommendation (suggestion):** plan stock and cash around Electronics as the main source of revenue. Do not move money between categories for profit reasons until you have the product costs.

| Category | Revenue | Units |
|---|---|---|
| Electronics | 3,666,585.50 | 1,285 |
| Home | 865,635.00 | 1,218 |
| Clothing | 575,822.75 | 1,197 |
| Toys | 483,209.50 | 1,370 |
| Beauty | 337,097.50 | 1,164 |
| **All** | **5,928,350.25** | **6,234** |

The wholesale order O02396 (148,400.00) is 30.7% of Toys revenue. Without it, Toys (334,809.50) falls just below Beauty (337,097.50).

*Source: `sql/03-answers.sql`, chapter Q3. Toys units without the wholesale order: `dashboard/check_dashboard.py`, section "Ticket 16".*

### Q4. How did revenue change by month in 2025, in total and by category?

> The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low.

- **Finding:** November shows the highest revenue (583,180.50), but only because of the wholesale order. Without it, November is 434,780.50 and March (580,463.00) is the highest month. August shows the lowest (326,765.00). Electronics is the largest category in every month.
- **What it means:** do not treat August as a weak month or November as a strong one. August had about as many orders per day as other months on the days that are in the data, so its dip comes from the missing days. One year of data cannot show whether any month is high or low every year.
- **Recommendation (suggestion):** for the 2026 plan, do not lower August or raise November because of these figures. Count on a wholesale sale only if you expect that buyer to order again.

| Month | Total | Electronics | Home | Clothing | Toys | Beauty |
|---|---|---|---|---|---|---|
| Jan | 535,136.25 | 357,999.50 | 58,961.50 | 50,415.50 | 34,090.00 | 33,669.75 |
| Feb | 426,316.25 | 261,618.75 | 72,369.25 | 41,803.75 | 30,640.75 | 19,883.75 |
| Mar | 580,463.00 | 401,510.25 | 64,289.50 | 47,900.00 | 33,887.75 | 32,875.50 |
| Apr | 498,784.25 | 313,809.50 | 85,800.25 | 47,292.75 | 28,398.50 | 23,483.25 |
| May | 445,522.50 | 259,724.25 | 83,583.75 | 49,631.25 | 28,264.00 | 24,319.25 |
| Jun | 522,094.75 | 336,571.75 | 61,338.75 | 56,608.50 | 35,708.50 | 31,867.25 |
| Jul | 532,072.25 | 356,903.00 | 73,119.50 | 51,059.50 | 25,292.25 | 25,698.00 |
| Aug (incomplete) | 326,765.00 | 224,955.00 | 48,902.75 | 23,003.00 | 10,502.75 | 19,401.50 |
| Sep | 525,349.50 | 325,613.25 | 84,836.25 | 51,914.00 | 29,498.75 | 33,487.25 |
| Oct | 498,929.75 | 300,272.75 | 84,568.00 | 52,156.00 | 28,572.00 | 33,361.00 |
| Nov | 583,180.50 | 260,556.00 | 74,277.00 | 49,757.75 | 170,653.00 | 27,936.75 |
| Nov without wholesale | 434,780.50 | 260,556.00 | 74,277.00 | 49,757.75 | 22,253.00 | 27,936.75 |
| Dec | 453,736.25 | 267,051.50 | 73,588.50 | 54,280.75 | 27,701.25 | 31,114.25 |

*Source: `sql/03-answers.sql`, chapter Q4. Orders per day: `sql/01-explore.sql`, query 3.3.*

### Q5. What share of customers came back in 2025?

> The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low.

- **Finding:** 365 of 628 customers came back, a repeat rate of **58.1%**. "Came back" means two or more orders in 2025 that were not cancelled, even on the same day.
- **What it means:** more than half of your customers ordered again within the year. Some customers and repeat orders from the missing weeks are not counted. The data cannot tell who was a first-time customer, because it has no orders from before 2025.
- **Recommendation (suggestion):** use 58.1% as the starting point and measure it the same way for 2026.

*Source: `sql/03-answers.sql`, chapter Q5.*

## Using the dashboard

- **File and tool:** `dashboard/shop_orders_2025.xlsx`, in Microsoft Excel for Mac (a current Microsoft 365 version is the safest choice).
- **Not yet opened in Excel:** the numbers in the file were checked, but how it opens and looks was not. Please do the checks below the first time.
- **How to open:** open the file. It starts on **Delivery** (Q1 and Q2). **Sales** (Q3 and Q4) has a category list in the yellow cell B4. **Customers** shows Q5. There is nothing to connect or finish by hand.
- **Refresh:** none. The data is inside the file and covers orders dated 2025 only. Excel may ask you to save when you close it; saving is fine. To build the file again, follow `dashboard/README.md`, part 2. Rebuilding replaces your changes.
- **Quick check:** Aswan 39.5%, Tanta 24.9%, revenue 5,928,350.25, units 6,234, repeat rate 58.1%.

Check on first opening:

1. There is no repair message, and the file opens on Delivery.
2. The formulas show numbers, not blanks or errors.
3. All five charts show data, and no labels, notes or charts overlap or are cut off. In the late rate chart, Aswan is at the top and Cairo at the bottom.
4. Choosing each category changes the two number cards, the monthly line and the highlighted bars. Choosing All brings the totals back.

The full layout checklist is in `reports/dashboard-review.md`.

**Before you share the file:** it holds no names, emails, phone numbers, postal codes, customer ids or order ids. Its hidden sheets do hold one row per delivered order (city, late or not, returned or not) and one row per item sold (month, category, quantity, amount), which anyone with the file can show.

## Limits and cleaning decisions

### Cleaning decisions

The original files were not changed.

| Decision | Effect on the numbers |
|---|---|
| Order O00778 had 999 units. Its total fits 3, so it was corrected to 3 | Without this, revenue would be 667,320.00 too high, and Home nearly double |
| `C0999` is the shop's test account (your decision), left out everywhere | Removes 15 orders and 285,750.00 of revenue, all from Electronics (7.2% of that category) |
| Exact copies of 35 orders and 20 order items removed | Without this, revenue would be 132,035.25 (1.9%) too high |
| 33 unusable delivery dates left out (your decision) | They are in neither the city results nor the return results |
| Returns for "arrived late" kept in the Q2 main result (your decision) | Without them the gap is 10.98 points instead of 14.05 |
| One person with two customer ids is counted once (12 people) | Repeat rate was 56.0% with separate ids and 58.2% joined, both with the test account |
| `Electronic` and `Electronics` joined | One category instead of two |
| City spellings made the same (90 customers), and one empty city filled from the same person's other id | Each city is counted once |
| 22 order totals that were exactly 10 times their items corrected | No effect on revenue, which is counted from the items |
| The delivery city is the city in the customer's record (confirmed by you) | 23 delivered orders have an unknown city |

### Small groups, uncertainty and scope

- **Aswan** (38 customers) and **Tanta** (60) are small groups. Their ranges are wide and less reliable than the range for Q2.
- **The 33 unusable delivery dates can change two city results.** The review tried extreme cases. In one, Cairo's lower rate is no longer bigger than chance. In another, Tanta's higher rate becomes bigger than chance. Aswan's result holds either way.
- **The order of Alexandria, Mansoura and Giza is not certain**, because of the same unusable dates.
- **Q2 is a link, not a cause.**
- The data cannot show why deliveries are late, or whether another delivery company would do better.
- The results cover 2025 and the current delivery company only.

*Source: `sql/02-clean.sql`; sizes of the effects in `sql/01-explore.sql`, chapters 1, 5, 6 and 7; uncertainty in `reports/python-report.md`.*

## Remaining open problems and unanswered questions

| No. | Question or problem | Status | What is needed |
|---|---|---|---|
| Q6 | Which categories are the most profitable? | Data Missing | The purchase cost of each of the 40 products, from you or your supplier invoices |
| — | The dashboard has not been opened in Excel | Open | Your checks in "Using the dashboard" |
| — | Orders from 11 to 24 August 2025 are missing (roughly 96 orders, about 4% of the year) | Data Missing | A new export, which was not possible this time |
| — | Four orders may have been entered twice (O02392 to O02395, 3,047.00). They are counted. Without them the repeat rate is 364 of 628 (58.0%) | Open | Your decision |
| — | 18 orders have no items (36,519.00), so they are not in revenue | Open | The items of these orders |
| — | 25 items belong to no order (18,815.00, 25 units), so they are not in revenue or units | Open | The orders of these items |
| — | 15 free units are counted as units sold | Open | Your decision |
| — | 10 orders belong to customers who are not in the customer file (C7000 to C7009) | Data Missing | Their customer records |
| — | The city of 14 customers is not recorded | Data Missing | Their cities |
| — | No customer has a 2025 signup date, so newer customers may be missing from the export | Open | Check the customer export |
| — | 41 on-time orders have a return with the reason "arrived late" | Open | Check whether customers expected them earlier or a date is wrong |
| — | No notebook produces the extreme cases for the unusable delivery dates | Open | A new ticket, if you want the figures |
| — | The build and check scripts of the dashboard were not run in the last review, so it is not proven that they recreate the file | Open | Run both scripts before relying on a rebuilt file |
| — | `data/clean/customers.csv` still has postal codes, which can point to one customer | Open | Remove them before sharing that folder |
