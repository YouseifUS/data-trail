# Shop orders 2025 dashboard

An Excel dashboard for the two shop owners: late rate by city and returns (Delivery), sales by category and month (Sales), and the share of customers who came back (Customers).

## 1. Open the file

Open `dashboard/shop_orders_2025.xlsx` in Microsoft Excel for Mac (a current Microsoft 365 version is the safest choice). It was built with code and has **not yet been opened in Excel**, so please do the checks in part 5.

It opens on the **Delivery** sheet. On **Sales**, choose a category in the yellow cell (B4). The other two pages have no filter.

Excel recalculates the file when it opens, so it may ask you to save when you close it. Saving is fine.

## 2. The data

The data is inside the file, on hidden sheets. The file does not connect to anything and is **not refreshed**: it covers orders dated 2025 only. You can move or send the `.xlsx` on its own.

To create the file again, you need the whole project folder, Python 3.12 and [uv](https://docs.astral.sh/uv/). In a terminal, from the project folder:

```sh
.venv/bin/python dashboard/build_dashboard.py    # writes the .xlsx again
.venv/bin/python dashboard/check_dashboard.py    # checks it against data/ and reports/
```

Creating the file again replaces it, so any change you made in Excel is lost.

The scripts find the data from their own location (`data/clean/`, `data/analysis/order_flags.csv`), so moving the whole project folder needs no change in them. If `.venv` is missing or stops working after a move, create it again:

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r dashboard/requirements.txt
```

`check_dashboard.py` also reads `data/raw/customers.csv`, only to make sure that no name, email or phone number is in the dashboard.

## 3. Steps to finish by hand

None are expected.

## 4. Numbers to expect

- Aswan late rate: **39.5%**
- Revenue (EGP, with VAT): **5,928,350.25**
- Repeat rate: **58.1%**

## 5. Please check after opening

1. The file opens with no repair message, on the Delivery sheet.
2. The formulas show numbers, not blanks or errors.
3. Each page is readable on your screen, with no overlapping labels or charts. In the late rate chart, Aswan is at the top and Cairo at the bottom.
4. Choosing each category changes the two number cards, the monthly line and the highlighted bars. Choosing All brings the totals back.
5. These numbers match: Aswan 39.5%, Tanta 24.9%, revenue 5,928,350.25, units 6,234, repeat rate 58.1%.

If a check fails, note which one and what you saw.

## Before you share the file

It holds no names, emails, phone numbers, postal codes, customer ids or order ids. It does hold one row per delivered order (city, late or not, returned or not) and one row per item sold (month, category, quantity, amount) on hidden sheets, which anyone with the file can show.

## Not in the dashboard

Which categories are the most profitable: no file has product costs.
