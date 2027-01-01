"""Check the built Power BI project against data/clean and the reports.

Usage:  python3 dashboard/check.py [--schemas CACHE_DIR]
Changes nothing in the project. Standard library only; the first run downloads
Microsoft's schemas. It cannot run DAX or Power Query: the calculations below
are Python that follows the logic of each measure and visual.
"""
import argparse
import collections
import csv
import datetime as dt
import json
import re
import sys
import tempfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from validate_schema import Validator  # noqa: E402

ROOT = HERE.parent
REPORT = HERE / "shop.Report"
MODEL = HERE / "shop.SemanticModel"
PAGES = REPORT / "definition" / "pages"

args = argparse.ArgumentParser()
args.add_argument("--schemas", default=str(Path(tempfile.gettempdir()) / "pbir-schemas"))
args = args.parse_args()

failures = []


def check(ticket, label, ok, detail=""):
    print(f"[{ticket:02d}] {'PASS' if ok else 'FAIL'}  {label}" + (f"  ({detail})" if detail else ""))
    if not ok:
        failures.append((ticket, label))


def text(path):
    return path.read_text(encoding="utf-8")


def money(x):
    return f"{x:,.2f}"


def whole(x):
    return f"{x:,}"


def rnd(x, places):
    return str(Decimal(x).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


# --- Read the built model ----------------------------------------------------
tables = {}
for path in sorted((MODEL / "definition" / "tables").glob("*.tmdl")):
    body = text(path)
    name = re.search(r"^table (\S+)", body, re.M).group(1)
    columns, measures = {}, {}
    for block in re.split(r"\n(?=\t(?:column|measure|partition) )", body):
        head = re.match(r"\t(column|measure|partition) ('[^']+'|\S+)( =)?", block)
        if not head:
            continue
        kind, obj = head.group(1), head.group(2).strip("'")
        expr = "\n".join(x.strip() for x in block.split("\n") if x.startswith("\t\t\t"))
        fmt = re.search(r"^\t\tformatString: (.+)$", block, re.M)
        dtype = re.search(r"^\t\tdataType: (.+)$", block, re.M)
        sort = re.search(r"^\t\tsortByColumn: (.+)$", block, re.M)
        entry = {"expr": expr, "format": fmt and fmt.group(1), "type": dtype and dtype.group(1),
                 "sortBy": sort and sort.group(1), "block": block}
        if kind == "column":
            columns[obj] = entry
        elif kind == "measure":
            measures[obj] = entry
        else:
            partition = block
    tables[name] = {"columns": columns, "measures": measures, "m": partition, "text": body}
all_measures = {m for t in tables.values() for m in t["measures"]}


def csv_rows(name):
    with open(ROOT / "data" / "clean" / f"{name}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load(name):
    """Apply the column selection and row filter written in the table's M code."""
    m = tables[name]["m"]
    cols = re.findall(r'"([^"]+)"', re.search(r"Table\.SelectColumns\(Headers, \{([^}]*)\}", m).group(1))
    rows = [{c: r[c] for c in cols} for r in csv_rows(name)]
    flt = re.search(r'Table\.SelectRows\(\w+, each \[(\w+)\] <> "(\w+)"\)', m)
    if flt:
        rows = [r for r in rows if r[flt.group(1)] != flt.group(2)]
    return rows, cols


data, selected = {}, {}
for name in ("orders", "order_items", "products", "customers"):
    data[name], selected[name] = load(name)

# --- Ticket 01 ---------------------------------------------------------------
expected_rows = {"orders": 2396, "order_items": 4655, "products": 40, "customers": 892}
counts = {n: len(r) for n, r in data.items()}
check(1, "row counts after the M column selection and filter", counts == expected_rows, counts)
expected_cols = {
    "orders": ["order_id", "customer_id", "order_date", "status", "promised_date", "delivery_date"],
    "order_items": ["order_item_id", "order_id", "product_id", "quantity", "unit_price", "has_no_order"],
    "products": ["product_id", "category"],
    "customers": ["customer_id", "city"],
}
for name, cols in expected_cols.items():
    sourced = [c for c, v in tables[name]["columns"].items() if "sourceColumn:" in v["block"]]
    check(1, f"{name} loads exactly the listed columns", sorted(sourced) == sorted(cols) == sorted(selected[name]))
check(1, "no table is loaded from returns.csv", "returns" not in " ".join(t["m"] for t in tables.values()))

validator = Validator(args.schemas)
json_files = sorted([HERE / "shop.pbip", *REPORT.rglob("*.json"), *REPORT.rglob("*.pbir"),
                     *MODEL.rglob("*.pbism")])
errors, versions = [], collections.Counter()
for path in json_files:
    body = json.loads(text(path))
    versions[body["$schema"].split("/fabric/")[1].replace("/schema.json", "")] += 1
    errors += [f"{path.relative_to(HERE)} {e}" for e in validator.validate(body, body["$schema"])]
check(1, f"{len(json_files)} JSON files validate against their $schema", not errors, errors[:5])
for v, n in sorted(versions.items()):
    print(f"        schema {v}  x{n}")

tmdl = sorted(MODEL.rglob("*.tmdl"))
check(1, "TMDL files are UTF-8 without BOM", all(not p.read_bytes().startswith(b"\xef\xbb\xbf")
                                              and p.read_bytes().decode("utf-8") for p in tmdl), len(tmdl))
check(1, "TMDL indentation uses tabs", not any(re.search(r"^\t* ", text(p), re.M) for p in tmdl))
tags = [t for p in tmdl for t in re.findall(r"lineageTag: (\S+)", text(p))]
check(1, "lineageTag values are unique", len(tags) == len(set(tags)), f"{len(tags)} tags")
conversions = [line for t in tables.values() for line in t["m"].split("\n")
               if "Table.TransformColumnTypes" in line]
check(1, "every type conversion names the culture en-US",
      len(conversions) == 5 and all('"en-US")' in c for c in conversions), f"{len(conversions)} conversions")
project = [HERE / "shop.pbip", *(p for d in (REPORT, MODEL) for p in d.rglob("*") if p.is_file())]
private = [p.name for p in project if re.search(r"postal_code|person_id|signup_date",
                                                  p.read_text(encoding="utf-8", errors="replace"))]
check(1, "no project file names postal_code, person_id or signup_date", not private, private)

# --- Ticket 02 ---------------------------------------------------------------
m = tables["Date"]["m"]
start = dt.date(*map(int, re.search(r"List\.Dates\(#date\((\d+), (\d+), (\d+)\)", m).groups()))
length = int(re.search(r"#date\([^)]*\), (\d+),", m).group(1))
labels = re.findall(r'"([^"]+)"', re.search(r"each \{([^}]*)\}\{\[month_number\] - 1\}", m).group(1))
days = [start + dt.timedelta(i) for i in range(length)]
month_labels = [labels[d.month - 1] for d in days]
check(2, "365 rows from 2025-01-01 to 2025-12-31",
      (len(days), str(days[0]), str(days[-1])) == (365, "2025-01-01", "2025-12-31"))
check(2, "12 different month labels", len(set(month_labels)) == 12)
check(2, "eighth label is Aug (incomplete)", labels[7] == "Aug (incomplete)")
check(2, "month_label is sorted by month_number",
      tables["Date"]["columns"]["month_label"]["sortBy"] == "month_number")

# --- Ticket 03 ---------------------------------------------------------------
rel_text = text(MODEL / "definition" / "relationships.tmdl")
rels = re.findall(r"fromColumn: (\w+)\.(\w+)\n\ttoColumn: (\w+)\.(\w+)", rel_text)
wanted = {("orders", "customer_id", "customers", "customer_id"),
          ("order_items", "order_id", "orders", "order_id"),
          ("order_items", "product_id", "products", "product_id"),
          ("orders", "order_date", "Date", "date")}
check(3, "exactly the four listed relationships", len(rels) == 4 and set(rels) == wanted)
check(3, "every relationship column exists",
      all(a in tables[t]["columns"] and b in tables[u]["columns"] for t, a, u, b in rels))
check(3, "single-direction filtering (no bothDirections, no cardinality override)",
      not re.search(r"crossFilteringBehavior|Cardinality", rel_text))
data["Date"] = [{"date": str(d)} for d in days]
unmatched = {}
for t, a, u, b in rels:
    keys = [r[b] for r in data[u]]
    check(3, f"{u}.{b} has no duplicate or empty value",
          len(keys) == len(set(keys)) and "" not in keys)
    unmatched[f"{t}.{a}"] = sum(r[a] not in set(keys) for r in data[t])
check(3, "unmatched many-side rows: 10 orders without a customer, 0 elsewhere",
      unmatched == {"orders.customer_id": 10, "order_items.order_id": 0,
                    "order_items.product_id": 0, "orders.order_date": 0}, unmatched)

# --- Ticket 04 ---------------------------------------------------------------
customers = {r["customer_id"]: r for r in data["customers"]}
for o in data["orders"]:
    o["delivery_city"] = customers.get(o["customer_id"], {}).get("city") or "Unknown city"
check(4, "delivery_city uses RELATED(customers[city]) and 'Unknown city'",
      all(s in tables["orders"]["columns"]["delivery_city"]["expr"]
          for s in ("RELATED(customers[city])", '"Unknown city"', "ISBLANK")))
delivered = [o for o in data["orders"] if o["status"] == "delivered"]
per_city = dict(collections.Counter(o["delivery_city"] for o in delivered))
check(4, "no order has an empty delivery_city", all(o["delivery_city"] for o in data["orders"]))
check(4, "delivered orders per city",
      per_city == {"Cairo": 667, "Alexandria": 419, "Giza": 410, "Mansoura": 369, "Tanta": 233,
                   "Aswan": 115, "Unknown city": 23} and len(delivered) == 2236, per_city)


# --- Ticket 05 ---------------------------------------------------------------
def days_late(o):
    return (dt.date.fromisoformat(o["delivery_date"]) - dt.date.fromisoformat(o["promised_date"])).days


def late_stats(orders, one_city):
    deliv = [o for o in orders if o["status"] == "delivered"]
    usable = [o for o in deliv if o["delivery_date"]]
    late = [o for o in usable if days_late(o) >= 1]
    left = len(deliv) - len(usable)
    possible = ""
    if one_city and deliv:
        low = Decimal(100 * len(late)) / len(deliv)
        high = Decimal(100 * (len(late) + left)) / len(deliv)
        possible = f"{rnd(low, 1)} to {rnd(high, 1)}%"
    return {"usable": len(usable), "late": len(late), "delivered": len(deliv), "left": left,
            "rate": rnd(Decimal(100 * len(late)) / len(usable), 1) + "%",
            "avg": rnd(Decimal(sum(map(days_late, late))) / len(late), 2), "range": possible}


cities = {c: late_stats([o for o in data["orders"] if o["delivery_city"] == c], True) for c in per_city}
total = late_stats(data["orders"], False)
check(5, "usable 2,203, late 399, late rate 18.1%",
      (total["usable"], total["late"], total["rate"]) == (2203, 399, "18.1%"),
      (total["usable"], total["late"], total["rate"]))
check(5, "average days late 3.49", total["avg"] == "3.49", total["avg"])
check(5, "left out 33, and 2,236 = 2,203 + 33",
      (total["left"], total["delivered"]) == (33, 2236) and total["usable"] + total["left"] == 2236)
measures = tables["orders"]["measures"]
check(5, "Possible range is guarded by HASONEVALUE on delivery_city",
      "HASONEVALUE(orders[delivery_city])" in measures["Possible range"]["expr"] and total["range"] == "")
check(5, "the four date measures exclude an empty delivery date explicitly",
      all("NOT ISBLANK(orders[delivery_date])" in measures[n]["expr"]
          for n in ("Usable orders", "Late orders", "Average days late"))
      and "ISBLANK(orders[delivery_date])" in measures["Left out"]["expr"])
check(5, "measure formats", [measures[n]["format"] for n in
      ("Usable orders", "Late orders", "Late rate", "Average days late", "Left out")]
      == ["#,0", "#,0", "0.0%", "0.00", "#,0"])


def squeeze(expr):
    return re.sub(r"\s+", "", expr)


# The Python above is only a fair copy of a measure if the DAX states the same rule.
usable_rule = 'orders[status]="delivered"&&NOTISBLANK(orders[delivery_date])'
late_rule = usable_rule + "&&INT(orders[delivery_date]-orders[promised_date])>=1"
rules = {n: squeeze(measures[n]["expr"]) for n in measures}
check(5, "DAX of the late measures states the KPI rules",
      rules["Usable orders"] == f"COUNTROWS(FILTER(orders,{usable_rule}))"
      and rules["Late orders"] == f"COUNTROWS(FILTER(orders,{late_rule}))"
      and rules["Late rate"] == "DIVIDE([Lateorders]+0,[Usableorders])"
      and rules["Average days late"]
      == f"AVERAGEX(FILTER(orders,{late_rule}),INT(orders[delivery_date]-orders[promised_date]))"
      and rules["Left out"]
      == 'COUNTROWS(FILTER(orders,orders[status]="delivered"&&ISBLANK(orders[delivery_date])))+0'
      and "Low=DIVIDE([Lateorders]+0,Delivered)" in rules["Possible range"]
      and "High=DIVIDE([Lateorders]+[Leftout],Delivered)" in rules["Possible range"])


def dax_refs():
    bad = []
    for tname, t in tables.items():
        exprs = [v["expr"] for v in t["measures"].values()]
        exprs += [v["expr"] for c, v in t["columns"].items() if c == "delivery_city"]
        for expr in exprs:
            code = re.sub(r'"[^"]*"', '""', expr)
            for table, col in re.findall(r"\b(\w+)\[([^\]]+)\]", code):
                if col not in tables.get(table, {}).get("columns", {}):
                    bad.append(f"{table}[{col}]")
            bad += [f"[{n}]" for n in re.findall(r"(?<![\w\]])\[([^\]]+)\]", code) if n not in all_measures]
            if code.count("(") != code.count(")"):
                bad.append(f"{tname}: unbalanced brackets")
    return bad


check(5, "every table, column and measure named in DAX exists", not dax_refs(), dax_refs())

# --- Ticket 06 ---------------------------------------------------------------
orders = {o["order_id"]: o for o in data["orders"]}
products = {p["product_id"]: p for p in data["products"]}
sales = [i for i in data["order_items"] if orders[i["order_id"]]["status"] != "cancelled"]


def revenue(items):
    return sum(int(i["quantity"]) * Decimal(i["unit_price"]) for i in items)


def units(items):
    return sum(int(i["quantity"]) for i in items)


by_cat = {c: [i for i in sales if products[i["product_id"]]["category"] == c]
          for c in {p["category"] for p in data["products"]}}
by_month = collections.defaultdict(list)
for i in sales:
    by_month[labels[int(orders[i["order_id"]]["order_date"][5:7]) - 1]].append(i)
check(6, "Revenue 5,928,350.25 and Units sold 6,234",
      (money(revenue(sales)), units(sales)) == ("5,928,350.25", 6234))
got = {c: (money(revenue(v)), whole(units(v))) for c, v in by_cat.items()}
check(6, "revenue and units by category", got == {
    "Electronics": ("3,666,585.50", "1,285"), "Home": ("865,635.00", "1,218"),
    "Clothing": ("575,822.75", "1,197"), "Toys": ("483,209.50", "1,370"),
    "Beauty": ("337,097.50", "1,164")})
check(6, "12 months add to the total; Aug 326,765.00, Nov 583,180.50",
      len(by_month) == 12 and sum(revenue(v) for v in by_month.values()) == revenue(sales)
      and money(revenue(by_month["Aug (incomplete)"])) == "326,765.00"
      and money(revenue(by_month["Nov"])) == "583,180.50")
kept = 'FILTER(order_items,RELATED(orders[status])<>"cancelled")'
sales_dax = {n: squeeze(v["expr"]) for n, v in tables["order_items"]["measures"].items()}
check(6, "DAX of the sales measures states the KPI rules", sales_dax == {
    "Revenue": f"SUMX({kept},order_items[quantity]*order_items[unit_price])",
    "Units sold": f"SUMX({kept},order_items[quantity])"})
check(6, "measure formats", [tables["order_items"]["measures"][n]["format"]
                              for n in ("Revenue", "Units sold")] == ["#,0.00", "#,0"])


# --- Read the built report ----------------------------------------------------
def pages():
    order = json.loads(text(PAGES / "pages.json"))["pageOrder"]
    out = []
    for name in order:
        meta = json.loads(text(PAGES / name / "page.json"))
        visuals = {p.parent.name: json.loads(text(p))
                   for p in sorted((PAGES / name).glob("visuals/*/visual.json"))}
        out.append((name, meta, visuals))
    return out


built = pages()
V = {n: v for _, _, visuals in built for n, v in visuals.items()}


def title(v):
    lit = V[v]["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"]
    return lit["expr"]["Literal"]["Value"][1:-1].replace("''", "'")


def role(v, name):
    out = []
    for p in V[v]["visual"]["query"]["queryState"][name]["projections"]:
        kind, ref = next(iter(p["field"].items()))
        out.append((kind, ref["Expression"]["SourceRef"]["Entity"], ref["Property"]))
    return out


def colour(entry):
    return entry["properties"]["fill"]["solid"]["color"]["expr"]["Literal"]["Value"][1:-1]


def field_refs(node, aliases=None):
    """Every Column/Measure reference in a visual: projections, sorts, filters, selectors."""
    aliases = dict(aliases or {})
    if isinstance(node, dict):
        for source in node.get("From", []):
            aliases[source["Name"]] = source["Entity"]
        for key, value in node.items():
            if key in ("Column", "Measure") and isinstance(value, dict) and "Property" in value:
                src = value["Expression"]["SourceRef"]
                yield key, src.get("Entity") or aliases[src["Source"]], value["Property"]
            yield from field_refs(value, aliases)
    elif isinstance(node, list):
        for item in node:
            yield from field_refs(item, aliases)


def refs_ok(names):
    bad = [(n, k, t, p) for n in names for k, t, p in field_refs(V[n])
           if p not in tables.get(t, {}).get("columns" if k == "Column" else "measures", {})]
    return not bad, bad


def notes_on(page):
    out = []
    for v in dict((n, vs) for n, _, vs in built)[page].values():
        if v["visual"]["visualType"] == "textbox":
            for p in v["visual"]["objects"]["general"][0]["properties"]["paragraphs"]:
                out += [r["value"] for r in p["textRuns"]]
    return out


plan = text(ROOT / "reports" / "dashboard-plan.md")
plan_notes = [m.group(1) for m in re.finditer(
    r'^\d+\. \*\*[^*]+:\*\* "(.+)"$', plan.split("## Visible notes and limits")[1].split("\n## ")[0], re.M)]


def layout_ok(page):
    meta, visuals = next((m, v) for n, m, v in built if n == page)
    boxes = [(n, v["position"]) for n, v in visuals.items()]
    bad = [n for n, p in boxes if p["x"] < 0 or p["y"] < 0
           or p["x"] + p["width"] > meta["width"] or p["y"] + p["height"] > meta["height"]]
    for i, (a, p) in enumerate(boxes):
        for b, q in boxes[i + 1:]:
            if (p["x"] < q["x"] + q["width"] and q["x"] < p["x"] + p["width"]
                    and p["y"] < q["y"] + q["height"] and q["y"] < p["y"] + p["height"]):
                bad.append(f"{a} overlaps {b}")
    return not bad, bad


def sorting(v):
    s = V[v]["visual"]["query"]["sortDefinition"]["sort"][0]
    return next(iter(s["field"].values()))["Property"], s["direction"]


# --- Ticket 07 ---------------------------------------------------------------
excluded = [x["Literal"]["Value"][1:-1] for f in V["late_rate_chart"]["filterConfig"]["filters"]
            for w in f["filter"]["Where"]
            for row in w["Condition"]["Not"]["Expression"]["In"]["Values"] for x in row]
chart = sorted(((c, s) for c, s in cities.items() if c not in excluded),
               key=lambda x: -x[1]["late"] / x[1]["usable"])
check(7, "chart data and order, without Unknown city",
      [(c, s["rate"]) for c, s in chart] == [("Aswan", "39.5%"), ("Tanta", "24.9%"), ("Alexandria", "18.6%"),
                                            ("Mansoura", "16.2%"), ("Giza", "15.8%"), ("Cairo", "14.2%")]
      and sorting("late_rate_chart") == ("Late rate", "Descending"))
check(7, "chart fields, colour, data labels and zero axis",
      role("late_rate_chart", "Category") == [("Column", "orders", "delivery_city")]
      and role("late_rate_chart", "Y") == [("Measure", "orders", "Late rate")]
      and colour(V["late_rate_chart"]["visual"]["objects"]["dataPoint"][0]) == "#555555"
      and V["late_rate_chart"]["visual"]["objects"]["labels"][0]["properties"]["show"]["expr"]["Literal"]["Value"] == "true"
      and V["late_rate_chart"]["visual"]["objects"]["valueAxis"][0]["properties"]["start"]["expr"]["Literal"]["Value"] == "0D")
check(7, "card shows 18.1%, 399, 2,203 and has no filter",
      [p for _, _, p in role("late_rate_card", "Data")] == ["Late rate", "Late orders", "Usable orders"]
      and "filterConfig" not in V["late_rate_card"]
      and (total["rate"], total["late"], total["usable"]) == ("18.1%", 399, 2203))
check(7, "page and visual titles",
      built[0][1]["displayName"] == "Delivery: late rate is highest in Aswan, then Tanta"
      and title("late_rate_chart") == "Late rate by city, 2025: Aswan and Tanta are highest"
      and title("late_rate_card") == "Late rate, 2025")
ok, bad = refs_ok(["late_rate_chart", "late_rate_card"])
check(7, "every field in chart and card exists", ok, bad)
check(7, "notes 1 and 2 word for word", all(n in notes_on("delivery") for n in plan_notes[0:2]))
delivery_visuals = built[0][2]
check(7, "chart is the largest visual on the delivery page", max(
    delivery_visuals, key=lambda n: delivery_visuals[n]["position"]["width"]
    * delivery_visuals[n]["position"]["height"]) == "late_rate_chart")
check(7, "delivery page: nothing overlaps or leaves the page", *layout_ok("delivery"))
check(7, "no slicer", not any("slicer" in v["visual"]["visualType"].lower() for v in V.values()))

# --- Ticket 08 ---------------------------------------------------------------
want = {  # usable, late, rate, range, average, left out
    "Aswan": (114, 45, "39.5%", "39.1 to 40.0%", "3.53", 1),
    "Tanta": (229, 57, "24.9%", "24.5 to 26.2%", "3.30", 4),
    "Alexandria": (413, 77, "18.6%", "18.4 to 19.8%", "3.49", 6),
    "Unknown city": (23, 4, "17.4%", "17.4 to 17.4%", "2.75", 0),
    "Mansoura": (359, 58, "16.2%", "15.7 to 18.4%", "3.72", 10),
    "Giza": (405, 64, "15.8%", "15.6 to 16.8%", "3.41", 5),
    "Cairo": (660, 94, "14.2%", "14.1 to 15.1%", "3.54", 7),
}


def row(s):
    return (s["usable"], s["late"], s["rate"], s["range"], s["avg"], s["left"])


ordered = sorted(cities, key=lambda c: -cities[c]["late"] / cities[c]["usable"])
check(8, "table rows and order", {c: row(s) for c, s in cities.items()} == want and ordered == list(want))
check(8, "total row", row(total) == (2203, 399, "18.1%", "", "3.49", 33))
check(8, "columns and sort", [p for _, _, p in role("city_table", "Values")] ==
      ["delivery_city", "Usable orders", "Late orders", "Late rate", "Possible range",
       "Average days late", "Left out"] and sorting("city_table") == ("Late rate", "Descending"))
check(8, "title", title("city_table") == "How often and how late, by city")
ok, bad = refs_ok(["city_table"])
check(8, "every field in the table exists", ok, bad)
check(8, "notes 3 and 4 word for word", all(n in notes_on("delivery") for n in plan_notes[2:4]))
check(8, "delivery page: nothing overlaps or leaves the page", *layout_ok("delivery"))

# --- Ticket 09 ---------------------------------------------------------------
PALETTE = {"Electronics": "#0072B2", "Home": "#009E73", "Clothing": "#CC79A7",
           "Toys": "#E69F00", "Beauty": "#56B4E9"}


def palette(v):
    return {e["selector"]["data"][0]["scopeId"]["Comparison"]["Right"]["Literal"]["Value"][1:-1]: colour(e)
            for e in V[v]["visual"]["objects"]["dataPoint"]}


check(9, "table data and total", got["Electronics"][0] == "3,666,585.50"
      and [c for c in sorted(by_cat, key=lambda c: -revenue(by_cat[c]))] == list(PALETTE)
      and (money(revenue(sales)), units(sales)) == ("5,928,350.25", 6234))
whole_order = [i for i in sales if i["order_id"] == "O02396"]
toys_without = revenue(by_cat["Toys"]) - revenue(whole_order)
have_items = {i["order_id"] for i in data["order_items"]}
empty = [o for o in csv_rows("orders") if o["status"] != "cancelled" and o["order_id"] not in have_items]
orphan = [i for i in csv_rows("order_items") if i["has_no_order"] == "true"]
numbers = (money(revenue(whole_order)), units(whole_order), money(toys_without), len(empty),
           money(sum(Decimal(o["order_total"]) for o in empty)), len(orphan), money(revenue(orphan)))
check(9, "numbers in the table note", numbers == (
    "148,400.00", 400, "334,809.50", 18, "36,519.00", 25, "18,815.00")
    and toys_without < revenue(by_cat["Beauty"]), numbers)
check(9, "category colours", palette("category_chart") == PALETTE)
check(9, "fields, sort, labels in full, zero axis",
      role("category_chart", "Category") == [("Column", "products", "category")]
      and role("category_chart", "Y") == [("Measure", "order_items", "Revenue")]
      and [p for _, _, p in role("category_table", "Values")] == ["category", "Revenue", "Units sold"]
      and sorting("category_chart") == ("Revenue", "Descending")
      and V["category_chart"]["visual"]["objects"]["labels"][0]["properties"]["labelDisplayUnits"]["expr"]["Literal"]["Value"] == "1D"
      and V["category_chart"]["visual"]["objects"]["valueAxis"][0]["properties"]["start"]["expr"]["Literal"]["Value"] == "0D")
check(9, "titles", title("category_chart") == "Electronics brought in the most revenue in 2025"
      and title("category_table") == "Revenue and units by category"
      and built[1][1]["displayName"] == "Sales: Electronics brought in the most revenue")
ok, bad = refs_ok(["category_chart", "category_table"])
check(9, "every field exists", ok, bad)
check(9, "notes 5 and 6 word for word", all(n in notes_on("sales") for n in plan_notes[4:6]))
check(9, "sales page: nothing overlaps or leaves the page", *layout_ok("sales"))


# --- Ticket 10 ---------------------------------------------------------------
def md_table(source, heading):
    section = source.split(heading, 1)[1].split("\n##", 1)[0]
    rows = [[c.strip().strip("*") for c in line.strip().strip("|").split("|")]
            for line in section.split("\n") if line.startswith("|")]
    return rows[0], rows[2:]


def month_matrix():
    out = {}
    for label in labels:
        items = by_month[label]
        cats = {c: money(revenue([i for i in items if products[i["product_id"]]["category"] == c]))
                for c in PALETTE}
        out[label] = {"Total": money(revenue(items)), **cats}
    return out


months = month_matrix()
head, rows = md_table(plan, "### Expected values for Q4")
plan_months = {r[0]: dict(zip(head[1:], r[1:])) for r in rows}
check(10, "12 monthly totals", [months[x]["Total"] for x in labels] == [
    "535,136.25", "426,316.25", "580,463.00", "498,784.25", "445,522.50", "522,094.75",
    "532,072.25", "326,765.00", "525,349.50", "498,929.75", "583,180.50", "453,736.25"])
check(10, "month by category equals all 60 values in the plan",
      sum(months[x][c] == plan_months[x][c] for x in labels for c in PALETTE) == 60)
without = {x: revenue(by_month[x]) - (revenue(whole_order) if x == "Nov" else 0) for x in labels}
check(10, "November without wholesale 434,780.50; March is then highest",
      money(without["Nov"]) == "434,780.50" and max(without, key=without.get) == "Mar")
check(10, "fields: month label, Revenue, small multiples by category",
      role("month_chart", "Category") == role("month_category_chart", "Category") == [("Column", "Date", "month_label")]
      and role("month_chart", "Y") == role("month_category_chart", "Y") == [("Measure", "order_items", "Revenue")]
      and role("month_category_chart", "Rows") == role("month_category_chart", "Series")
      == [("Column", "products", "category")])
check(10, "months sorted by month, not by value",
      sorting("month_chart") == sorting("month_category_chart") == ("month_label", "Ascending"))
check(10, "colours, data labels, zero axes",
      colour(V["month_chart"]["visual"]["objects"]["dataPoint"][0]) == "#333333"
      and palette("month_category_chart") == PALETTE
      and all(V[v]["visual"]["objects"]["valueAxis"][0]["properties"]["start"]["expr"]["Literal"]["Value"] == "0D"
              and V[v]["visual"]["objects"]["labels"][0]["properties"]["labelDisplayUnits"]["expr"]["Literal"]["Value"] == "1D"
              for v in ("month_chart", "month_category_chart")))
check(10, "titles", title("month_chart") == "Revenue by month, 2025 (August is incomplete)"
      and title("month_category_chart") == "Revenue by month for each category")
ok, bad = refs_ok(["month_chart", "month_category_chart"])
check(10, "every field exists", ok, bad)
check(10, "notes 7 and 8 word for word", all(n in notes_on("sales") for n in plan_notes[6:8]))
check(10, "sales page: nothing overlaps or leaves the page", *layout_ok("sales"))

# --- Ticket 11 ---------------------------------------------------------------
readme_path = HERE / "README.md"
if readme_path.exists():
    readme = text(readme_path)
    flat = " ".join(readme.split())
    required = ["Power BI Desktop", "current release", "data/clean", "short path", "postal codes",
                "shop.pbip", "DataFolder", "Refresh", "save", "overlap", "clicking", "August",
                "July", "September", "39.5%", "45 of 114", "24.9%", "18.1%", "5,928,350.25",
                "6,234", "583,180.50", "Small multiples"]
    missing = [r for r in required if r.lower() not in flat.lower()]
    check(11, "README has the items of the ticket", not missing, missing)
    named = re.findall(r"`([^`]+)`", readme)
    known = set(all_measures) | {c for t in tables.values() for c in t["columns"]} | set(tables) | {"DataFolder"}
    # Paths starting with C:\ are examples of a folder on the owners' PC, not project files.
    unknown = [n for n in named if n not in known and not n.startswith("C:\\")
               and not (ROOT / n).exists() and not (HERE / n).exists()
               and n not in ("python3 dashboard/build.py", "python3 dashboard/check.py")]
    check(11, "every file, parameter and field name in backticks exists", not unknown, unknown)
else:
    check(11, "dashboard/README.md exists", False)

# --- Ticket 12 ---------------------------------------------------------------
report = text(ROOT / "reports" / "sql-report.md")
head, rows = md_table(report, "### Q1.")
match = []
for r in rows:
    city, deliv_n, late_n, rate, possible, avg = r
    s = total if city == "All" else cities[city]
    expected_range = "" if not possible else (
        possible if " to " in possible else f"{possible[:-1]} to {possible}")
    match.append((int(deliv_n.replace(",", "")) == s["usable"] + s["left"], int(late_n) == s["late"],
                  rate == s["rate"], expected_range == s["range"], avg == s["avg"]))
check(12, "Q1 matches the SQL report: six cities, Unknown city and total",
      len(match) == 8 and all(map(all, match)), f"{sum(map(sum, match))} of {len(match) * 5} values")
head, rows = md_table(plan, "### Expected values for Q1")
plan_q1 = {r[0]: (int(r[1].replace(",", "")), int(r[6])) for r in rows}
check(12, "usable and left out per city match the plan",
      all(plan_q1[c] == (s["usable"], s["left"]) for c, s in [*cities.items(), ("All", total)]))
head, rows = md_table(report, "### Q3.")
q3 = {r[0]: (r[1], r[2]) for r in rows}
check(12, "Q3 matches the SQL report: five categories and total",
      q3 == {**got, "All": (money(revenue(sales)), whole(units(sales)))})
head, rows = md_table(report, "### Q4.")
bad, compared = [], 0
for r in rows:
    record = dict(zip(head, r))
    label = record["Month"]
    if label == "Nov without wholesale":
        mine = {"Total": money(without["Nov"]), "Toys": money(
            revenue([i for i in by_month["Nov"] if products[i["product_id"]]["category"] == "Toys"
                     and i["order_id"] != "O02396"]))}
    else:
        mine = months[label]
    for key, value in mine.items():
        compared += 1
        if record[key] != value:
            bad.append((label, key, record[key], value))
check(12, "Q4 matches the SQL report: 12 months by category and total", not bad, f"{compared} values {bad[:3]}")
all_names = list(V)
ok, bad = refs_ok(all_names)
check(12, "every field in every visual exists", ok, bad)
check(12, "two pages, Delivery then Sales",
      [m["displayName"].split(":")[0] for _, m, _ in built] == ["Delivery", "Sales"])
on_pages = notes_on("delivery") + notes_on("sales")
check(12, "all eight notes of the plan, word for word",
      len(plan_notes) == 8 and sorted(on_pages) == sorted(plan_notes))

print(f"\n{len(failures)} failed" + (f": {failures}" if failures else ""))
sys.exit(1 if failures else 0)
