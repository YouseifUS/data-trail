# Dashboard plan: Shop orders 2025

- **Tool and format:** Excel (.xlsx)
- **Audience and cadence:** the two shop owners, once a month, to decide in which cities to review the delivery company and to plan 2026
- **Opened on:** macOS, Excel for Mac
- **Sources read:** `brief.md`, `reports/sql-report.md`, `reports/python-report.md`, `data/clean/`, `data/analysis/order_flags.csv`
- **Planned on:** 2027-01-01

## In short

The dashboard supports the choice of cities for the delivery company review and the 2026 plan. The owners see the late rate by city first: review Aswan first, then Tanta. Sales shows that Electronics brings in more than half of the revenue, and Customers shows that 58.1% of customers came back. The data is 2025 only and is not refreshed, so the numbers stay the same from month to month.

## KPIs

Money is in EGP and includes VAT. "Usable delivered order" means `status` = delivered with an empty `delivery_date_issue`.

| KPI | Question | Exact rule | Source columns | Expected value today | Report source |
|---|---|---|---|---|---|
| Late rate, all orders | Q1 | Late usable delivered orders ÷ usable delivered orders | `order_flags.is_late` | 18.1% (399 of 2,203) | sql-report Q1; python-report Q1 |
| Late rate by city | Q1 | Same rule, per city | `order_flags.city`, `order_flags.is_late` | Table below | python-report Q1 |
| Average days late | Q1 | Average of `delivery_date` − `promised_date`, late orders only | `orders.delivery_date`, `orders.promised_date` | 3.49 overall; per city below | sql-report Q1 |
| Return rate, late orders | Q2 | Late orders with at least one returned item ÷ late orders | `order_flags.has_return`, `order_flags.is_late` | 23.8% (95 of 399) | python-report Q2 |
| Return rate, on-time orders | Q2 | Same rule, on-time orders | same | 9.8% (176 of 1,804) | python-report Q2 |
| Revenue | Q3 | Sum of `quantity` × `unit_price`; orders not cancelled; items with no order left out; returns not subtracted | `order_items.quantity`, `order_items.unit_price`, `orders.status`, `products.category` | 5,928,350.25 | sql-report Q3 |
| Units sold | Q3 | Sum of `quantity`, same rows as revenue | `order_items.quantity` | 6,234 | sql-report Q3 |
| Revenue by month | Q4 | Revenue grouped by the month of `order_date` | `orders.order_date` | Table below | sql-report Q4 |
| Repeat rate | Q5 | People with 2 or more orders not cancelled ÷ people with at least 1 | `customers.person_id`, `orders.customer_id`, `orders.status` | 58.1% (365 of 628) | sql-report Q5 |

### Expected values: Delivery

| City | Usable orders | Customers | Late orders | Late rate | Average days late | Bigger than chance? |
|---|---|---|---|---|---|---|
| Aswan | 114 | 38 | 45 | 39.5% | 3.53 | Yes, later than the rest |
| Tanta | 229 | 60 | 57 | 24.9% | 3.30 | Uncertain (not shown) |
| Alexandria | 413 | 114 | 77 | 18.6% | 3.49 | Not shown |
| Mansoura | 359 | 86 | 58 | 16.2% | 3.72 | Not shown |
| Giza | 405 | 104 | 64 | 15.8% | 3.41 | Not shown |
| Cairo | 660 | 205 | 94 | 14.2% | 3.54 | Yes, less late than the rest |
| Unknown city | 23 | not shown | 4 | 17.4% | 2.75 | Not tested |
| **All** | **2,203** | | **399** | **18.1%** | **3.49** | |

Order counts, late rates and "bigger than chance" come from `reports/python-report.md` (Q1). Average days late comes from `reports/sql-report.md` (Q1). The SQL report's "Delivered orders" column is higher because it includes the 33 orders with no usable delivery date, so the dashboard shows usable orders.

### Expected values: Sales by category

| Category | Revenue | Units |
|---|---|---|
| Electronics | 3,666,585.50 | 1,285 |
| Home | 865,635.00 | 1,218 |
| Clothing | 575,822.75 | 1,197 |
| Toys | 483,209.50 | 1,370 |
| Beauty | 337,097.50 | 1,164 |
| **All** | **5,928,350.25** | **6,234** |

### Expected values: Revenue by month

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
| Dec | 453,736.25 | 267,051.50 | 73,588.50 | 54,280.75 | 27,701.25 | 31,114.25 |

## Data model

Excel for Mac has no Power Pivot data model. The tables are therefore joined when the workbook is built, and the workbook holds only the three small data sheets listed below. All KPIs are live Excel formulas on those sheets.

### Tables

| Table | Source file | One row is | Rows | Key |
|---|---|---|---|---|
| orders | `data/clean/orders.csv` | one order | 2,396 | `order_id` |
| order_items | `data/clean/order_items.csv` | one product in an order | 4,680 | `order_item_id` |
| products | `data/clean/products.csv` | one product | 40 | `product_id` |
| customers | `data/clean/customers.csv` | one customer id (one person can have two) | 892 | `customer_id` |
| returns | `data/clean/returns.csv` | one returned order item | 296 | `return_id` |
| order_flags | `data/analysis/order_flags.csv` | one usable delivered order | 2,203 | `order_id` |
| Month | list on the calculation sheet | one month of 2025 | 12 | `month` (1 to 12) |

A list of 12 months replaces a daily date table, because the dashboard only compares months.

### Relationships

- `orders.order_id` (one) to `order_items.order_id` (many). Items with `has_no_order` = true match no order and are left out.
- `products.product_id` (one) to `order_items.product_id` (many)
- `customers.customer_id` (one) to `orders.customer_id` (many). Some orders have a customer id that is not in `customers` (C7000 to C7009). For the repeat rate, count each of these ids as its own person.
- `order_items.order_item_id` (one) to `returns.order_item_id` (many). Not needed in the workbook, because `order_flags.has_return` already holds the result.
- `orders.order_id` (one) to `order_flags.order_id` (zero or one)
- Month (one) to sales rows (many), by the month of `orders.order_date`

### Data sheets in the workbook

No customer ids, order ids, postal codes or other personal fields go into the file.

| Sheet | One row is | Rows | Columns |
|---|---|---|---|
| `data_delivery` | one usable delivered order | 2,203 | `city`, `is_late`, `days_late` (late orders only), `has_return`, `has_return_not_late_reason` |
| `data_sales` | one item line of an order that is not cancelled | 4,406 | `month`, `category`, `quantity`, `revenue`, `is_wholesale` (order O02396: 1 line, 400 units, 148,400.00) |
| `data_customers` | one person with at least one order that is not cancelled | 628 | `order_count` |

A `calc` sheet holds the formulas that feed the charts. The data and calculation sheets are hidden, not protected.

## Pages and visuals

Each page is one sheet, in this order: Delivery (opens first), Sales, Customers. Each page has the line "Orders dated 2025. Not refreshed." under its title.

### Page 1: Delivery

- **Purpose:** review the delivery company in Aswan first, then Tanta.
- **Filters:** none.

| Question | Visual type | Why this type | Title | Fields | Visible note |
|---|---|---|---|---|---|
| Q1 | Horizontal bar chart, largest on top, six known cities | Compares categories; city names stay readable | "Aswan has the highest late rate (39.5%), then Tanta (24.9%). All orders: 18.1%" | Axis: city, with "Tanta (uncertain)"; value: late rate, with data labels | City note and date note (below) |
| Q1 | Table under the chart, same order, then Unknown city and All | Exact values and days late, side by side | "How often and how late, by city" | City, usable orders, customers, late orders, late rate, average days late, bigger than chance? | "Cairo has the most late orders (94) because it has the most orders." |
| Q2 | Bar chart with two bars | Compares two groups | "Late orders had returns more often (23.8% against 9.8%)" | Axis: Late, On time; value: return rate, with data labels "23.8% (95 of 399)" and "9.8% (176 of 1,804)" | Return note (below) |

The chart is at the top left so it is the first thing seen. The Q2 chart sits below the table or to its right.

### Page 2: Sales

- **Purpose:** Electronics brings in more than half of the revenue.
- **Filters:** one dropdown cell, "Category" (All, Electronics, Home, Clothing, Toys, Beauty), default All. It changes the two number cards and the monthly line. In the two category charts all five categories stay, and the chosen one is highlighted and marked with "▶" in its label.

| Question | Visual type | Why this type | Title | Fields | Visible note |
|---|---|---|---|---|---|
| Q3 | Two number cards | Totals for the chosen category | "Revenue (EGP, with VAT)" and "Units sold" | Sum of revenue; sum of quantity | Missing-days note |
| Q3 | Horizontal bar chart | Compares categories | "Electronics brings in most of the revenue" | Axis: category; value: revenue, sorted by value | "Revenue is not profit. Returns are not subtracted." |
| Q3 | Horizontal bar chart | Compares categories; units rank differently from revenue | "Units sold by category" | Axis: category; value: units, sorted by value | Wholesale units note |
| Q4 | Line chart, 12 months | Shows change over time | Cell heading above the chart: "Revenue by month: <chosen category>" | Axis: Jan to Dec, with "Aug*"; value: revenue | Missing-days note and wholesale month note |

### Page 3: Customers

- **Purpose:** more than half of customers ordered more than once in 2025.
- **Filters:** none.

| Question | Visual type | Why this type | Title | Fields | Visible note |
|---|---|---|---|---|---|
| Q5 | One number card | One share answers the question | "58.1% of customers came back in 2025" | Repeat rate, with "365 of 628 customers" under it | Customer note (below) |

## Chart and colour rules

- **Sorting and axes:** category bars sorted by value (a fixed order, since the data does not change); all value axes start at zero; a line for months; no pie charts.
- **Consistent colours:** late = orange (`#D55E00`), including all late-rate bars; on time = grey (`#8C8C8C`); revenue and units = light blue (`#9DC3E6`); chosen category = dark blue (`#003A5D`). With "All" chosen, the category bars are all light blue. The monthly line is dark blue.
- **Not colour alone:** data labels on bars, "▶" on the chosen category, "Late" and "On time" as axis labels, "(uncertain)" in the Tanta label, and the "bigger than chance?" column in words.

## Visible notes and limits

Each note is a cell next to its visual, not a pop-up comment.

- **Date note (Delivery):** "Orders from 11 to 24 August 2025 are missing. 33 delivered orders with no usable delivery date are left out."
- **City note (late rate chart and table):** "City = the city in the customer's record. Aswan has only 38 customers, so the size of its gap is uncertain (9 to 36 points). Tanta depends on a few large customers: check it further before you commit. The data does not show why orders are late, or whether another company would do better."
- **Return note (Q2 chart):** "The gap (14.05 points, likely range 10.02 to 18.09) is bigger than chance. It is a link, not proof that lateness causes returns. Without 'arrived late' returns: 18.8% against 7.8%."
- **Missing-days note (revenue, units, monthly line):** "Orders from 11 to 24 August 2025 are missing, so August and the yearly totals are too low."
- **Wholesale units note (units chart):** "Toys includes 400 units from one wholesale order."
- **Wholesale month note (monthly line and Toys revenue):** "One wholesale order (148,400.00) is in November and Toys. Without it, November is 434,780.50 (March is then the highest month) and Toys is 334,809.50, just below Beauty."
- **Left out of revenue (bottom of Sales):** "Not included: 18 orders with no items (36,519.00) and 25 items with no order (18,815.00)."
- **Customer note (Q5):** "Two or more orders in 2025, even on the same day. Orders from 11 to 24 August are missing. The data cannot tell who was a first-time customer."

## Unanswered questions (not shown)

| No. | Question | Status | Reason not shown |
|---|---|---|---|
| Q6 | Which categories are the most profitable? | Data Missing | No file has product costs. The purchase cost of each of the 40 products is needed. |

## Manual steps and user checks

- **Cannot be created with code in Excel:** no manual step is expected. Two choices keep it that way: a dropdown with formulas instead of slicers and pivot tables, and a cell heading instead of a chart title that changes with the filter.
- **Only the user can check by opening the file:**
  1. It opens in Excel for Mac with no repair message, and on the Delivery sheet.
  2. The formulas show numbers, not blanks or errors.
  3. Each page is readable on the Mac screen, with no overlapping labels or charts.
  4. Choosing each category changes the cards, the monthly line and the highlight, and "All" brings the totals back.
  5. Key numbers match: Aswan 39.5%, Tanta 24.9%, revenue 5,928,350.25, units 6,234, repeat rate 58.1%.

## Decisions made

Confirmed by the user on 2027-01-01:

- Users are the two shop owners, once a month, to choose cities for the delivery company review and to plan 2026.
- Excel, opened on a Mac. The late rate by city is seen first.
- Three small pages: Delivery (Q1 and Q2), Sales (Q3 and Q4, with a category filter), Customers (one number).
- 2025 data only, no monthly refresh.
- The category filter is a dropdown cell. The category charts keep all five categories and highlight the chosen one.
- Tanta is marked "uncertain" next to its late rate.
- Unknown city is in the table, not in the chart.

## Decisions for you

None
