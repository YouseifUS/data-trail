"""Check the finished package against reports/sql-report.md (ticket 16). Changes nothing.

Run from any folder, after build_dashboard.py:  python3 check_dashboard.py
Numbers are recalculated from the data INSIDE shop_orders_2025.twbx, with the rules written in
Python. This does not show how Tableau calculates or draws them. Needs xmllint.
"""
import csv
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
TWBX = HERE / "shop_orders_2025.twbx"
REPORT = HERE.parent / "reports" / "sql-report.md"
SCHEMA = HERE / "schema" / "wrapper.xsd"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
CATEGORIES = ["Electronics", "Home", "Clothing", "Toys", "Beauty"]  # column order of the report
PERSONAL = {"postal_code", "name", "first_name", "last_name", "full_name", "customer_name", "email", "phone"}
INSTANCE = re.compile(r"\[(federated\.[^\]]+)\]\.\[([^\]]+)\]")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def money(text):
    return Decimal(text.replace(",", "").replace("*", ""))


# ---- numbers from the data -------------------------------------------------------------------
def delivery_numbers(folder):
    """City -> late, usable, delivered, unusable, total days late."""
    cities = {r["customer_id"]: r["city"] for r in read_csv(folder / "customers_city.csv")}
    out = {}
    for order in read_csv(folder / "orders.csv"):
        if order["status"] != "delivered":
            continue
        city = cities.get(order["customer_id"]) or "Unknown city"
        for key in (city, "All"):
            row = out.setdefault(key, dict(late=0, usable=0, delivered=0, unusable=0, days=0))
            row["delivered"] += 1
            if not order["delivery_date"]:
                row["unusable"] += 1
                continue
            row["usable"] += 1
            days = (date.fromisoformat(order["delivery_date"]) - date.fromisoformat(order["promised_date"])).days
            if days >= 1:
                row["late"] += 1
                row["days"] += days
    return out


def sales_rows(folder):
    """One dict per item of an order that is not cancelled."""
    orders = {r["order_id"]: r for r in read_csv(folder / "orders.csv")}
    products = {r["product_id"]: r for r in read_csv(folder / "products.csv")}
    days = {r["date"] for r in read_csv(folder / "date.csv")}
    rows = []
    for item in read_csv(folder / "order_items.csv"):
        order, product = orders.get(item["order_id"]), products.get(item["product_id"])
        if not order or not product or order["order_date"] not in days or order["status"] == "cancelled":
            continue
        rows.append(dict(order_id=order["order_id"], month=int(order["order_date"][5:7]),
                         category=product["category"], units=int(item["quantity"]),
                         revenue=int(item["quantity"]) * Decimal(item["unit_price"]),
                         price=Decimal(item["unit_price"]),
                         double=order["is_possible_double_entry"] == "true"))
    return rows


def total(rows, key="revenue", **where):
    return sum(r[key] for r in rows if all(r[k] == v for k, v in where.items()))


# ---- structure of the workbook ---------------------------------------------------------------
def xsd_errors(twb_path):
    result = subprocess.run(["xmllint", "--noout", "--schema", str(SCHEMA), str(twb_path)],
                            capture_output=True, text=True)
    return "" if result.returncode == 0 else result.stderr.strip()


def reference_errors(root):
    """Names that the XSD does not check: fields, sheets, tables and columns."""
    errors = []
    fields = {}
    for source in root.find("datasources"):
        name = source.get("name")
        columns = {c.get("name")[1:-1] for c in source.findall("column")}
        physical = {m.findtext("local-name")[1:-1] for m in source.iter("metadata-record")}
        fields[name] = columns
        errors += [f"{name}: physical field {f} has no column" for f in physical - columns]
        for calc in source.findall("column/calculation"):
            errors += [f"{name}: formula uses unknown field {f}"
                       for f in re.findall(r"\[([^\]]+)\]", calc.get("formula")) if f not in columns]
        declared = {c.get("name") for c in source.findall("column-instance")}
        for node in source.findall("filter"):
            if node.get("column") not in declared:
                errors.append(f"{name}: filter on undeclared {node.get('column')}")
        for node in source.findall("style/style-rule/encoding"):
            if node.get("field") not in declared:
                errors.append(f"{name}: style on undeclared {node.get('field')}")
        tables = {r.get("name"): {c.get("name") for c in r.find("columns")}
                  for r in source.find("connection").iter("relation") if r.get("type") == "table"}
        for expression in source.iter("expression"):
            match = re.fullmatch(r"\[([^\]]+)\]\.\[([^\]]+)\]", expression.get("op"))
            if match and match[2] not in tables.get(match[1], ()):
                errors.append(f"{name}: join uses unknown column {expression.get('op')}")

    sheets = {}
    for sheet in root.find("worksheets"):
        title = sheet.get("name")
        deps = sheet.find("table/view/datasource-dependencies")
        source = deps.get("datasource")
        columns = {c.get("name")[1:-1] for c in deps.findall("column")}
        instances = {c.get("name")[1:-1] for c in deps.findall("column-instance")}
        sheets[title] = deps
        errors += [f"{title}: {f} is not in {source}" for f in columns - fields.get(source, set())]
        errors += [f"{title}: instance of undeclared field {c.get('column')}"
                   for c in deps.findall("column-instance") if c.get("column")[1:-1] not in columns]
        text = ET.tostring(sheet, encoding="unicode").replace("&lt;", "<").replace("&gt;", ">")
        errors += [f"{title}: reference to undeclared [{ds}].[{ref}]"
                   for ds, ref in INSTANCE.findall(text) if ds != source or ref not in instances]

    boards = {b.get("name") for b in root.find("dashboards")}
    for board in root.find("dashboards"):
        errors += [f"{board.get('name')}: unknown sheet {z.get('name')}"
                   for z in board.iter("zone") if z.get("name") and z.get("name") not in sheets]
    for window in root.find("windows"):
        known = sheets if window.get("class") == "worksheet" else boards
        if window.get("name") not in known:
            errors.append(f"window for unknown {window.get('name')}")
        errors += [f"{window.get('name')}: viewpoint of unknown sheet {v.get('name')}"
                   for v in window.iter("viewpoint") if v.get("name") not in sheets]
    return sorted(set(errors))


# ---- comparison with the report --------------------------------------------------------------
def report_tables(text):
    """The Q1, Q3 and Q4 tables of the SQL report."""
    def rows(heading):
        section = text.split(f"### {heading}.")[1].split("\n### ")[0]
        lines = [l for l in section.splitlines() if l.startswith("|")][2:]
        return [[c.strip().strip("*") for c in l.strip("|").split("|")] for l in lines]
    return rows("Q1"), rows("Q3"), rows("Q4")


class Checks:
    def __init__(self):
        self.failed = 0
        self.passed = 0

    def __call__(self, ok, label):
        self.passed += bool(ok)
        self.failed += not ok
        if not ok:
            print("  DIFFERS:", label)


def main():
    text = REPORT.read_text(encoding="utf-8")
    q1, q3, q4 = report_tables(text)
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        with zipfile.ZipFile(TWBX) as archive:
            names = archive.namelist()
            archive.extractall(temp)
        folder = temp / "Data"
        delivery, sales = delivery_numbers(folder), sales_rows(folder)
        everything = True

        print("Q1: late orders, late rate, average days late")
        check = Checks()
        check(len(q1) == 8 and set(r[0] for r in q1) == set(delivery), "cities in report and data")
        for city, delivered, late, rate, _, days in q1:
            got = delivery[city]
            check(got["delivered"] == int(money(delivered)), f"{city} delivered {got['delivered']} vs {delivered}")
            check(got["late"] == int(late), f"{city} late {got['late']} vs {late}")
            check(f"{100 * got['late'] / got['usable']:.1f}%" == rate, f"{city} rate vs {rate}")
            check(f"{got['days'] / got['late']:.2f}" == days, f"{city} days vs {days}")
        unusable = int(re.search(r"(\d+) delivered orders have no usable delivery date", text)[1])
        check(delivery["All"]["unusable"] == unusable, "unusable dates")
        check(delivery["All"]["usable"] == 2203, f"usable {delivery['All']['usable']} vs 2,203")
        print(f"  {check.passed} passed, {check.failed} differ. Late {delivery['All']['late']} of "
              f"{delivery['All']['usable']} usable.")
        everything &= not check.failed

        print("Q3: revenue and units by category and in total")
        check = Checks()
        check(len(q3) == 6, "six rows")
        for category, revenue, units in q3:
            where = {} if category == "All" else {"category": category}
            check(total(sales, **where) == money(revenue), f"{category} revenue {total(sales, **where)} vs {revenue}")
            check(total(sales, "units", **where) == money(units), f"{category} units vs {units}")
        print(f"  {check.passed} passed, {check.failed} differ. Revenue {total(sales):,.2f}, "
              f"units {total(sales, 'units'):,}.")
        everything &= not check.failed

        print("Q4: monthly totals, categories, November without the wholesale order")
        check = Checks()
        without = [r for r in sales if r["order_id"] != "O02396"]
        seen = []
        for row in q4:
            label, amount, _, *by_category = row
            rows_used = without if label == "Nov without wholesale" else sales
            month = MONTHS.index(label[:3]) + 1
            seen.append(label)
            check(total(rows_used, month=month) == money(amount), f"{label} total vs {amount}")
            for category, value in zip(CATEGORIES, by_category):
                check(total(rows_used, month=month, category=category) == money(value), f"{label} {category}")
        check(len(seen) == 13, f"12 months and the extra November row, got {len(seen)}")
        print(f"  {check.passed} passed, {check.failed} differ. November without wholesale "
              f"{total(without, month=11):,.2f}, Toys {total(without, month=11, category='Toys'):,.2f}.")
        everything &= not check.failed

        print("Packaged workbook")
        check = Checks()
        twbs = [n for n in names if n.endswith(".twb")]
        check(len(twbs) == 1, "exactly one .twb")
        twb = temp / twbs[0]
        errors = xsd_errors(twb)
        check(not errors, f"XSD: {errors}")
        root = ET.parse(twb).getroot()
        errors = reference_errors(root)
        check(not errors, f"references: {errors}")
        for connection in root.iter("connection"):
            if connection.get("class") == "textscan":
                directory = connection.get("directory")
                check(not Path(directory).is_absolute() and f"{directory}/{connection.get('filename')}" in names,
                      f"path {directory}/{connection.get('filename')}")
        for name in names:
            if name.endswith(".csv"):
                with open(temp / name, newline="", encoding="utf-8") as handle:
                    columns = set(next(csv.reader(handle)))
                check(not columns & PERSONAL, f"{name} has {columns & PERSONAL}")
        print(f"  {check.passed} passed, {check.failed} differ. Files: {', '.join(sorted(names))}")
        everything &= not check.failed

    print("RESULT:", "everything matches" if everything else "DIFFERENCES FOUND")
    return 0 if everything else 1


if __name__ == "__main__":
    sys.exit(main())
