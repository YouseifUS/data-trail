"""The "How to check" tests of tickets 01 to 14. One section per ticket. Changes nothing.

Run from any folder, after prepare_data.py and build_dashboard.py:  python3 check_tickets.py
The numbers come from dashboard/data/ with the rules written in Python. The workbook is read as XML
only: nothing here shows how Tableau calculates or draws it.
"""
import csv
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from check_dashboard import (delivery_numbers, read_csv, reference_errors, sales_rows, total, xsd_errors)

HERE = Path(__file__).resolve().parent
DATA, CLEAN = HERE / "data", HERE.parent / "data" / "clean"
TWB, TWBX = HERE / "shop_orders_2025.twb", HERE / "shop_orders_2025.twbx"
D = Decimal
FAILED = []


def check(ticket, ok, label):
    print(f"  [{'ok' if ok else 'FAIL'}] {label}")
    if not ok:
        FAILED.append((ticket, label))


def header(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return next(csv.reader(handle))


def source(root, caption):
    return next(s for s in root.find("datasources") if s.get("caption") == caption)


def column(root, caption, name):
    return next((c for c in source(root, caption).findall("column") if c.get("name") == f"[{name}]"), None)


def formula(root, caption, name):
    node = column(root, caption, name)
    return None if node is None or node.find("calculation") is None else node.find("calculation").get("formula")


def sheet(root, name):
    return next(s for s in root.find("worksheets") if s.get("name") == name)


def title(root, name):
    return "".join(r.text for r in sheet(root, name).find("layout-options/title").iter("run"))


def encodings(root, name, kind):
    return [e.get("column").split("].[")[1][:-1] for e in sheet(root, name).iter(kind)
            if e.get("column")]


def axis(root, name):
    return sheet(root, name).findall("table/style/style-rule[@element='axis']/encoding")


def board(root, name):
    return next(b for b in root.find("dashboards") if b.get("name") == name)


def texts(root, name):
    return ["".join(r.text for r in z.iter("run")) for z in board(root, name).iter("zone")
            if z.get("type-v2") == "text"]


def layout_ok(root, name):
    """Zones stay on the page and do not overlap."""
    boxes = [tuple(int(z.get(k)) for k in "xywh") for z in board(root, name).findall("zones/zone/zone")]
    inside = all(x >= 0 and y >= 0 and x + w <= 100001 and y + h <= 100001 for x, y, w, h in boxes)
    apart = all(a[0] + a[2] <= b[0] + 1 or b[0] + b[2] <= a[0] + 1 or a[1] + a[3] <= b[1] + 1 or
                b[1] + b[3] <= a[1] + 1 for i, a in enumerate(boxes) for b in boxes[i + 1:])
    return inside and apart


def no_filters(root, name):
    zones = all(z.get("type-v2") in (None, "text", "layout-basic") for z in board(root, name).iter("zone"))
    sheets = [z.get("name") for z in board(root, name).iter("zone") if z.get("name")]
    return zones and not any(list(sheet(root, s).iter("filter")) for s in sheets)


def sized(root, name):
    size = board(root, name).find("size")
    return (size.get("minwidth"), size.get("maxwidth"), size.get("minheight"), size.get("maxheight"),
            size.get("sizing-mode")) == ("1200", "1200", "800", "800", "fixed")


def main():
    root = ET.parse(TWB).getroot()
    delivery, sales = delivery_numbers(DATA), sales_rows(DATA)
    without = [r for r in sales if r["order_id"] != "O02396"]
    orders, items = read_csv(DATA / "orders.csv"), read_csv(DATA / "order_items.csv")
    cities = read_csv(DATA / "customers_city.csv")

    xsd = xsd_errors(TWB)
    references = reference_errors(root)
    with tempfile.TemporaryDirectory() as temp:
        broken = Path(temp) / "broken.twb"
        broken.write_bytes(TWB.read_bytes().replace(b"<datasources>", b"<datasources><nonsense />", 1))
        catches = bool(xsd_errors(broken))

    def workbook_valid(ticket):
        check(ticket, not xsd, f".twb passes twb_2026.3.0.xsd {xsd}")
        check(ticket, catches, "the validator rejects a deliberately broken copy")
        check(ticket, not references, f"every field, table and sheet reference exists {references}")

    print("Ticket 01: input files")
    names = sorted(p.name for p in DATA.iterdir())
    check("01", names == ["customers_city.csv", "date.csv", "order_items.csv", "orders.csv", "products.csv"],
          f"exactly five files: {names}")
    rows = {n: len(read_csv(DATA / f"{n}.csv")) for n in
            ["orders", "order_items", "products", "customers_city", "date"]}
    check("01", rows == dict(orders=2396, order_items=4680, products=40, customers_city=892, date=365),
          f"row counts {rows}")
    check("01", header(DATA / "customers_city.csv") == ["customer_id", "city"]
          and len({c["customer_id"] for c in cities}) == 892, "customer_id,city with 892 different ids")
    days = [r["date"] for r in read_csv(DATA / "date.csv")]
    check("01", days == [(date(2025, 1, 1) + timedelta(i)).isoformat() for i in range(365)],
          f"date.csv {days[0]} to {days[-1]}, no repeat or gap")
    check("01", all((DATA / f"{n}.csv").read_bytes() == (CLEAN / f"{n}.csv").read_bytes()
                    for n in ["orders", "order_items", "products"]), "three copies identical to data/clean/")
    check("01", not any("postal_code" in header(p) for p in DATA.iterdir()), "no postal_code column")

    print("Ticket 02: Delivery data source")
    ids = {c["customer_id"] for c in cities}
    matches = {}
    for customer in cities:
        matches.setdefault(customer["customer_id"], []).append(customer)
    joined = [(o, c) for o in orders for c in matches.get(o["customer_id"], [None])]  # left join
    unmatched = [o for o, c in joined if c is None]
    delivered = sum(o["status"] == "delivered" for o, _ in joined)
    check("02", len(joined) == 2396 and delivered == 2236, f"{len(joined):,} rows, {delivered:,} delivered")
    check("02", len(unmatched) == 10, f"{len(unmatched)} orders without a customer record are kept")
    joins = [r.get("join") for r in source(root, "Delivery").find("connection").iter("relation") if r.get("join")]
    types = [column(root, "Delivery", c).get("datatype") for c in ["order_date", "promised_date", "delivery_date"]]
    check("02", joins == ["left"] and types == ["date"] * 3, f"joins {joins}, date columns {types}")
    workbook_valid("02")

    print("Ticket 03: Sales data source")
    known = {o["order_id"] for o in orders}
    orphans = [i for i in items if i["order_id"] not in known]
    check("03", len(sales) == 4406, f"{len(sales):,} rows after joins and filter")
    check("03", len(orphans) == 25 and not {i["order_id"] for i in orphans} & {r["order_id"] for r in sales},
          f"{len(orphans)} items without an order are left out")
    filters = source(root, "Sales").findall("filter")
    members = [g.get("member") for f in filters for g in f.iter("groupfilter") if g.get("function") == "member"]
    check("03", [f.get("column") for f in filters] == ["[none:status:nk]"] and members == ['"cancelled"']
          and filters[0].find("groupfilter").get("function") == "except", "data source filter: status except cancelled")
    wanted = {"order_date": "date", "promised_date": "date", "delivery_date": "date", "date": "date",
              "quantity": "integer", "unit_price": "real"}
    check("03", all(column(root, "Sales", n).get("datatype") == t for n, t in wanted.items()), f"types {wanted}")
    joins = [r.get("join") for r in source(root, "Sales").find("connection").iter("relation") if r.get("join")]
    check("03", joins == ["inner"] * 3, f"joins {joins}")
    workbook_valid("03")

    print("Ticket 04: Delivery calculations")
    names = ["calc_late_order", "calc_usable_order", "calc_late_rate", "calc_days_late", "calc_avg_days_late",
             "calc_unusable_date", "calc_city"]
    check("04", all(formula(root, "Delivery", n) for n in names), "formulas exist: " + ", ".join(names))
    a = delivery["All"]
    rate, wrong = f"{100 * a['late'] / a['usable']:.1f}", f"{100 * a['late'] / a['delivered']:.1f}"
    check("04", (a["late"], a["usable"], rate, f"{a['days'] / a['late']:.2f}", a["unusable"]) ==
          (399, 2203, "18.1", "3.49", 33),
          f"late {a['late']}, usable {a['usable']:,}, rate {rate}% (not {wrong}%), "
          f"days {a['days'] / a['late']:.2f}, unusable {a['unusable']}")
    u = delivery["Unknown city"]
    check("04", (u["late"], u["usable"]) == (4, 23), f"Unknown city {u['late']} late of {u['usable']}")
    workbook_valid("04")

    print("Ticket 05: Sales calculations")
    names = ["calc_revenue", "calc_units", "calc_month", "calc_revenue_no_wholesale"]
    check("05", all(formula(root, "Sales", n) for n in names), "formulas exist: " + ", ".join(names))
    revenue, units = total(sales), total(sales, "units")
    check("05", (revenue, units) == (D("5928350.25"), 6234), f"revenue {revenue:,.2f}, units {units:,}")
    check("05", total(without) == D("5779950.25") and revenue - total(without) == D("148400"),
          f"without O02396 {total(without):,.2f}, {revenue - total(without):,.2f} less")
    workbook_valid("05")

    print("Ticket 06: late rate chart")
    expected = [("Aswan", 45, 114, "39.5", "3.5"), ("Tanta", 57, 229, "24.9", "3.3"),
                ("Alexandria", 77, 413, "18.6", "3.5"), ("Mansoura", 58, 359, "16.2", "3.7"),
                ("Giza", 64, 405, "15.8", "3.4"), ("Cairo", 94, 660, "14.2", "3.5"),
                ("Unknown city", 4, 23, "17.4", "2.8")]
    got = [(c, delivery[c]["late"], delivery[c]["usable"], f"{100 * delivery[c]['late'] / delivery[c]['usable']:.1f}",
            f"{delivery[c]['days'] / delivery[c]['late'] + 1e-9:.1f}") for c, *_ in expected]
    check("06", got == expected, f"bar values for {len(got)} cities")
    name = "Late rate by city"
    order = [b.text.strip('"') for b in sheet(root, name).iter("bucket")]
    check("06", order == [e[0] for e in expected], f"city order {order}")
    shown = encodings(root, name, "text")
    check("06", {"usr:calc_late_rate:qk", "sum:calc_late_order:qk", "sum:calc_usable_order:qk",
                 "usr:calc_avg_days_late:qk"} <= set(shown), "rate, late of usable and days as bar text")
    check("06", axis(root, name)[0].get("min") == "0.0", "axis starts at zero")
    check("06", title(root, name) == "Aswan and Tanta had the highest late rates in 2025", "title")
    line = next(sheet(root, name).iter("reference-line"))
    check("06", line.get("value-column").endswith("[min:calc_all_orders_rate:qk]")
          and formula(root, "Delivery", "calc_all_orders_rate").startswith("{")
          and line.get("label") == "All orders: <Value>",
          "reference line uses the all-orders rate (a table-wide calculation), labelled 'All orders: <Value>'")
    bars = [delivery[c]["late"] / delivery[c]["usable"] for c, *_ in expected]
    check("06", rate == "18.1", f"all orders {rate}%; the average of the bars would be {100 * sum(bars) / 7:.1f}%")
    check("06", "customer_id" not in ET.tostring(sheet(root, name), encoding="unicode"), "no customer_id in the sheet")
    workbook_valid("06")

    print("Ticket 07: Delivery page")
    wanted = [
        "Late = delivered at least one day after the promised date.",
        "2025 orders only. These figures do not update.",
        "33 delivered orders have no usable delivery date and are left out.",
        "Orders from 11–24 August 2025 are missing. We do not know how many of them were late.",
        "The order of Alexandria, Mansoura and Giza is not certain.",
        "We have not tested whether the differences between cities are bigger than chance. "
        "Aswan has the fewest orders of the known cities.",
        "23 delivered orders have no known city.",
        "The data does not show why orders are late, or whether another delivery company would do better.",
    ]
    zones = [z.get("name") for z in board(root, "Delivery").iter("zone") if z.get("name")]
    active = [w.get("name") for w in root.find("windows") if w.get("maximized") == "true"]
    check("07", sized(root, "Delivery") and zones == [name] and active == ["Delivery"],
          f"1200 x 800, sheet {zones}, active window {active}")
    check("07", all(t in texts(root, "Delivery") for t in wanted), f"all {len(wanted)} texts word for word")
    check("07", no_filters(root, "Delivery"), "no filter control")
    check("07", layout_ok(root, "Delivery"), "zones are on the page and do not overlap")
    workbook_valid("07")

    print("Ticket 08: total numbers")
    check("08", (revenue, units) == (D("5928350.25"), 6234), f"{revenue:,.2f} and {units:,}")
    for sheet_name, calc, fmt in [("Revenue 2025", "calc_revenue", "n#,##0.00;-#,##0.00"),
                                  ("Units sold 2025", "calc_units", "n#,##0;-#,##0")]:
        check("08", encodings(root, sheet_name, "text") == [f"sum:{calc}:qk"]
              and column(root, "Sales", calc).get("default-format") == fmt
              and not list(sheet(root, sheet_name).iter("filter")), f"{sheet_name}: SUM({calc}), {fmt}, no filter")
    workbook_valid("08")

    categories = sorted({r["category"] for r in sales})
    by_revenue = sorted(categories, key=lambda c: -total(sales, category=c))
    by_units = sorted(categories, key=lambda c: -total(sales, "units", category=c))
    print("Ticket 09: revenue by category")
    values = [(c, f"{total(sales, category=c):,.2f}") for c in by_revenue]
    check("09", values == [("Electronics", "3,666,585.50"), ("Home", "865,635.00"), ("Clothing", "575,822.75"),
                           ("Toys", "483,209.50"), ("Beauty", "337,097.50")], f"{values}")
    share = total(sales, category="Electronics") / revenue
    check("09", share > D("0.5"), f"Electronics is {100 * share:.1f}% of revenue")
    for ticket, sheet_name, calc, wanted_title in [
            ("09", "Revenue by category", "calc_revenue", "Electronics brought in more than half of revenue"),
            ("10", "Units by category", "calc_units", "How many units did each category sell?")]:
        if ticket == "10":
            workbook_valid("09")
            print("Ticket 10: units by category")
            values = [(c, total(sales, "units", category=c)) for c in by_units]
            check("10", values == [("Toys", 1370), ("Electronics", 1285), ("Home", 1218), ("Clothing", 1197),
                                   ("Beauty", 1164)], f"{values}")
        sort = next(sheet(root, sheet_name).iter("computed-sort"))
        check(ticket, sort.get("direction") == "DESC" and sort.get("using").endswith(f"[sum:{calc}:qk]"),
              f"sorted by {calc}, largest first")
        check(ticket, axis(root, sheet_name)[0].get("min") == "0.0", "axis starts at zero")
        labels = sheet(root, sheet_name).find(".//pane/style/style-rule/format[@attr='mark-labels-show']")
        check(ticket, labels.get("value") == "true" and encodings(root, sheet_name, "text") == [f"sum:{calc}:qk"],
              "value labels")
        check(ticket, title(root, sheet_name) == wanted_title, "title")
    workbook_valid("10")

    print("Ticket 11: revenue by month")
    monthly = [f"{total(sales, month=m):,.2f}" for m in range(1, 13)]
    check("11", monthly == ["535,136.25", "426,316.25", "580,463.00", "498,784.25", "445,522.50", "522,094.75",
                            "532,072.25", "326,765.00", "525,349.50", "498,929.75", "583,180.50", "453,736.25"],
          "12 monthly totals")
    best = max(range(1, 13), key=lambda m: total(without, month=m))
    check("11", total(without, month=11) == D("434780.50") and best == 3,
          f"November without O02396 {total(without, month=11):,.2f}, highest month is then {best} (March)")
    name = "Revenue by month"
    check("11", sheet(root, name).findtext("table/cols").endswith("[tmn:date:qk]"), "month of date.date across")
    check("11", all(a.get("min") == "0.0" for a in axis(root, name))
          and any(a.get("synchronized") == "true" for a in axis(root, name)), "both axes from zero, synchronized")
    warning = formula(root, "Sales", "calc_total_warning")
    value = formula(root, "Sales", "calc_total_warning_value")
    shapes = {m.findtext("bucket").strip('"'): m.get("to")
              for e in source(root, "Sales").iter("encoding") if e.get("field") == "[none:calc_total_warning:nk]"
              for m in e.findall("map")}
    orange = [p for p in sheet(root, name).iter("pane")
              if p.find("style/style-rule/format[@value='#f28e2b']") is not None]
    check("11", '"Aug incomplete"' in warning and "= 8 THEN [calc_revenue]" in value and len(orange) == 1
          and "shape" in [e.tag for e in orange[0].find("encodings")], "August: orange shape mark with text label")
    check("11", "= 11 THEN [calc_revenue_no_wholesale]" in value and len(set(shapes.values())) == 2,
          f"extra November point from revenue without wholesale; shapes {shapes}")
    check("11", title(root, name) == "How did revenue change by month?", "title")
    workbook_valid("11")

    print("Ticket 12: monthly revenue by category")
    plan = (HERE.parent / "reports" / "dashboard-plan.md").read_text(encoding="utf-8")
    table = plan.split("### Expected values by month (Q4)")[1].split("November without")[0]
    lines = [[c.strip() for c in l.strip("|").split("|")] for l in table.splitlines() if l.startswith("|")]
    order = lines[0][2:]
    same = sum(total(sales, month=m, category=c) == D(row[2 + i].replace(",", ""))
               for m, row in enumerate(lines[2:], start=1) for i, c in enumerate(order))
    check("12", same == 60, f"{same} of 60 values equal the plan's table")
    toys, toys_without = (total(r, month=11, category="Toys") for r in (sales, without))
    check("12", (toys, toys_without) == (D("170653"), D("22253")),
          f"Toys in November {toys:,.2f}, without O02396 {toys_without:,.2f}")
    name = "Category revenue by month"
    check("12", "[none:category:nk] /" in sheet(root, name).findtext("table/rows"), "one row per category")
    check("12", all(a.get("range-type") == "fixedminindependentmax" and a.get("min") == "0.0"
                    for a in axis(root, name)), "own scale per row, each from zero")
    warning = formula(root, "Sales", "calc_category_warning")
    value = formula(root, "Sales", "calc_category_warning_value")
    check("12", warning.startswith('IF MONTH([date]) = 8 THEN "Aug incomplete"'), "August mark in every row")
    check("12", 'MONTH([date]) = 11 AND [category] = "Toys" THEN [calc_revenue_no_wholesale]' in value,
          "Toys November mark without the wholesale order")
    check("12", title(root, name) == "Monthly revenue by category", "title")
    workbook_valid("12")

    print("Ticket 13: Sales page")
    wanted = [
        "2025 orders only. These figures do not update.",
        "Totals are too low: 11–24 Aug orders are missing.",
        "Orders from 11–24 August 2025 are missing, so August and the yearly totals are too low.",
        "Includes the wholesale order of 2025-11-09 (148,400.00).",
        "Toys includes a wholesale order of 148,400.00. Without it: 334,809.50, just below Beauty.",
        "Toys includes 400 units from one wholesale order, so do not read it as the most popular category.",
        "Aug is incomplete (11–24 Aug missing). Nov is highest only because of one wholesale order; "
        "without it, March is highest (580,463.00).",
        "Each category has its own scale.",
        "Revenue is not profit. It includes VAT, and returns are not subtracted. Not included: 18 orders with "
        "no items (36,519.00) and 25 items with no order (18,815.00). Included: 15 free units, and four orders "
        "that may have been entered twice (3,047.00).",
    ]
    zones = [z.get("name") for z in board(root, "Sales").iter("zone") if z.get("name")]
    check("13", sized(root, "Sales") and len(zones) == 6 and no_filters(root, "Sales"),
          f"1200 x 800, {len(zones)} sheets, no filter control")
    check("13", all(t in texts(root, "Sales") for t in wanted), f"all {len(wanted)} texts word for word")
    check("13", layout_ok(root, "Sales"), "zones are on the page and do not overlap")
    active = [w.get("name") for w in root.find("windows") if w.get("maximized") == "true"]
    check("13", active == ["Delivery"], "the workbook still opens on Delivery")
    check("13", (total(without, category="Toys"), total(sales, category="Beauty")) == (D("334809.5"), D("337097.5")),
          "Toys without O02396 334,809.50, Beauty 337,097.50")
    check("13", total(sales, "units", order_id="O02396") == 400, "400 wholesale units")
    have = {i["order_id"] for i in items}
    empty = [o for o in orders if o["status"] != "cancelled" and o["order_id"] not in have]
    check("13", (len(empty), sum(D(o["order_total"]) for o in empty)) == (18, D("36519")),
          "18 live orders without items, 36,519.00")
    check("13", (len(orphans), sum(int(i["quantity"]) * D(i["unit_price"]) for i in orphans)) == (25, D("18815")),
          "25 items without an order, 18,815.00")
    check("13", total(sales, "units", price=0) == 15, "15 free units")
    doubled = [o for o in orders if o["is_possible_double_entry"] == "true" and o["status"] != "cancelled"]
    check("13", (len(doubled), total(sales, double=True)) == (4, D("3047")),
          "4 possible double orders, 3,047.00")
    workbook_valid("13")

    print("Ticket 14: package")
    with zipfile.ZipFile(TWBX) as archive:
        names = sorted(archive.namelist())
        inside = ET.fromstring(archive.read("shop_orders_2025.twb"))
        copies = all(archive.read(f"Data/{p.name}") == p.read_bytes() for p in DATA.iterdir())
        with tempfile.TemporaryDirectory() as temp:
            packed = Path(archive.extract("shop_orders_2025.twb", temp))
            packed_errors = xsd_errors(packed)
        postal = any("postal_code" in archive.read(n).decode("utf-8").split("\n")[0]
                     for n in names if n.endswith(".csv"))
    check("14", names == sorted(["shop_orders_2025.twb"] + [f"Data/{p.name}" for p in DATA.iterdir()]) and copies,
          f"zip holds {names}")
    paths = [(c.get("directory"), c.get("filename")) for c in inside.iter("connection") if c.get("class") == "textscan"]
    check("14", all(d == "Data" and f"{d}/{f}" in names for d, f in paths), f"relative paths {paths}")
    check("14", not postal, "no postal_code column")
    check("14", not packed_errors, "packaged .twb passes the XSD")

    print("RESULT:", "all checks passed" if not FAILED else f"{len(FAILED)} FAILED: {FAILED}")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
