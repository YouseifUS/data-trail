# SQL report: Shop orders 2025

- **For:** the two owners
- **Date:** 2027-01-01
- **Stage:** sql
- **Review:** `reports/sql-review.md` (Ready for report)

All money is in EGP and includes VAT.

## Main answer

**Look at delivery in Aswan first, then Tanta.** In Aswan 39.5% of delivered orders were late, and in Tanta 24.9%, against 18.1% across all orders. Revenue in 2025 was 5,928,350.25, more than half of it from Electronics, and 58.1% of customers ordered more than once. Two questions are still open: whether late orders really lead to more returns needs a statistical test, and profit cannot be worked out without product costs. The yearly figures are too low, because two weeks of August orders are missing from the export.

## Findings by question

### Q1. Which cities had the highest late rate in 2025, and how many days late were those orders on average?

- **Finding:** Aswan had the highest late rate and Tanta the second highest. Late orders were 3.3 to 3.7 days late on average in every known city, so the cities differ much more in how often orders are late than in how late they are.
- **What it means:** Aswan and Tanta are the places to start. Cairo has the lowest rate but the most late orders (94), because it has the most orders. The data does not show why orders are late, or whether another delivery company would do better.
- **Recommendation (suggestion):** start the delivery company review with Aswan, then Tanta. Before changing, ask the other company for its delivery record in those cities, and compare it after a trial period.

| City | Delivered orders | Unusable dates | Orders used for the rate | Late orders | Late rate | Possible range* | Average days late |
|---|---|---|---|---|---|---|---|
| Aswan | 115 | 1 | 114 | 45 | **39.5%** | 39.1 to 40.0% | 3.53 |
| Tanta | 233 | 4 | 229 | 57 | **24.9%** | 24.5 to 26.2% | 3.30 |
| Alexandria | 419 | 6 | 413 | 77 | 18.6% | 18.4 to 19.8% | 3.49 |
| Mansoura | 369 | 10 | 359 | 58 | 16.2% | 15.7 to 18.4% | 3.72 |
| Giza | 410 | 5 | 405 | 64 | 15.8% | 15.6 to 16.8% | 3.41 |
| Cairo | 667 | 7 | 660 | 94 | 14.2% | 14.1 to 15.1% | 3.54 |
| Unknown city | 23 | 0 | 23 | 4 | 17.4% | 17.4% | 2.75 |
| **All** | **2,236** | **33** | **2,203** | **399** | **18.1%** | | **3.49** |

The late rate is late orders divided by the orders used for the rate: delivered orders minus those with an unusable delivery date.

\*The range shows each city's rate out of all its delivered orders, if its orders with unusable dates were all on time, or all late.

- Aswan stays first, Tanta second and Cairo last among the known cities, whatever the unusable dates were.
- The order of Alexandria, Mansoura and Giza is **not certain**.
- Without the 20 customers with the most orders, Aswan (35.5%) and Tanta (30.8%) are still first and second.
- The missing August orders also affect these figures. We do not know how many of them were late.

*Source: `sql/03-answers.sql`, chapter Q1. Orders used for the rate: `notebooks/06-late-rate-differences-between-cities.ipynb`. Check without the 20 largest customers: `reports/sql-review.md`.*

### Q3. How much revenue and how many units did each category sell in 2025?

> The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low.

- **Finding:** total revenue was 5,928,350.25 from 6,234 units. Electronics brought in by far the most money.
- **What it means:** Electronics carries the revenue, although its number of units is close to that of the other categories. Toys has the most units, but one wholesale order of 400 units is inside that number, so do not read Toys as your most popular category. Revenue is not profit (see Q6).
- **Recommendation (suggestion):** plan stock and cash around Electronics as the main source of revenue. Do not move money between categories for profit reasons until you have the product costs.

| Category | Revenue | Units |
|---|---|---|
| Electronics | 3,666,585.50 | 1,285 |
| Home | 865,635.00 | 1,218 |
| Clothing | 575,822.75 | 1,197 |
| Toys | 483,209.50 | 1,370 |
| Beauty | 337,097.50 | 1,164 |
| **All** | **5,928,350.25** | **6,234** |

- The wholesale order O02396 (148,400.00) is 30.7% of Toys revenue. Without it, Toys (334,809.50) falls just below Beauty (337,097.50).
- The code does not show units by category without the wholesale order. A new ticket can add this if you need it.

*Source: `sql/03-answers.sql`, chapter Q3. The 400 units: `sql/01-explore.sql`, query 5.5.*

### Q4. How did revenue change by month in 2025, in total and by category?

> The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low.

- **Finding:** November shows the highest revenue (583,180.50), but only because of the wholesale order. Without it, November is 434,780.50 and March (580,463.00) is the highest month. August is the lowest (326,765.00).
- **What it means:** do not treat August as a weak month or November as a strong one. August had about as many orders per day as other months on the days that are in the data, so its dip comes from the missing days. Electronics is the largest category in every month. One year of data cannot show whether any month is high or low every year.
- **Recommendation (suggestion):** for the 2026 plan, do not lower August or raise November because of these figures. Count on a wholesale sale only if you expect that buyer to order again.

| Month | Total | Change | Electronics | Home | Clothing | Toys | Beauty |
|---|---|---|---|---|---|---|---|
| Jan | 535,136.25 | | 357,999.50 | 58,961.50 | 50,415.50 | 34,090.00 | 33,669.75 |
| Feb | 426,316.25 | -20.3% | 261,618.75 | 72,369.25 | 41,803.75 | 30,640.75 | 19,883.75 |
| Mar | 580,463.00 | +36.2% | 401,510.25 | 64,289.50 | 47,900.00 | 33,887.75 | 32,875.50 |
| Apr | 498,784.25 | -14.1% | 313,809.50 | 85,800.25 | 47,292.75 | 28,398.50 | 23,483.25 |
| May | 445,522.50 | -10.7% | 259,724.25 | 83,583.75 | 49,631.25 | 28,264.00 | 24,319.25 |
| Jun | 522,094.75 | +17.2% | 336,571.75 | 61,338.75 | 56,608.50 | 35,708.50 | 31,867.25 |
| Jul | 532,072.25 | +1.9% | 356,903.00 | 73,119.50 | 51,059.50 | 25,292.25 | 25,698.00 |
| Aug (incomplete) | 326,765.00 | -38.6% | 224,955.00 | 48,902.75 | 23,003.00 | 10,502.75 | 19,401.50 |
| Sep | 525,349.50 | +60.8% | 325,613.25 | 84,836.25 | 51,914.00 | 29,498.75 | 33,487.25 |
| Oct | 498,929.75 | -5.0% | 300,272.75 | 84,568.00 | 52,156.00 | 28,572.00 | 33,361.00 |
| Nov | 583,180.50 | +16.9% | 260,556.00 | 74,277.00 | 49,757.75 | 170,653.00 | 27,936.75 |
| Nov without wholesale | 434,780.50 | | 260,556.00 | 74,277.00 | 49,757.75 | 22,253.00 | 27,936.75 |
| Dec | 453,736.25 | -22.2% | 267,051.50 | 73,588.50 | 54,280.75 | 27,701.25 | 31,114.25 |

*Source: `sql/03-answers.sql`, chapter Q4. Orders per day: `sql/01-explore.sql`, query 3.3.*

### Q5. What share of customers came back in 2025?

> The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low.

- **Finding:** 365 of 628 customers came back, a repeat rate of **58.1%**. "Came back" means two or more orders in 2025 that were not cancelled, even on the same day.
- **What it means:** more than half of your customers ordered again within the year. Some customers and repeat orders from the missing weeks are not counted. The data cannot tell who was a first-time customer, because it has no orders from before 2025.
- **Recommendation (suggestion):** use 58.1% as the starting point and measure it the same way for 2026.

*Source: `sql/03-answers.sql`, chapter Q5.*

## Cleaning decisions and limits

### Cleaning decisions

The original files were not changed.

| Decision | Effect on the numbers |
|---|---|
| Order O00778 had 999 units. Its total fits 3, so it was corrected to 3 | Without this, revenue would be 667,320.00 too high, and Home nearly double |
| `C0999` is the shop's test account (your decision), left out everywhere | Removes 15 orders and 285,750.00 of revenue, all from Electronics (7.2% of that category) |
| Exact copies of 35 orders and 20 order items removed | Without this, revenue would be 132,035.25 (1.9%) too high |
| 33 unusable delivery dates left out of the late rate (your decision) | See the possible range in Q1 |
| One person with two customer ids is counted once (12 people) | Repeat rate was 56.0% with separate ids and 58.2% joined, both with the test account |
| `Electronic` and `Electronics` joined | One category instead of two |
| City spellings made the same (90 customers), and one empty city filled from the same person's other id | Each city is counted once |
| 22 order totals that were exactly 10 times their items corrected | No effect on revenue, which is counted from the items |

*Source: `sql/02-clean.sql`. Sizes of the effects: `sql/01-explore.sql`, chapters 1, 5, 6 and 7.*

### Small groups and certainty

- Aswan has the fewest orders of the known cities (115 delivered).
- SQL did **not** test whether the differences between cities are bigger than chance.
- Orders with no known city: 23 delivered orders.

### Open problems

These were handled as shown, but you have not decided them:

- **Missing orders, 11 to 24 August.** A new export was not possible. Nothing is estimated in the figures above. A rough estimate is 96 orders, about 4% of the year (`sql/01-explore.sql`, query 3.3).
- **Four orders may have been entered twice** (O02392 to O02395, 3,047.00). They are counted. Without them the repeat rate is 364 of 628 (58.0%).
- **18 orders have no items** (36,519.00). This is not in revenue and fits no category.
- **25 items belong to no order** (18,815.00, 25 units). They are not in revenue or units.
- **15 free units** are counted as units sold.
- **10 orders belong to customers who are not in the customer file** (C7000 to C7009). Can you send their records?
- **41 on-time orders have a return with the reason "arrived late".** They are kept. Either customers expected them earlier, or a date is wrong.

Also note:

- The review did not run the cleaning script `sql/02-clean.sql` from start to end. It checked that its contents give the same results as the data in use.
- `data/clean/customers.csv` still has postal codes, which often point to one customer. Remove them before sharing that folder.

## Unanswered questions

| No. | Question | Status | Reason and what is needed |
|---|---|---|---|
| Q2 | Do late orders have returned items more often than on-time orders, and is the difference bigger than chance would explain? | Needs Python | The first look shows a gap: 23.8% of late orders have a return (95 of 399), against 9.8% of on-time orders (176 of 1,804). Without the "arrived late" returns it is 18.8% against 7.8%. Whether it is bigger than chance is **not yet tested**. That needs a statistical test in Python that allows for customers with many orders. Even then it shows a link, not that lateness causes returns. |
| Q6 | Which categories are the most profitable? | Data Missing | No file has product costs. We need the purchase cost of each of the 40 products, from you or your supplier invoices. |

*Source for Q2: `sql/01-explore.sql`, query 7.2, checked in `reports/sql-review.md`.*
