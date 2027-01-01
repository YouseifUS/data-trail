# 16. Q1: late rate and days late by city

- **Status:** Done
- **Type:** Question
- **Question:** Q1
- **Tables or files:** reads `clean_orders`, `clean_customers`; adds to `sql/03-answers.sql`
- **Depends on:** 01, 03, 04, 09, 10
- **Source:** reports/sql-explore.md, Questions, Chapter 7 (query 7.1)

## What to do

Which cities had the highest late rate in 2025, and how many days late were those orders on average?

KPI rules from `brief.md`:

- **Late order:** "A delivered order whose `delivery_date` is at least one day after its `promised_date`."
- **Late rate:** "Late orders divided by all orders with status `delivered`. Cancelled and shipped orders are excluded."
- **Average days late:** "The average of `delivery_date` minus `promised_date`, for late orders only."

**Changed by your decision of 2027-01-01:** the orders with an unusable delivery date are left out of the late rate (also out of the divisor), and their number is reported.

Per city show: delivered orders, unusable dates, late orders, late rate, average days late. Show orders without a city, including those of unknown customers, as "unknown city" (use a left join). Say that the order of Alexandria, Mansoura and Giza is not certain.

## How to check

- [x] Delivered orders add up to 2,236: 2,203 with a usable date and 33 unusable
- [x] Late orders add up to 399, the same number as counted from `clean_orders` without the join
- [x] Late rates: Aswan 39.5%, Tanta 24.9%, Alexandria 18.6%, Mansoura 16.2%, Giza 15.8%, Cairo 14.1%. If ticket 12 ran, Cairo has one more late order, so its rate can be slightly above 14.1%, and "unknown city" has one order less
- [x] Average days late is between 3.3 and 3.7 in every known city

## Result

Done. Aswan (39.5%) and Tanta (24.9%) had the highest late rates.

| City | Delivered | Unusable dates | Late | Late rate | Average days late |
|---|---|---|---|---|---|
| Aswan | 115 | 1 | 45 | 39.5% | 3.53 |
| Tanta | 233 | 4 | 57 | 24.9% | 3.30 |
| Alexandria | 419 | 6 | 77 | 18.6% | 3.49 |
| Mansoura | 369 | 10 | 58 | 16.2% | 3.72 |
| Giza | 410 | 5 | 64 | 15.8% | 3.41 |
| Cairo | 667 | 7 | 94 | 14.2% | 3.54 |
| unknown city | 23 | 0 | 4 | 17.4% | 2.75 |
| All | 2,236 | 33 | 399 | 18.1% | 3.49 |

- Late rate divides by delivered orders with a usable date (2,203), as you decided.
- The order of Alexandria, Mansoura and Giza is **not certain**. If the unusable dates are counted as all on time or all late, Alexandria is 18.4 to 19.8%, Mansoura 15.7 to 18.4% and Giza 15.6 to 16.8%. Aswan stays first, Tanta second and Cairo last among the known cities.
- Checks: 2,203 + 33 = 2,236. A count from `clean_orders` without the join also gives 2,236 delivered, 2,203 usable and 399 late. Average days late is 3.30 to 3.72 (3.3 to 3.7 at one decimal).
- Code: `sql/03-answers.sql`, chapter Q1.
