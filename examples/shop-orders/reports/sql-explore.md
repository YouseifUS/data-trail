# SQL exploration: Shop orders 2025

- **Database:** PostgreSQL 18.7, database `shop`, local server
- **Login:** the existing local `psql` login, with no password prompt
- **Evidence:** `sql/01-explore.sql`, run on 2027-01-01. Files loaded by `sql/00-load.sql`

## In short

The data is usable, and four of the six questions can be answered with SQL after cleaning. Two things must be fixed first because they distort revenue most: one typing error (999 units instead of 3) and a test account with 15 large orders. For the urgent question, Q1, Aswan and Tanta are the two worst cities, and no missing delivery date can change that.

"Live" below means not cancelled.

## Tables

| Table | One row is | Rows | Key |
|---|---|---|---|
| raw_orders | one order | 2,446 | `order_id`, not unique: 2,411 orders and 35 exact copies |
| raw_order_items | one product line in an order | 4,715 | `order_item_id`, not unique: 4,695 items and 20 exact copies |
| raw_products | one product | 40 | `product_id`, unique |
| raw_customers | one customer id | 893 | `customer_id`, unique, but 12 people have two ids |
| raw_returns | one returned item | 296 | `return_id`, unique |

## Problems

Most serious first.

| No. | Problem | Rows affected | Effect on the questions | Evidence |
|---|---|---|---|---|
| P1 | Order O00778 has 999 units. Its total only fits 3 units | 1 item | Q3, Q4: revenue 667,320.00 (10.7%) too high. Home nearly doubles, April is too high | Chapter 5, query 5.5 |
| P2 | `C0999` is a test account, as the user confirmed: 15 identical orders of 19,050.00, one every 20 days | 15 orders | Q3, Q4: 285,750.00, 4.6% of revenue and 7.2% of Electronics. Q1: Cairo is 13.7% instead of 14.0% | Chapter 1, query 1.5 |
| P3 | Delivered orders with an unusable delivery date: 20 are `9999-12-31`, 5 do not exist, 8 are before the order | 33 orders | Q1, Q2: cannot be called late or on time. Read literally, the 20 destroy the average days late | Chapter 2, query 2.3 |
| P4 | 32 spellings for 6 cities and 2 "missing" marks | 90 customers | Q1: each spelling becomes its own city | Chapter 6, query 6.1 |
| P5 | The export lost the orders from 2025-08-11 to 2025-08-24, as the user confirmed | 14 days, about 96 orders (estimate) | Q4: August is too low. Q3: totals are too low, by roughly 4% of the year's orders. Q5: some customers and repeat orders are missing. Q1, Q2: fewer orders to compare | Chapter 3, queries 3.1 to 3.3 |
| P6 | Exact copies of orders and items | 35 orders, 20 items | Q3, Q4: revenue 132,035.25 (1.9%) too high. Q5: false returning customers | Chapter 1, queries 1.1 and 1.2 |
| P7 | The same person has two customer ids | 12 pairs | Q5: repeat rate 56.0% instead of 58.2% | Chapter 1, query 1.4. Chapter 7, query 7.4 |
| P8 | `Electronic` and `Electronics` are one category | 3 products | Q3, Q4: the largest category is split in two | Chapter 6, query 6.3 |
| P9 | Live orders without items | 18 orders | Q3, Q4: 36,519.00 (0.6%) is missing and fits no category | Chapter 4, queries 4.1 and 4.2 |
| P10 | Delivered orders without a city: 7 from unknown customers, 17 where the city is `N/A` or `-` | 24 orders | Q1: in no city. 5 of them were late | Chapter 7, query 7.1 |
| P11 | Items without an order (O90000 to O90024) | 25 items | Q3, Q4: 18,815.00 (0.3%) with no date or status | Chapter 4, queries 4.1 and 4.2 |
| P12 | `order_total` is exactly 10 times the items | 22 orders | None while revenue comes from the items. Otherwise 574,337.25 too high | Chapter 5, query 5.4 |
| P13 | Prices as text: thousands comma or `EGP ` in front | 1,249 and 30 items | Q3, Q4: a simple cast to a number fails | Chapter 5, query 5.1 |
| P14 | Two date formats. The app uses day/month/year | 630 orders | All date questions: day and month can be swapped | Chapter 2, queries 2.1 and 2.2 |
| P15 | Orders that look entered twice under a new number (O02392 to O02395) | 4 orders | Q3: 3,047.00 (0.05%). Q5: 0.1 points | Chapter 1, query 1.3 |

## Looks wrong, but is valid

Do not clean these.

| What | Why it is valid | Evidence |
|---|---|---|
| Wholesale order O02396, 400 units | The total agrees and the owners confirmed it. It is 148,400.00: 30.7% of Toys and 25% of November. Without it, Toys falls just below Beauty | Chapter 5, query 5.5. Chapter 6, query 6.3 |
| Cancelled (134) and shipped (26) orders with no delivery date | Cancelled orders are never delivered. The shipped ones are all from 2025-12-23 or later | Chapter 2, query 2.4 |
| 15 items with price 0 | Each is one extra unit of a product paid for in the same order, so it looks like a gift | Chapter 5, query 5.3 |
| Prices at 90%, 85% or 70% of the list price | They look like normal discount levels | Chapter 5, query 5.2 |
| 241 customers without orders, and product P040 never sold | Nothing suggests an error | Chapter 4, query 4.1 |
| O01337/O01338 and O02025/O02033, similar orders | The channel or the dates differ, so they look like real second orders | Chapter 1, query 1.3 |

## Questions

| No. | Status | Why | Evidence |
|---|---|---|---|
| Q1 | Open | Every city has at least 115 delivered orders. Without the test account and the 33 unusable dates: Aswan 39.5%, Tanta 24.9%, Alexandria 18.6%, Mansoura 16.2%, Giza 15.8%, Cairo 14.1%. The order of the middle three is not certain. Late orders are 3.3 to 3.7 days late on average in every city | Chapter 7, query 7.1 |
| Q2 | Needs Python | SQL gives the rates: 23.8% of late orders have a return, against 9.8% of on-time orders. "Bigger than chance" needs a statistical test that allows for customers with many orders | Chapter 7, query 7.2 |
| Q3 | Open | Revenue and units exist for every category. The result needs a note about the lost August orders | Chapter 6, query 6.3 |
| Q4 | Open | Every category has revenue in all 12 months. August and November need a note | Chapter 7, query 7.3 |
| Q5 | Open | About 58% came back, once each person is counted once. The result needs a note about the lost August orders | Chapter 7, query 7.4 |
| Q6 | Data Missing | No table has a cost. The purchase cost of each of the 40 products is needed, from the owners or their supplier invoices | Chapter 7, query 7.5 |

## Decisions made

By the user, on 2027-01-01.

- **`C0999` (P2):** it is the shop's own test account. Exclude it everywhere.
- **11 to 24 August (P5):** the shop did take orders, and the export lost them. A new export is not possible now. Do not fill the gap with estimates. Add this note to the results of Q3, Q4 and Q5: "The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low."
- **The 33 unusable delivery dates (P3):** leave them out of the late rate, and report how many there are. This replaces the definition in `brief.md`, which divides by all delivered orders. `brief.md` still has the old definition. In Q2 they are in neither group, because they cannot be called late or on time.

## Decisions for you

Not decided yet.

- **Are O02392 to O02395 double entries (P15)?** Everything except the number is equal. Suggestion: exclude them. The effect is very small.
- **How should the 18 orders without items count (P9)?** Suggestion: leave them out of the categories, and show their 36,519.00 as a separate line in the total.
- **What are the 25 items without an order (P11)?** Suggestion: exclude them, and ask the owners about the O90000 numbers.
- **Is a free unit a unit sold (15 units)?** Suggestion: yes, because the brief counts every unit. Revenue does not change.
- **Why do 41 on-time orders have a return with the reason "arrived late"?** The customer may have expected it earlier, or a date is wrong. Suggestion: keep them. The gap in Q2 remains without that reason: 18.8% against 7.8%.
- **Why do 10 orders belong to customers C7000 to C7009, who are not in the customer file?** Suggestion: ask the owners for these customers. Until then, show their orders as "unknown city".
