# Project brief: Shop orders 2025

## Domain

A small online shop in Egypt that sells electronics, home goods, clothing, beauty and toys. It makes money by selling products through its website, its app and by phone. One delivery company delivered to all cities throughout 2025.

## Problem

The two owners will use the answers to plan 2026. The most urgent decision is in which cities to change the delivery company. They also suspect that customers who get a late delivery send products back more often, and want to know if that is real or just chance. Beyond that, they want to know what sells, what is most profitable, and whether customers come back.

## Business questions

| No. | Question | Status |
|---|---|---|
| Q1 | Which cities had the highest late rate in 2025, and how many days late were those orders on average? | Answered |
| Q2 | Do late orders have returned items more often than on-time orders, and is the difference bigger than chance would explain? | Answered |
| Q3 | How much revenue and how many units did each category sell in 2025? | Answered |
| Q4 | How did revenue change by month in 2025, in total and by category? | Answered |
| Q5 | What share of customers came back in 2025? | Answered |
| Q6 | Which categories are the most profitable? | Data Missing |

Q1 is the most urgent. Q6 needs product costs, which are in none of the files. The owners asked to keep it.

## Datasets

All files are CSV exports made by the owners. Row counts exclude the header and include any duplicate rows.

| Dataset | Location | One row is | Period | Rows | Notes |
|---|---|---|---|---|---|
| orders | `data/raw/orders.csv` | one order | order dates in 2025 | 2,446 | 35 order numbers appear more than once. `channel`: web, app, phone, and one `wholesale` order. `status`: delivered, shipped (27), cancelled (139). Shipped and cancelled orders have no `delivery_date`. Two date formats: `2025-03-07` and `20/01/2025`. |
| order_items | `data/raw/order_items.csv` | one product in an order | follows orders | 4,715 | Some `unit_price` values have a thousands comma, such as `"3,830.00"`. Links to orders by `order_id` and to products by `product_id`. |
| products | `data/raw/products.csv` | one product | no dates | 40 | Category appears as both `Electronics` and `Electronic`. Has `list_price` but no cost. |
| customers | `data/raw/customers.csv` | one customer | signups in 2024 only | 893 | Contains personal data: name, email and phone. `city` has mixed spellings (such as `Alex` and `Alexandria`), and about 15 rows have `-` or `N/A`. |
| returns | `data/raw/returns.csv` | one returned order item | 2025-01 to 2026-01 | 296 | Links to order_items by `order_item_id`. `reason`: arrived late, changed mind, damaged, wrong item. |

## Terms and KPIs

| Term | Definition |
|---|---|
| Late order | A delivered order whose `delivery_date` is at least one day after its `promised_date`. |
| Late rate | Late orders divided by all orders with status `delivered` that have a usable delivery date. Cancelled and shipped orders are excluded. Delivered orders with an unusable delivery date are left out, and their number is reported. |
| Average days late | The average of `delivery_date` minus `promised_date`, for late orders only. |
| Revenue | `quantity` × `unit_price` from order_items, for every order that is not cancelled (delivered and shipped). Includes VAT. Returns are not subtracted. |
| Units sold | The sum of `quantity`, for the same orders as revenue. |
| Month | The month of `order_date`. |
| Return rate | Delivered orders with at least one returned item, for any reason, divided by all delivered orders. Compared between late and on-time orders; orders with an unusable delivery date are in neither group. |
| Came back | A customer with two or more orders in 2025 that are not cancelled, even on the same day. |
| Repeat rate | Customers who came back, divided by customers with at least one order that is not cancelled. |

## Assumptions

- The delivery city is the city in the customer's record, because orders have no delivery address. Confirmed by the owners.
- An order number that appears more than once counts as one order. Confirmed by the owners.
- `order_total` should equal the sum of the order's items, with no delivery fee. Said by the owners. Checked: 2,370 of 2,411 orders agree; 22 totals were exactly 10 times the items and are corrected, 18 orders have no items, and one (O00778) had a wrong item quantity.
- The wholesale order O02396 (2025-11-09, total 148,400) is a real sale to a shop, as the owners confirmed. It counts in all results, and a note must show its effect on November and its categories.
- `C0999` is the shop's own test account and is excluded everywhere. Confirmed by the user.
- The orders from 11 to 24 August 2025 are missing from the export, as the user confirmed. A new export is not possible now, and the gap is not filled with estimates. Results for Q3, Q4 and Q5 carry a note.

## Out of scope

- Whether another delivery company would do better. The data covers only the current one.
- Why deliveries are late. There is no courier or warehouse data.
- Proof that lateness causes returns. Q2 can show a link that is bigger than chance, not the cause.
- Who was a first-time customer. The files have no orders from before 2025.

## Still unknown

- The cost of each product. Affects Q6.
- The city of 14 customers, where it is `-` or `N/A`. Affects Q1.
- Why no customer has a 2025 signup date. If newer customers are missing from the export, some orders may have no city. 10 orders belong to customers C7000 to C7009, who are not in the customer file. Affects Q1.
