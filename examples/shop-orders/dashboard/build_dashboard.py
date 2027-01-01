"""Build dashboard/shop_orders_2025.xlsx from the clean data.

Run from any folder:  .venv/bin/python dashboard/build_dashboard.py

Sections are numbered after the tickets in tickets/dashboard/.
Every formula gets a cached value that is computed here in Python, so the file
shows numbers even before Excel recalculates it.
"""
from pathlib import Path

import pandas as pd
import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dashboard" / "shop_orders_2025.xlsx"

ORANGE, GREY, LIGHT_BLUE, DARK_BLUE = "#D55E00", "#8C8C8C", "#9DC3E6", "#003A5D"
CATEGORIES = ["Electronics", "Home", "Clothing", "Toys", "Beauty"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug*", "Sep", "Oct", "Nov", "Dec"]
WHOLESALE_ORDER = "O02396"
# From reports/python-report.md, Q1. The test is not repeated in Excel.
VERDICTS = {
    "Aswan": "Yes, later than the rest",
    "Tanta": "Uncertain (not shown)",
    "Alexandria": "Not shown",
    "Mansoura": "Not shown",
    "Giza": "Not shown",
    "Cairo": "Yes, less late than the rest",
    "Unknown city": "Not tested",
}

NOTE_CITY = (
    "City = the city in the customer's record. Aswan has only 38 customers, so the size of its gap "
    "to all other orders (39.5% against 16.9%) is uncertain (9 to 36 points). Tanta's result depends "
    "on a few large customers, whose orders were late less often: without the 20 customers with the "
    "most orders, its late rate is 30.8%. Check it further before you commit. The data does not show "
    "why orders are late, or whether another company would do better."
)
NOTE_DATES = (
    "Orders from 11 to 24 August 2025 are missing. 33 delivered orders with no usable delivery date "
    "are left out."
)
NOTE_CAIRO = "Cairo has the most late orders (94) because it has the most orders."
NOTE_RETURNS = (
    "The gap (14.05 points, likely range 10.02 to 18.09) is bigger than chance. It is a link, not "
    "proof that lateness causes returns. Without 'arrived late' returns: 18.8% against 7.8%."
)
NOTE_MISSING = (
    "Orders from 11 to 24 August 2025 are missing, so August and the yearly totals are too low."
)
NOTE_NOT_PROFIT = "Revenue is not profit. Returns are not subtracted."
NOTE_WHOLESALE_MONTH = (
    "One wholesale order (148,400.00) is in November and Toys. Without it, November is 434,780.50 "
    "(March is then the highest month) and Toys is 334,809.50, just below Beauty."
)
NOTE_WHOLESALE_UNITS = (
    "Toys includes 400 units from one wholesale order. Without it, Toys has 970, the fewest of the "
    "five categories."
)
NOTE_LEFT_OUT = (
    "Not included: 18 orders with no items (36,519.00) and 25 items with no order (18,815.00)."
)
NOTE_CUSTOMERS = (
    "Two or more orders in 2025 that were not cancelled, even on the same day. Orders from 11 to 24 "
    "August are missing. The data cannot tell who was a first-time customer."
)


def read(path):
    return pd.read_csv(ROOT / path, dtype=str, keep_default_na=False)


orders = read("data/clean/orders.csv")
items = read("data/clean/order_items.csv")
products = read("data/clean/products.csv")
customers = read("data/clean/customers.csv")
flags = read("data/analysis/order_flags.csv")
items["quantity"] = items["quantity"].astype(int)
items["revenue"] = (items["quantity"] * items["unit_price"].astype(float)).round(2)


# ===== Ticket 01: workbook and delivery data =====
delivery = flags.merge(
    orders[["order_id", "promised_date", "delivery_date"]],
    on="order_id", how="left", validate="one_to_one",
)
for col in ["is_late", "has_return", "has_return_not_late_reason"]:
    delivery[col] = delivery[col].map({"true": True, "false": False}).astype(bool)
days = (pd.to_datetime(delivery["delivery_date"]) - pd.to_datetime(delivery["promised_date"])).dt.days
assert (delivery["is_late"] == (days >= 1)).all(), "is_late does not match the delivery dates"
delivery["days_late"] = days.where(delivery["is_late"])
delivery["city"] = delivery["city"].replace({"unknown city": "Unknown city"})

wb = xlsxwriter.Workbook(OUT)
wb.set_properties({"title": "Shop orders 2025"})

F = {
    "title": wb.add_format({"bold": True, "font_size": 18}),
    "sub": wb.add_format({"font_color": "#595959"}),
    "h2": wb.add_format({"bold": True, "font_size": 12}),
    "head": wb.add_format({"bold": True, "bottom": 1, "text_wrap": True, "valign": "bottom"}),
    "text": wb.add_format({}),
    "int": wb.add_format({"num_format": "#,##0"}),
    "pct": wb.add_format({"num_format": "0.0%"}),
    "dec": wb.add_format({"num_format": "0.00"}),
    "money": wb.add_format({"num_format": "#,##0.00"}),
    "note": wb.add_format({"text_wrap": True, "valign": "top", "font_color": "#404040",
                           "bg_color": "#F2F2F2", "border": 1, "border_color": "#D9D9D9"}),
    "input": wb.add_format({"bold": True, "bg_color": "#FFF2CC", "border": 1}),
    "card_label": wb.add_format({"bold": True, "align": "center", "font_color": "#404040",
                                 "top": 2, "top_color": DARK_BLUE}),
    "card_money": wb.add_format({"bold": True, "font_size": 24, "align": "center",
                                 "valign": "vcenter", "num_format": "#,##0.00"}),
    "card_int": wb.add_format({"bold": True, "font_size": 24, "align": "center",
                               "valign": "vcenter", "num_format": "#,##0"}),
    "card_pct": wb.add_format({"bold": True, "font_size": 36, "align": "center",
                               "valign": "vcenter", "num_format": "0.0%"}),
    "card_sub": wb.add_format({"align": "center", "font_color": "#404040"}),
}

delivery_ws = wb.add_worksheet("Delivery")
sales_ws = wb.add_worksheet("Sales")
customers_ws = wb.add_worksheet("Customers")
for ws in (delivery_ws, sales_ws, customers_ws):
    ws.write("A1", ws.get_name(), F["title"])
    ws.write("A2", "Orders dated 2025. Not refreshed.", F["sub"])
    ws.hide_gridlines(2)
    ws.set_landscape()
    ws.fit_to_pages(1, 0)
delivery_ws.activate()


def data_sheet(name, frame):
    """A hidden sheet that holds one Excel table with the same name."""
    ws = wb.add_worksheet(name)
    rows = [[None if pd.isna(v) else v for v in row] for row in frame.astype(object).values.tolist()]
    ws.add_table(0, 0, len(rows), len(frame.columns) - 1, {
        "name": name,
        "columns": [{"header": c} for c in frame.columns],
        "data": rows,
    })
    ws.set_column(0, len(frame.columns) - 1, 18)
    ws.hide()
    return ws


delivery_data = delivery[["city", "is_late", "days_late", "has_return", "has_return_not_late_reason"]]
data_sheet("data_delivery", delivery_data)


# ===== Ticket 02: sales data =====
sales = items[items["has_no_order"] != "true"].merge(
    orders[["order_id", "order_date", "status"]], on="order_id", how="left", validate="many_to_one")
assert sales["status"].notna().all(), "an item without has_no_order matches no order"
sales = sales[sales["status"] != "cancelled"].merge(
    products[["product_id", "category"]], on="product_id", how="left", validate="many_to_one")
assert sales["category"].isin(CATEGORIES).all(), "unknown product category"
sales["month"] = pd.to_datetime(sales["order_date"]).dt.month
sales["is_wholesale"] = sales["order_id"] == WHOLESALE_ORDER
sales_data = sales[["month", "category", "quantity", "revenue", "is_wholesale"]]
data_sheet("data_sales", sales_data)


# ===== Ticket 03: customer data =====
not_cancelled = orders[orders["status"] != "cancelled"]
person_of = dict(zip(customers["customer_id"], customers["person_id"]))
# An id that is not in the customer file counts as its own person.
person = not_cancelled["customer_id"].map(person_of).fillna(not_cancelled["customer_id"])
order_count = person.value_counts().sort_values().reset_index(drop=True)
data_sheet("data_customers", pd.DataFrame({"order_count": order_count}))


calc = wb.add_worksheet("calc")
calc.hide()
calc.set_column("A:A", 28)
calc.set_column("B:L", 18)


def formula(ws, row, col, text, value, fmt="text"):
    ws.write_formula(row, col, text, F[fmt], value)


def ref(row, col, sheet="calc"):
    return f"{sheet}!{xl_rowcol_to_cell(row, col, row_abs=True, col_abs=True)}"


# ===== Ticket 04: late rate and days late by city =====
def city_stats(frame):
    late = frame[frame["is_late"]]
    return {"usable": len(frame), "late": len(late), "rate": len(late) / len(frame),
            "days": float(late["days_late"].mean())}


by_city = {name: city_stats(group) for name, group in delivery.groupby("city")}
known = sorted((c for c in by_city if c != "Unknown city"), key=lambda c: -by_city[c]["rate"])
city_rows = known + ["Unknown city", "All"]
by_city["All"] = city_stats(delivery)
persons_per_city = delivery.groupby("city")["person"].nunique()

calc.write("A1", "Late rate by city (ticket 04)", F["h2"])
calc.write_row("A2", ["city", "usable orders", "late orders", "late rate", "average days late",
                      "customers", "bigger than chance?", "chart label"], F["head"])
CITY0 = 2  # zero-based row of the first city
for i, city in enumerate(city_rows):
    r, n, s = CITY0 + i, CITY0 + i + 1, by_city[city]  # n is the row number in formulas
    calc.write(r, 0, city)
    if city == "All":
        formula(calc, r, 1, "=COUNTA(data_delivery[city])", s["usable"], "int")
        formula(calc, r, 2, "=COUNTIFS(data_delivery[is_late],TRUE)", s["late"], "int")
        formula(calc, r, 4, "=AVERAGEIFS(data_delivery[days_late],data_delivery[is_late],TRUE)",
                s["days"], "dec")
    else:
        formula(calc, r, 1, f"=COUNTIFS(data_delivery[city],$A${n})", s["usable"], "int")
        formula(calc, r, 2, f"=COUNTIFS(data_delivery[city],$A${n},data_delivery[is_late],TRUE)",
                s["late"], "int")
        formula(calc, r, 4, "=AVERAGEIFS(data_delivery[days_late],data_delivery[city],"
                f"$A${n},data_delivery[is_late],TRUE)", s["days"], "dec")
    formula(calc, r, 3, f"=C{n}/B{n}", s["rate"], "pct")
    if city in known:
        calc.write(r, 5, int(persons_per_city[city]), F["int"])  # counted here, not a formula
        calc.write(r, 7, "Tanta (uncertain)" if city == "Tanta" else city)
    if city in VERDICTS:
        calc.write(r, 6, VERDICTS[city])


# ===== Ticket 05: return rates of late and on-time orders =====
calc.write("A13", "Return rate (ticket 05)", F["h2"])
calc.write_row("A14", ["group", "orders", "orders with a return", "return rate",
                       "with a return, without arrived late", "rate, without arrived late",
                       "data label"], F["head"])
RET0 = 14
returns = {}
for i, (label, is_late) in enumerate([("Late", True), ("On time", False)]):
    r, n = RET0 + i, RET0 + i + 1
    group = delivery[delivery["is_late"] == is_late]
    total, with_return = len(group), int(group["has_return"].sum())
    not_late = int(group["has_return_not_late_reason"].sum())
    returns[label] = with_return / total
    flag = "TRUE" if is_late else "FALSE"
    calc.write(r, 0, label)
    formula(calc, r, 1, f"=COUNTIFS(data_delivery[is_late],{flag})", total, "int")
    formula(calc, r, 2, f"=COUNTIFS(data_delivery[is_late],{flag},data_delivery[has_return],TRUE)",
            with_return, "int")
    formula(calc, r, 3, f"=C{n}/B{n}", with_return / total, "pct")
    formula(calc, r, 4, f"=COUNTIFS(data_delivery[is_late],{flag},"
            "data_delivery[has_return_not_late_reason],TRUE)", not_late, "int")
    formula(calc, r, 5, f"=E{n}/B{n}", not_late / total, "pct")
    formula(calc, r, 6, f'=TEXT(D{n},"0.0%")&" ("&TEXT(C{n},"#,##0")&" of "&TEXT(B{n},"#,##0")&")"',
            f"{with_return / total:.1%} ({with_return:,} of {total:,})")
calc.write("A17", "gap (points)")
formula(calc, 16, 1, "=(D15-D16)*100", (returns["Late"] - returns["On time"]) * 100, "dec")


# ===== Ticket 06: category dropdown and sales by category =====
sales_ws.set_column("A:H", 13)
sales_ws.set_column("I:I", 2)
sales_ws.set_column("J:J", 48)
sales_ws.write("A4", "Category", F["h2"])
sales_ws.write("B4", "All", F["input"])
sales_ws.data_validation("B4", {"validate": "list", "source": ["All"] + CATEGORIES,
                                "ignore_blank": False})
sales_ws.write("C4", "← choose from the list", F["sub"])
PICK = "Sales!$B$4"
ALL_CHOSEN = f'OR({PICK}="All",{PICK}="")'  # an emptied cell counts as All

by_cat = sales_data.groupby("category")[["revenue", "quantity"]].sum()
calc.write("A20", "Sales by category (ticket 06)", F["h2"])
calc.write_row("A21", ["category", "revenue", "units"], F["head"])
CAT0 = 21
for i, cat in enumerate(CATEGORIES):
    r, n = CAT0 + i, CAT0 + i + 1
    calc.write(r, 0, cat)
    formula(calc, r, 1, f"=SUMIFS(data_sales[revenue],data_sales[category],$A${n})",
            round(float(by_cat.loc[cat, "revenue"]), 2), "money")
    formula(calc, r, 2, f"=SUMIFS(data_sales[quantity],data_sales[category],$A${n})",
            int(by_cat.loc[cat, "quantity"]), "int")
total_revenue = round(float(sales_data["revenue"].sum()), 2)
total_units = int(sales_data["quantity"].sum())
calc.write("A27", "chosen: revenue")
formula(calc, 26, 1, f"=IF({ALL_CHOSEN},SUM(data_sales[revenue]),"
        f"SUMIFS(data_sales[revenue],data_sales[category],{PICK}))", total_revenue, "money")
calc.write("A28", "chosen: units")
formula(calc, 27, 1, f"=IF({ALL_CHOSEN},SUM(data_sales[quantity]),"
        f"SUMIFS(data_sales[quantity],data_sales[category],{PICK}))", total_units, "int")
toys_no_wholesale = sales_data[(sales_data["category"] == "Toys") & ~sales_data["is_wholesale"]]
calc.write("A29", "Toys revenue without wholesale")
formula(calc, 28, 1, '=SUMIFS(data_sales[revenue],data_sales[category],"Toys",'
        "data_sales[is_wholesale],FALSE)", round(float(toys_no_wholesale["revenue"].sum()), 2), "money")


# ===== Ticket 07: revenue by month =====
month_cat = (sales_data.pivot_table(index="month", columns="category", values="revenue", aggfunc="sum")
             .reindex(index=range(1, 13), columns=CATEGORIES).fillna(0))
calc.write("A32", "Revenue by month (ticket 07)", F["h2"])
calc.write_row("A33", ["month", "label", "total"] + CATEGORIES + ["chosen"], F["head"])
MONTH0 = 33
for i, label in enumerate(MONTHS):
    r, n, month = MONTH0 + i, MONTH0 + i + 1, i + 1
    total = round(float(month_cat.loc[month].sum()), 2)
    calc.write(r, 0, month)
    calc.write(r, 1, label)
    formula(calc, r, 2, f"=SUMIFS(data_sales[revenue],data_sales[month],$A${n})", total, "money")
    for j, cat in enumerate(CATEGORIES):
        column = "DEFGH"[j]
        formula(calc, r, 3 + j, f"=SUMIFS(data_sales[revenue],data_sales[month],$A${n},"
                f"data_sales[category],{column}$33)", round(float(month_cat.loc[month, cat]), 2), "money")
    formula(calc, r, 8, f"=IF({ALL_CHOSEN},C{n},INDEX(D{n}:H{n},MATCH({PICK},$D$33:$H$33,0)))",
            total, "money")
november = sales_data[(sales_data["month"] == 11) & ~sales_data["is_wholesale"]]
calc.write("A46", "November without wholesale")
formula(calc, 45, 1, "=SUMIFS(data_sales[revenue],data_sales[month],11,data_sales[is_wholesale],FALSE)",
        round(float(november["revenue"].sum()), 2), "money")


# ===== Ticket 08: repeat rate =====
came_back = int((order_count >= 2).sum())
calc.write("A49", "Repeat rate (ticket 08)", F["h2"])
calc.write("A50", "customers")
formula(calc, 49, 1, "=COUNT(data_customers[order_count])", len(order_count), "int")
calc.write("A51", "came back")
formula(calc, 50, 1, '=COUNTIFS(data_customers[order_count],">=2")', came_back, "int")
calc.write("A52", "repeat rate")
formula(calc, 51, 1, "=B51/B50", came_back / len(order_count), "pct")


# ===== Ticket 09: late rate chart and table on Delivery =====
for column, width in zip("ABCDEFG", [16, 13, 12, 12, 11, 14, 28]):
    delivery_ws.set_column(f"{column}:{column}", width)
delivery_ws.set_column("H:H", 2)
delivery_ws.set_column("I:I", 48)

CITY_LAST = CITY0 + len(known) - 1
late_chart = wb.add_chart({"type": "bar"})
late_chart.add_series({
    "name": "Late rate",
    "categories": f"=calc!$H${CITY0 + 1}:$H${CITY_LAST + 1}",
    "values": f"=calc!$D${CITY0 + 1}:$D${CITY_LAST + 1}",
    "fill": {"color": ORANGE},
    "gap": 50,
    "data_labels": {"value": True, "num_format": "0.0%", "position": "outside_end"},
})
late_chart.set_title({
    "name": "Aswan has the highest late rate (39.5%), then Tanta (24.9%). All orders: 18.1%",
    "name_font": {"size": 12, "bold": True},
})
# On a bar chart x is the value axis and y the city axis. Reversed, the first city is on top;
# the value axis then needs to cross at the last category to stay at the bottom.
late_chart.set_x_axis({"min": 0, "num_format": "0%",
                       "major_gridlines": {"visible": True, "line": {"color": "#E0E0E0"}}})
late_chart.set_y_axis({"reverse": True, "crossing": "max"})
late_chart.set_legend({"none": True})
late_chart.set_size({"width": 780, "height": 340})
late_chart.show_hidden_data()
delivery_ws.insert_chart("A4", late_chart)

TABLE_TITLE = 22  # zero-based row
delivery_ws.write(TABLE_TITLE, 0, "How often and how late, by city", F["h2"])
delivery_ws.write_row(TABLE_TITLE + 1, 0, ["City", "Usable orders", "Customers", "Late orders",
                                           "Late rate", "Average days late",
                                           "Bigger than chance?"], F["head"])
for i, city in enumerate(city_rows):
    r, src, s = TABLE_TITLE + 2 + i, CITY0 + i, by_city[city]
    formula(delivery_ws, r, 0, f"={ref(src, 0)}", city)
    formula(delivery_ws, r, 1, f"={ref(src, 1)}", s["usable"], "int")
    if city in known:
        formula(delivery_ws, r, 2, f"={ref(src, 5)}", int(persons_per_city[city]), "int")
    formula(delivery_ws, r, 3, f"={ref(src, 2)}", s["late"], "int")
    formula(delivery_ws, r, 4, f"={ref(src, 3)}", s["rate"], "pct")
    formula(delivery_ws, r, 5, f"={ref(src, 4)}", s["days"], "dec")
    if city in VERDICTS:
        formula(delivery_ws, r, 6, f"={ref(src, 6)}", VERDICTS[city])

delivery_ws.merge_range("I4:I15", NOTE_CITY, F["note"])
delivery_ws.merge_range("I17:I20", NOTE_DATES, F["note"])
delivery_ws.merge_range("I24:I26", NOTE_CAIRO, F["note"])


# ===== Ticket 10: return rate chart on Delivery =====
return_chart = wb.add_chart({"type": "bar"})
return_chart.add_series({
    "name": "Return rate",
    "categories": f"=calc!$A${RET0 + 1}:$A${RET0 + 2}",
    "values": f"=calc!$D${RET0 + 1}:$D${RET0 + 2}",
    "points": [{"fill": {"color": ORANGE}}, {"fill": {"color": GREY}}],
    "gap": 50,
    "data_labels": {"value": True, "position": "outside_end", "custom": [
        {"value": f"=calc!$G${RET0 + 1}"}, {"value": f"=calc!$G${RET0 + 2}"}]},
})
return_chart.set_title({"name": "Late orders had returns more often (23.8% against 9.8%)",
                        "name_font": {"size": 12, "bold": True}})
# Room to the right of the longer bar for its label.
return_chart.set_x_axis({"min": 0, "max": 0.35, "num_format": "0%",
                         "major_gridlines": {"visible": True, "line": {"color": "#E0E0E0"}}})
return_chart.set_y_axis({"reverse": True, "crossing": "max"})
return_chart.set_legend({"none": True})
return_chart.set_size({"width": 780, "height": 260})
return_chart.show_hidden_data()
delivery_ws.insert_chart("A34", return_chart)
delivery_ws.merge_range("I34:I39", NOTE_RETURNS, F["note"])


# ===== Ticket 11: sales by category on Sales =====
sales_ws.merge_range("A6:C6", "Revenue (EGP, with VAT)", F["card_label"])
sales_ws.merge_range("E6:G6", "Units sold", F["card_label"])
sales_ws.merge_range("A7:C8", "", F["card_money"])
sales_ws.merge_range("E7:G8", "", F["card_int"])
formula(sales_ws, 6, 0, f"={ref(26, 1)}", total_revenue, "card_money")
formula(sales_ws, 6, 4, f"={ref(27, 1)}", total_units, "card_int")
sales_ws.merge_range("J6:J8", NOTE_MISSING, F["note"])


def category_chart(top, measure, title, anchor, num_format, block_title):
    """A sorted bar chart with two series, so that the chosen category can change colour.

    Each row has its value in exactly one of the two series; the other holds 0, which
    the number format hides. `top` is the zero-based title row of the block on calc.
    """
    column = {"revenue": "B", "quantity": "C"}[measure]
    ranked = sorted(CATEGORIES, key=lambda c: -by_cat.loc[c, measure])
    calc.write(top, 10, block_title, F["h2"])
    calc.write_row(top + 1, 10, ["label", "other", "chosen"], F["head"])
    for i, cat in enumerate(ranked):
        r = top + 2 + i
        src = CAT0 + CATEGORIES.index(cat) + 1  # row number of the category on calc
        value = by_cat.loc[cat, measure]
        value = int(value) if measure == "quantity" else round(float(value), 2)
        formula(calc, r, 10, f'=IF({PICK}=$A${src},"▶ "&$A${src},$A${src})', cat)
        formula(calc, r, 11, f"=IF({PICK}=$A${src},0,${column}${src})", value)
        formula(calc, r, 12, f"=IF({PICK}=$A${src},${column}${src},0)", 0)

    first, last = top + 3, top + 7
    chart = wb.add_chart({"type": "bar"})
    for name, col, colour, extra in [("Other", "L", LIGHT_BLUE, {"overlap": 100, "gap": 50}),
                                     ("Chosen", "M", DARK_BLUE, {})]:
        chart.add_series({
            "name": name,
            "categories": f"=calc!$K${first}:$K${last}",
            "values": f"=calc!${col}${first}:${col}${last}",
            "fill": {"color": colour},
            "data_labels": {"value": True, "num_format": num_format, "position": "outside_end"},
            **extra,
        })
    chart.set_title({"name": title, "name_font": {"size": 12, "bold": True}})
    chart.set_x_axis({"min": 0, "num_format": "#,##0",
                      "major_gridlines": {"visible": True, "line": {"color": "#E0E0E0"}}})
    chart.set_y_axis({"reverse": True, "crossing": "max"})
    chart.set_legend({"none": True})
    chart.set_size({"width": 740, "height": 300})
    chart.show_hidden_data()
    sales_ws.insert_chart(anchor, chart)


# Number formats end in ";;" so that a zero (and text) shows no label.
category_chart(0, "revenue", "Electronics brings in most of the revenue", "A10",
               "#,##0;-#,##0;;", "Revenue chart (ticket 11)")
category_chart(9, "quantity", "Units sold by category", "A27",
               "#,##0;-#,##0;;", "Units chart (ticket 11)")
sales_ws.merge_range("J10:J12", NOTE_NOT_PROFIT, F["note"])
sales_ws.merge_range("J14:J18", NOTE_WHOLESALE_MONTH, F["note"])
sales_ws.merge_range("J27:J30", NOTE_WHOLESALE_UNITS, F["note"])
sales_ws.merge_range("A63:H64", NOTE_LEFT_OUT, F["note"])


# ===== Ticket 12: revenue by month on Sales =====
formula(sales_ws, 43, 0, f'="Revenue by month: "&IF({PICK}="","All",{PICK})',
        "Revenue by month: All", "h2")
line = wb.add_chart({"type": "line"})
line.add_series({
    "name": "Revenue",
    "categories": f"=calc!$B${MONTH0 + 1}:$B${MONTH0 + 12}",
    "values": f"=calc!$I${MONTH0 + 1}:$I${MONTH0 + 12}",
    "line": {"color": DARK_BLUE, "width": 2},
    "marker": {"type": "circle", "size": 6, "fill": {"color": DARK_BLUE},
               "border": {"color": DARK_BLUE}},
})
line.set_title({"none": True})
line.set_y_axis({"min": 0, "num_format": "#,##0",
                 "major_gridlines": {"visible": True, "line": {"color": "#E0E0E0"}}})
line.set_legend({"none": True})
line.set_size({"width": 740, "height": 320})
line.show_hidden_data()
sales_ws.insert_chart("A45", line)
sales_ws.merge_range("J45:J47", NOTE_MISSING, F["note"])
sales_ws.merge_range("J49:J53", NOTE_WHOLESALE_MONTH, F["note"])


# ===== Ticket 13: repeat rate on Customers =====
customers_ws.set_column("A:D", 16)
customers_ws.set_column("E:E", 2)
customers_ws.set_column("F:F", 48)
customers_ws.merge_range("A4:D4", "58.1% of customers came back in 2025", F["card_label"])
customers_ws.merge_range("A5:D7", "", F["card_pct"])
formula(customers_ws, 4, 0, f"={ref(51, 1)}", came_back / len(order_count), "card_pct")
customers_ws.merge_range("A8:D8", "", F["card_sub"])
formula(customers_ws, 7, 0,
        f'=TEXT({ref(50, 1)},"#,##0")&" of "&TEXT({ref(49, 1)},"#,##0")&" customers"',
        f"{came_back:,} of {len(order_count):,} customers", "card_sub")
customers_ws.merge_range("F4:F8", NOTE_CUSTOMERS, F["note"])

wb.close()
print(f"wrote {OUT.relative_to(ROOT)}: {len(delivery_data):,} delivery rows, "
      f"{len(sales_data):,} sales rows, {len(order_count):,} customers")
