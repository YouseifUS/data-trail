# Shop orders 2025 dashboard

Two pages for the shop owners: `Delivery` (late orders by city) and `Sales` (revenue and units by category and month). It shows 2025 only, and the figures do not update.

**The file has not been opened in Tableau.** It was written by a script. Its structure was checked against Tableau's published schema, and its data was checked in Python. Only Tableau can show whether it opens, calculates and draws correctly. Do the checks in section 4 before you rely on it or share it.

## 1. Open it

- You need **Tableau Desktop 2026.3** (an older version cannot open this file).
- Double-click `shop_orders_2025.twbx`, or use File > Open in Tableau. It should open on the `Delivery` tab.

Numbers you should see, so that you know it works:

- Aswan: **39.5%** late (Delivery page)
- Revenue 2025: **5,928,350.25** (Sales page)
- Units sold 2025: **6,234** (Sales page)

## 2. The data, and how to rebuild the file

`shop_orders_2025.twbx` carries its own copy of the data, so you can move or send it on its own. The same five files are in `data/`: `orders.csv`, `order_items.csv`, `products.csv`, `customers_city.csv` (customer id and city only) and `date.csv`.

To rebuild after the cleaned data in `../data/clean/` changes, you need Python 3. In this folder, run:

```
python3 prepare_data.py       # copies the data into data/
python3 build_dashboard.py    # writes shop_orders_2025.twb and shop_orders_2025.twbx
python3 check_tickets.py      # structure, texts and numbers
python3 check_dashboard.py    # numbers in the package against ../reports/sql-report.md
```

The two check scripts also need `xmllint`, and use the schema in `schema/`.

- **If the project folder moves:** nothing to change. All paths are relative. Keep `shop_orders_2025.twb` next to `data/` if you open the `.twb` instead of the `.twbx`.
- **If the data changes:** the charts recalculate after a rebuild, but the **titles, notes and city order are typed text** in `build_dashboard.py` and do not update. Examples: "Aswan and Tanta had the highest late rates", "33 delivered orders...", "334,809.50". Read every one of them again. The check scripts compare with today's numbers, so they will report differences.

## 3. If the file does not open: build it by hand

Send the error message first, if you can: fixing the script is usually quicker. To build by hand, in this order:

1. Connect to the five files in `data/` and set up two data sources:
   - `Delivery`: `orders` **left** join `customers_city` on `customer_id`.
   - `Sales`: `order_items` inner join `orders` on `order_id`, inner join `products` on `product_id`, inner join `date` on `order_date = date`. Add a data source filter that excludes `status` = `cancelled`.
2. Set the field types: the date columns as dates, `quantity` as a whole number, `unit_price` as a decimal number.
3. Create the calculated fields.

   In `Delivery`:

   | Field | Formula |
   |---|---|
   | Late order | `IF [status] = "delivered" AND NOT ISNULL([delivery_date]) AND DATEDIFF('day', [promised_date], [delivery_date]) >= 1 THEN 1 ELSE 0 END` |
   | Usable delivered order | `IF [status] = "delivered" AND NOT ISNULL([delivery_date]) THEN 1 ELSE 0 END` |
   | Late rate | `SUM([Late order]) / SUM([Usable delivered order])` |
   | Days late | `IF [Late order] = 1 THEN DATEDIFF('day', [promised_date], [delivery_date]) END` |
   | Average days late | `AVG([Days late])` |
   | Unusable delivery date | `IF [status] = "delivered" AND ISNULL([delivery_date]) THEN 1 ELSE 0 END` |
   | City label | `IF ISNULL([city]) OR [city] = "" THEN "Unknown city" ELSE [city] END` |
   | Late rate of all orders | `{ SUM([Late order]) } / { SUM([Usable delivered order]) }` |

   In `Sales`:

   | Field | Formula |
   |---|---|
   | Revenue | `[quantity] * [unit_price]` |
   | Units sold | `[quantity]` |
   | Month | `DATE(DATETRUNC('month', [date]))` |
   | Revenue without wholesale | `IF [order_id] <> "O02396" THEN [quantity] * [unit_price] ELSE 0 END` |

4. Build the sheets, then the two dashboards (fixed size 1200 × 800, no filters). The layout, colours and warning marks are described in `../reports/dashboard-plan.md`. The exact titles and notes are in `../tickets/dashboard/06-late-rate-by-city-chart.md` to `../tickets/dashboard/13-sales-page.md`.
5. Open the `Delivery` tab and use File > Export Packaged Workbook (or Save As `.twbx`).

## 4. Checks only a person with Tableau can do

- The file opens in Tableau Desktop 2026.3 with no missing-data or field errors, on the `Delivery` tab.
- All titles, labels and notes are readable and not cut off. The Sales page is full, so look there first.
- The numbers match section 1, and the city order is Aswan, Tanta, Alexandria, Mansoura, Giza, Cairo, Unknown city.
- The late rate chart shows a line labelled `All orders: 18.1%`, and text beside each bar such as `45 of 114 late`.
- On the monthly charts, August and November have orange marks with labels, and the two mark shapes differ from each other. If Tableau shows a small "nulls" box on these charts, right-click it and choose Hide Indicator.
- Each small category chart has its own scale.
- Tooltips show no customer id or postal code.
- Before sharing: open a **copy** of the `.twbx` as a zip file. It must hold only the `.twb` and the five data files, with no `postal_code` column.

If you have Tableau Cloud (June 2026 or later) or Server 2026.2, its "Validate Workbook" REST API can also test whether the file loads. That sends the workbook, with its data, to that server.

## What is in this folder

| Item | What it is |
|---|---|
| `shop_orders_2025.twbx` | The dashboard. This is the file to open. |
| `shop_orders_2025.twb` | The same workbook without the data. |
| `data/` | The five input files. |
| `prepare_data.py`, `build_dashboard.py` | Make the input files and the dashboard. |
| `check_tickets.py`, `check_dashboard.py` | Check the result. |
| `schema/` | Tableau's 2026.3 workbook schema (Apache 2.0, see `schema/LICENSE.txt`) and three small files needed to use it. |

## Not shown

- Whether late orders lead to more returns: not yet tested.
- Profit by category: no file has product costs.
- Share of customers who came back: answered in the report, left off this dashboard by choice.
