"""Check dashboard/shop_orders_2025.xlsx without opening Excel.

Run from any folder:  .venv/bin/python dashboard/check_dashboard.py

1. Recalculates every number from data/clean/ and data/analysis/ (not from the
   workbook's data sheets, and without using the build script).
2. Works out every formula in the workbook with a small evaluator of its own, for
   each dropdown choice, and compares the results with (1) and with the cached values.
3. Reads the charts from the file's XML.
4. Compares with the tables in reports/, and searches the file for personal data.

The evaluator covers only the functions this workbook uses. It is not Excel: it
cannot show that Excel opens the file or how the pages look.
Sections are numbered after the tickets in tickets/dashboard/.
"""
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import openpyxl
import pandas as pd
from openpyxl.formula.tokenizer import Token, Tokenizer
from openpyxl.utils.cell import range_boundaries, get_column_letter

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "dashboard" / "shop_orders_2025.xlsx"
CATS = ["Electronics", "Home", "Clothing", "Toys", "Beauty"]
CHOICES = ["All"] + CATS
CITIES = ["Aswan", "Tanta", "Alexandria", "Mansoura", "Giza", "Cairo"]
ERRORS = ("#REF!", "#NAME?", "#VALUE!", "#N/A", "#DIV/0!", "#NUM!", "#NULL!")

results = []


def check(ticket, what, ok, detail=""):
    results.append((ticket, bool(ok)))
    print(f"[{ticket}] {'PASS' if ok else 'FAIL'}  {what}" + (f"  -> {detail}" if detail else ""))


def same(a, b, tol=0.005):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= tol
    return a == b


# ---------- 1. Recalculate from the source files ----------
def read(path):
    return pd.read_csv(ROOT / path, dtype=str, keep_default_na=False)


o, it, pr = read("data/clean/orders.csv"), read("data/clean/order_items.csv"), read("data/clean/products.csv")
cu, ret, fl = read("data/clean/customers.csv"), read("data/clean/returns.csv"), read("data/analysis/order_flags.csv")
pid = dict(zip(cu.customer_id, cu.person_id))
city_of = dict(zip(cu.customer_id, cu.city))
it["q"] = it.quantity.astype(int)
it["rev"] = it.q * it.unit_price.astype(float)

u = o[(o.status == "delivered") & (o.delivery_date_issue == "")].copy()
u["days"] = (pd.to_datetime(u.delivery_date) - pd.to_datetime(u.promised_date)).dt.days
u["late"] = u.days >= 1
u["city"] = u.customer_id.map(city_of).fillna("").replace("", "Unknown city")
u["person"] = u.customer_id.map(pid).fillna(u.customer_id)
item_order = dict(zip(it.order_item_id, it.order_id))
returned = set(ret.order_item_id.map(item_order))
returned_not_late = set(ret[ret.reason != "arrived late"].order_item_id.map(item_order))
u["ret"] = u.order_id.isin(returned)
u["ret_nl"] = u.order_id.isin(returned_not_late)


def city_row(frame):
    return (len(frame), int(frame.late.sum()), frame.late.mean(), frame[frame.late].days.mean())


CITY = {c: city_row(u[u.city == c]) for c in CITIES + ["Unknown city"]}
CITY["All"] = city_row(u)
PEOPLE = {c: u[u.city == c].person.nunique() for c in CITIES}
RET = {name: (len(g), int(g.ret.sum()), int(g.ret_nl.sum())) for name, g in
       (("Late", u[u.late]), ("On time", u[~u.late]))}
s = it[it.has_no_order != "true"].merge(o[["order_id", "status", "order_date"]], on="order_id")
s = s[s.status != "cancelled"].merge(pr[["product_id", "category"]], on="product_id")
s["month"] = pd.to_datetime(s.order_date).dt.month
REV = {c: s[s.category == c].rev.sum() for c in CATS}
UNITS = {c: int(s[s.category == c].q.sum()) for c in CATS}
REV["All"], UNITS["All"] = s.rev.sum(), int(s.q.sum())
MONTH = {(m, c): s[(s.month == m) & (s.category == c)].rev.sum() for m in range(1, 13) for c in CATS}
MONTH.update({(m, "All"): s[s.month == m].rev.sum() for m in range(1, 13)})
whole = s[s.order_id == "O02396"]
TOYS_NW = REV["Toys"] - whole.rev.sum()
NOV_NW = MONTH[(11, "All")] - whole.rev.sum()
nc = o[o.status != "cancelled"]
counts = nc.customer_id.map(pid).fillna(nc.customer_id).value_counts()
PERSONS, BACK = len(counts), int((counts >= 2).sum())
no_items = o[(~o.order_id.isin(it.order_id)) & (o.status != "cancelled")]
no_order = it[it.has_no_order == "true"]

# ---------- the workbook ----------
wf = openpyxl.load_workbook(BOOK, data_only=False)
wv = openpyxl.load_workbook(BOOK, data_only=True)

TABLES = {}
for ws in wf.worksheets:
    for table in ws.tables.values():
        c1, r1, c2, r2 = range_boundaries(table.ref)
        for col in range(c1, c2 + 1):
            TABLES[(table.name, ws.cell(r1, col).value)] = (ws.title, col, r1 + 1, r2)


def table_column(table, column):
    sheet, col, first, last = TABLES[(table, column)]
    return [wf[sheet].cell(r, col).value for r in range(first, last + 1)]


# ---------- 2. A small formula evaluator ----------
class Err:
    pass


ERR = Err()


class V:
    """A value inside a formula: Python operators stand for Excel operators."""

    def __init__(self, x):
        self.x = x

    def _num(self, other, op):
        a, b = self.x or 0, other.x or 0
        return V(ERR) if ERR in (a, b) or (op == "/" and b == 0) else V(
            {"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a / b}[op]())

    def __add__(self, o):
        return self._num(o, "+")

    def __sub__(self, o):
        return self._num(o, "-")

    def __mul__(self, o):
        return self._num(o, "*")

    def __truediv__(self, o):
        return self._num(o, "/")

    def __or__(self, o):  # Excel &
        return V(ERR) if ERR in (self.x, o.x) else V(text_of(self.x) + text_of(o.x))

    def __eq__(self, o):
        return V((self.x if self.x is not None else "") == (o.x if o.x is not None else ""))

    def __ne__(self, o):
        return V(not self.__eq__(o).x)


def text_of(x):
    return "" if x is None else str(x)


def flat(args):
    for a in args:
        yield from (a.x if isinstance(a.x, list) else [a.x])


def numbers(values):
    return [v for v in values if isinstance(v, (int, float)) and not isinstance(v, bool)]


def matches(value, criterion):
    if isinstance(criterion, str) and criterion.startswith(">="):
        return isinstance(value, (int, float)) and value >= float(criterion[2:])
    if isinstance(criterion, bool) or isinstance(value, bool):
        return value is criterion
    if isinstance(criterion, str):
        return isinstance(value, str) and value.lower() == criterion.lower()
    return value == criterion


def keep(pairs):
    ranges = [(pairs[i].x, pairs[i + 1].x) for i in range(0, len(pairs), 2)]
    return [i for i in range(len(ranges[0][0])) if all(matches(r[i], c) for r, c in ranges)]


def xl_text(value, fmt):
    return V({"0.0%": f"{value.x:.1%}", "#,##0": f"{value.x:,.0f}"}[fmt.x])


def index_(rng, pos):
    return V(ERR) if pos.x is ERR else V(rng.x[int(pos.x) - 1])


def match_(value, rng, _type):
    return V(rng.x.index(value.x) + 1) if value.x in rng.x else V(ERR)


FUNCS = {
    "COUNTIFS": lambda *a: V(len(keep(a))),
    "SUMIFS": lambda total, *a: V(sum(numbers(total.x[i] for i in keep(a)))),
    "AVERAGEIFS": lambda total, *a: (lambda n: V(sum(n) / len(n)) if n else V(ERR))(
        numbers(total.x[i] for i in keep(a))),
    "SUM": lambda *a: V(sum(numbers(flat(a)))),
    "COUNT": lambda *a: V(len(numbers(flat(a)))),
    "COUNTA": lambda *a: V(sum(v is not None for v in flat(a))),
    "IF": lambda c, a, b: a if c.x else b,
    "OR": lambda *a: V(any(flat(a))),
    "INDEX": index_,
    "MATCH": match_,
    "TEXT": xl_text,
}


def translate(formula):
    out = []
    for t in Tokenizer(formula).items:
        if t.type == Token.OPERAND:
            if t.subtype == Token.RANGE:
                out.append(f"ref({t.value!r})")
            elif t.subtype == Token.NUMBER:
                out.append(f"V({float(t.value)})")
            elif t.subtype == Token.TEXT:
                literal = t.value[1:-1].replace('""', '"')
                out.append(f"V({literal!r})")
            elif t.subtype == Token.LOGICAL:
                out.append(f"V({t.value.upper() == 'TRUE'})")
            else:
                raise ValueError(f"operand {t.value} in {formula}")
        elif t.type == Token.FUNC:
            out.append(f"F[{t.value[:-1]!r}](" if t.subtype == Token.OPEN else ")")
        elif t.type == Token.PAREN:
            out.append(t.value)
        elif t.type == Token.SEP:
            out.append(",")
        elif t.type == Token.OP_IN:
            out.append({"=": "==", "<>": "!=", "&": "|"}.get(t.value, t.value))
        elif t.type != Token.WSPACE:
            raise ValueError(f"token {t.value} in {formula}")
    return "".join(out)


class Calc:
    """Values of the workbook's cells for one dropdown choice."""

    def __init__(self, choice):
        self.memo = {("Sales", "B4"): choice}

    def cell(self, sheet, address):
        key = (sheet, address)
        if key not in self.memo:
            value = wf[sheet][address].value
            if isinstance(value, str) and value.startswith("="):
                value = eval(translate(value), {"V": V, "F": FUNCS,  # only our own workbook
                                                "ref": lambda r: self.ref(sheet, r)}).x
            self.memo[key] = value
        return self.memo[key]

    def ref(self, sheet, text):
        table = re.fullmatch(r"(\w+)\[(\w+)\]", text)
        if table:
            return V(table_column(*table.groups()))
        if "!" in text:
            sheet, text = text.split("!")
            sheet = sheet.strip("'")
        text = text.replace("$", "")
        if ":" not in text:
            return V(self.cell(sheet, text))
        c1, r1, c2, r2 = range_boundaries(text)
        return V([self.cell(sheet, f"{get_column_letter(c)}{r}")
                  for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)])

    def values(self, sheet, rng):
        return self.ref(sheet, rng).x


BOOKS = {choice: Calc(choice) for choice in CHOICES}
A = BOOKS["All"]
FORMULAS = [(ws.title, c.coordinate, c.value) for ws in wf.worksheets for row in ws.iter_rows()
            for c in row if isinstance(c.value, str) and c.value.startswith("=")]


def row_is(values, expected):
    return all(same(a, b) for a, b in zip(values, expected)) and len(values) == len(expected)


# ---------- 3. Charts from the XML ----------
NS = {"c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
z = zipfile.ZipFile(BOOK)
CHARTS = {}
for name in sorted(n for n in z.namelist() if re.fullmatch(r"xl/charts/chart\d+\.xml", n)):
    root = ET.fromstring(z.read(name))
    title = "".join(t.text or "" for t in root.findall("c:chart/c:title//a:t", NS))
    series = []
    for ser in root.findall(".//c:ser", NS):
        cat, val = ser.find("c:cat//c:f", NS).text, ser.find("c:val//c:f", NS).text
        series.append({
            "cat": cat, "val": val,
            "cat_cache": [p.findtext("c:v", namespaces=NS) for p in ser.findall("c:cat//c:pt", NS)],
            "val_cache": [float(p.findtext("c:v", namespaces=NS)) for p in ser.findall("c:val//c:pt", NS)],
            "fill": [e.get("val") for e in ser.findall("c:spPr/a:solidFill/a:srgbClr", NS)],
            "points": [e.get("val") for e in ser.findall("c:dPt/c:spPr/a:solidFill/a:srgbClr", NS)],
            "line": [e.get("val") for e in ser.findall("c:spPr/a:ln/a:solidFill/a:srgbClr", NS)],
            "label_refs": [e.text for e in ser.findall("c:dLbls/c:dLbl//c:f", NS)],
            "label_cache": [e.text for e in ser.findall("c:dLbls/c:dLbl//c:strCache//c:v", NS)],
        })

    def scaling(tag, what):
        node = root.find(f".//c:{tag}/c:scaling/c:{what}", NS)
        return None if node is None else node.get("val")

    crosses = root.find(".//c:valAx/c:crosses", NS)
    visible = root.find("c:chart/c:plotVisOnly", NS)
    CHARTS[name] = {"title": title, "series": series, "min": scaling("valAx", "min"),
                    "orientation": scaling("catAx", "orientation"),
                    "crosses": None if crosses is None else crosses.get("val"),
                    # XlsxWriter's show_hidden_data() leaves the element out altogether.
                    "plot_hidden": visible is None or visible.get("val") == "0",
                    "bar": root.find(".//c:barDir", NS) is not None}


def chart_titled(start):
    found = [c for c in CHARTS.values() if c["title"].startswith(start)]
    return found[0] if found else None


def series_values(calc, ref_text):
    sheet, rng = ref_text.lstrip("=").split("!")
    values = calc.values(sheet, rng)
    return values if isinstance(values, list) else [values]  # one cell


def texts(sheet):
    return [c.value for row in wv[sheet].iter_rows() for c in row if isinstance(c.value, str)]


# ===== Ticket 01 =====
rows = list(zip(*(table_column("data_delivery", c) for c in
                  ["city", "is_late", "days_late", "has_return", "has_return_not_late_reason"])))
headers = [c.value for c in wf["data_delivery"][1]]
check("01", "data_delivery: 2,203 rows, exactly the five columns",
      len(rows) == 2203 and headers == ["city", "is_late", "days_late", "has_return", "has_return_not_late_reason"],
      f"{len(rows)} rows, {headers}")
late_days = [r[2] for r in rows if r[1] is True]
on_days = [r[2] for r in rows if r[1] is False]
check("01", "399 late; days_late filled on those only; average 3.49",
      len(late_days) == 399 and None not in late_days and len(on_days) == 1804
      and set(on_days) == {None} and round(sum(late_days) / len(late_days), 2) == 3.49,
      f"{len(late_days)} late, {len(on_days)} on time, average {sum(late_days) / len(late_days):.4f}")
check("01", "114 Aswan rows, 23 'Unknown city'",
      sum(r[0] == "Aswan" for r in rows) == 114 and sum(r[0] == "Unknown city" for r in rows) == 23)
source_rows = sorted((r.city, bool(r.late), int(r.days) if r.late else 0, bool(r.ret), bool(r.ret_nl))
                     for r in u.itertuples())
check("01", "rows equal the source files row for row (as a set of rows)",
      source_rows == sorted((a, b, int(c or 0), d, e) for a, b, c, d, e in rows))
visible = [ws.title for ws in wf.worksheets if ws.sheet_state == "visible"]
check("01", "visible sheets Delivery, Sales, Customers; Delivery active; data_delivery hidden",
      visible == ["Delivery", "Sales", "Customers"] and wf.active.title == "Delivery"
      and wf["data_delivery"].sheet_state == "hidden", f"{visible}, active {wf.active.title}")
check("01", "title and 'not refreshed' line on each page", all(
    wv[n]["A1"].value == n and wv[n]["A2"].value == "Orders dated 2025. Not refreshed." for n in visible))

# ===== Ticket 02 =====
month, category, qty, revenue, is_whole = (table_column("data_sales", c) for c in
                                           ["month", "category", "quantity", "revenue", "is_wholesale"])
headers = [c.value for c in wf["data_sales"][1]]
check("02", "data_sales: 4,406 rows, exactly the five columns",
      len(month) == 4406 and headers == ["month", "category", "quantity", "revenue", "is_wholesale"],
      f"{len(month)} rows")
check("02", "revenue 5,928,350.25 and units 6,234", same(sum(revenue), 5928350.25) and sum(qty) == 6234,
      f"{sum(revenue):,.2f} / {sum(qty):,}")
expected = {"Electronics": (3666585.50, 1285), "Home": (865635.00, 1218), "Clothing": (575822.75, 1197),
            "Toys": (483209.50, 1370), "Beauty": (337097.50, 1164)}
check("02", "revenue and units by category as in the ticket", all(
    same(sum(r for r, c in zip(revenue, category) if c == k), v[0])
    and sum(q for q, c in zip(qty, category) if c == k) == v[1] for k, v in expected.items()))
wrows = [(m, c, q, r) for m, c, q, r, w in zip(month, category, qty, revenue, is_whole) if w]
check("02", "one wholesale row: month 11, Toys, 400, 148,400.00", wrows == [(11, "Toys", 400, 148400)], wrows)

# ===== Ticket 03 =====
order_count = table_column("data_customers", "order_count")
check("03", "data_customers: 628 rows, one column", len(order_count) == 628
      and [c.value for c in wf["data_customers"][1]] == ["order_count"], f"{len(order_count)} rows")
check("03", "365 rows with 2 or more orders", sum(v >= 2 for v in order_count) == 365)
check("03", "order_count adds up to the orders not cancelled", sum(order_count) == len(nc),
      f"{sum(order_count):,} = {len(nc):,}")

# ===== Ticket 04 =====
for i, city in enumerate(CITIES + ["Unknown city", "All"]):
    n = 3 + i
    got = [A.cell("calc", f"{c}{n}") for c in "BCDE"]
    people = A.cell("calc", f"F{n}")
    ok = A.cell("calc", f"A{n}") == city and row_is(got, CITY[city]) and people == PEOPLE.get(city)
    check("04", f"{city}: usable / late / rate / days / customers", ok,
          f"{got[0]:.0f} / {got[1]:.0f} / {got[2]:.1%} / {got[3]:.2f}" + (f" / {people}" if people else ""))
check("04", "four measures are formulas on data_delivery", all(
    "data_delivery[" in wf["calc"][f"{c}{n}"].value for n in range(3, 11) for c in "BCE")
    and all(wf["calc"][f"D{n}"].value == f"=C{n}/B{n}" for n in range(3, 11)))

# ===== Ticket 05 =====
for n, name in ((15, "Late"), (16, "On time")):
    total, with_ret, not_late = RET[name]
    got = [A.cell("calc", f"{c}{n}") for c in "BCDEF"]
    check("05", f"{name}: orders, with return, rate, without 'arrived late'",
          row_is(got, [total, with_ret, with_ret / total, not_late, not_late / total]),
          f"{with_ret} of {total} = {with_ret / total:.1%}; without {not_late} = {not_late / total:.1%}")
gap = A.cell("calc", "B17")
check("05", "gap is 14.05 points", round(gap, 2) == 14.05, f"{gap:.4f}")

# ===== Ticket 06 =====
for choice, calc in BOOKS.items():
    got = [calc.cell("calc", "B27"), calc.cell("calc", "B28")]
    check("06", f"chosen = {choice}: revenue and units", row_is(got, [REV[choice], UNITS[choice]]),
          f"{got[0]:,.2f} / {got[1]:,.0f}")
check("06", "five category cells match the source files", all(
    row_is([A.cell("calc", f"B{22 + i}"), A.cell("calc", f"C{22 + i}")], [REV[c], UNITS[c]])
    for i, c in enumerate(CATS)))
check("06", "Toys without wholesale 334,809.50",
      same(A.cell("calc", "B29"), TOYS_NW) and same(TOYS_NW, 334809.50), f"{A.cell('calc', 'B29'):,.2f}")
dv = wf["Sales"].data_validations.dataValidation
check("06", "one dropdown on Sales!B4 with exactly the six choices, default All",
      len(dv) == 1 and str(dv[0].sqref) == "B4" and dv[0].formula1.strip('"').split(",") == CHOICES
      and wf["Sales"]["B4"].value == "All", dv[0].formula1)
check("06", "both 'chosen' formulas refer to the dropdown cell",
      all("Sales!$B$4" in wf["calc"][a].value for a in ("B27", "B28")))

# ===== Ticket 07 =====
ok_all, ok_sum, ok_pick = True, True, True
for i in range(12):
    n, m = 34 + i, i + 1
    total = A.cell("calc", f"C{n}")
    parts = [A.cell("calc", f"{c}{n}") for c in "DEFGH"]
    ok_all &= same(total, MONTH[(m, "All")]) and row_is(parts, [MONTH[(m, c)] for c in CATS])
    ok_sum &= same(sum(parts), total)
    ok_pick &= all(same(b.cell("calc", f"I{n}"), MONTH[(m, c)]) for c, b in BOOKS.items())
    ok_pick &= "Sales!$B$4" in wf["calc"][f"I{n}"].value
check("07", "12 totals and 60 category values match the source files", ok_all)
check("07", "totals add up to 5,928,350.25; categories add up to each total",
      ok_sum and same(sum(A.cell("calc", f"C{34 + i}") for i in range(12)), 5928350.25))
check("07", "November without wholesale 434,780.50",
      same(A.cell("calc", "B46"), NOV_NW) and same(NOV_NW, 434780.50), f"{A.cell('calc', 'B46'):,.2f}")
check("07", "chosen column follows the dropdown for all six choices; All equals the totals", ok_pick)

# ===== Ticket 08 =====
got = [A.cell("calc", f"B{n}") for n in (50, 51, 52)]
check("08", "628 customers, 365 came back, 58.1%",
      row_is(got, [PERSONS, BACK, BACK / PERSONS]) and (PERSONS, BACK) == (628, 365),
      f"{got[0]} / {got[1]} / {got[2]:.1%}")
check("08", "all three are formulas on data_customers",
      all("data_customers[" in wf["calc"][a].value for a in ("B50", "B51"))
      and wf["calc"]["B52"].value == "=B51/B50")

# ===== Ticket 09 =====
c = chart_titled("Aswan")
ser = c["series"][0]
labels = series_values(A, ser["cat"])
check("09", "chart: six known cities, Aswan on top down to Cairo, Tanta labelled uncertain",
      c["bar"] and labels == ["Aswan", "Tanta (uncertain)", "Alexandria", "Mansoura", "Giza", "Cairo"]
      and ser["cat_cache"] == labels and c["orientation"] == "maxMin" and c["crosses"] == "max",
      f"{labels}, axis {c['orientation']}")
check("09", "chart values refer to calc, colour #D55E00, axis from 0, plots hidden sheets",
      ser["val"].startswith("calc!") and row_is(series_values(A, ser["val"]), [CITY[x][2] for x in CITIES])
      and row_is(ser["val_cache"], [CITY[x][2] for x in CITIES]) and ser["fill"] == ["D55E00"]
      and float(c["min"]) == 0 and c["plot_hidden"])
table = [[A.cell("Delivery", f"{col}{n}") for col in "ABCDEFG"] for n in range(25, 33)]
verdicts = ["Yes, later than the rest", "Uncertain (not shown)", "Not shown", "Not shown", "Not shown",
            "Yes, less late than the rest", "Not tested", None]
check("09", "table: eight rows with the values of ticket 04, refering to calc", all(
    row_is(row, [name, CITY[name][0], PEOPLE.get(name), CITY[name][1], CITY[name][2], CITY[name][3], v])
    for row, name, v in zip(table, CITIES + ["Unknown city", "All"], verdicts))
    and all(wf["Delivery"][f"B{n}"].value.startswith("=calc!") for n in range(25, 33)))
title = "Aswan has the highest late rate (39.5%), then Tanta (24.9%). All orders: 18.1%"
page = texts("Delivery")
city_note = "City = the city in the customer's record. Aswan has only 38 customers, so the size of its gap to all other orders (39.5% against 16.9%) is uncertain (9 to 36 points). Tanta's result depends on a few large customers, whose orders were late less often: without the 20 customers with the most orders, its late rate is 30.8%. Check it further before you commit. The data does not show why orders are late, or whether another company would do better."
notes = [city_note,
         "Orders from 11 to 24 August 2025 are missing. 33 delivered orders with no usable delivery date are left out.",
         "Cairo has the most late orders (94) because it has the most orders."]
check("09", "chart title, table title and three notes exactly as written",
      c["title"] == title and "How often and how late, by city" in page and all(t in page for t in notes))

# ===== Ticket 10 =====
c = chart_titled("Late orders")
ser = c["series"][0]
values = series_values(A, ser["val"])
want = [RET[k][1] / RET[k][0] for k in ("Late", "On time")]
check("10", "two points from calc: 23.8% and 9.8%",
      ser["val"].startswith("calc!") and row_is(values, want) and row_is(ser["val_cache"], want),
      [f"{v:.1%}" for v in values])
label_text = [series_values(A, r)[0] for r in ser["label_refs"]]
check("10", "colours, axis labels, data labels, axis from 0",
      ser["points"] == ["D55E00", "8C8C8C"] and series_values(A, ser["cat"]) == ["Late", "On time"]
      and label_text == ["23.8% (95 of 399)", "9.8% (176 of 1,804)"] and ser["label_cache"] == label_text
      and float(c["min"]) == 0, label_text)
check("10", "title and note exactly as written",
      c["title"] == "Late orders had returns more often (23.8% against 9.8%)"
      and "The gap (14.05 points, likely range 10.02 to 18.09) is bigger than chance. It is a link, not proof that lateness causes returns. Without 'arrived late' returns: 18.8% against 7.8%." in page)

# ===== Ticket 11 =====
check("11", "cards refer to the chosen cells",
      wf["Sales"]["A7"].value == "=calc!$B$27" and wf["Sales"]["E7"].value == "=calc!$B$28"
      and all(row_is([b.cell("Sales", "A7"), b.cell("Sales", "E7")], [REV[k], UNITS[k]])
              for k, b in BOOKS.items()))
for start, data, order in [("Electronics brings", REV, ["Electronics", "Home", "Clothing", "Toys", "Beauty"]),
                           ("Units sold", UNITS, ["Toys", "Electronics", "Home", "Clothing", "Beauty"])]:
    c = chart_titled(start)
    other, chosen = c["series"]
    ok = c["orientation"] == "maxMin" and float(c["min"]) == 0 and c["plot_hidden"] \
        and other["fill"] == ["9DC3E6"] and chosen["fill"] == ["003A5D"] \
        and order == sorted(CATS, key=lambda k: -data[k]) and other["cat_cache"] == order
    for pick, b in BOOKS.items():
        ok &= series_values(b, other["cat"]) == [("▶ " if k == pick else "") + k for k in order]
        ok &= row_is(series_values(b, other["val"]), [0 if k == pick else data[k] for k in order])
        ok &= row_is(series_values(b, chosen["val"]), [data[k] if k == pick else 0 for k in order])
    check("11", f"'{c['title']}': order {', '.join(order)}; colours; highlight and ▶ for all six choices", ok)
check("11", "label and highlight cells are formulas on the dropdown cell", all(
    "Sales!$B$4" in wf["calc"][f"{col}{n}"].value for col in "KLM" for n in [*range(3, 8), *range(12, 17)]))
check("11", "18 orders / 36,519.00 and 25 items / 18,815.00 from data/clean/",
      len(no_items) == 18 and same(no_items.order_total.astype(float).sum(), 36519.00)
      and len(no_order) == 25 and same(no_order.rev.sum(), 18815.00),
      f"{len(no_items)} / {no_items.order_total.astype(float).sum():,.2f}; {len(no_order)} / {no_order.rev.sum():,.2f}")
missing = "Orders from 11 to 24 August 2025 are missing, so August and the yearly totals are too low."
month_note = "One wholesale order (148,400.00) is in November and Toys. Without it, November is 434,780.50 (March is then the highest month) and Toys is 334,809.50, just below Beauty."
page = texts("Sales")
check("11", "all five notes present as written", all(t in page for t in [
    missing, "Revenue is not profit. Returns are not subtracted.", month_note,
    "Toys includes 400 units from one wholesale order. Without it, Toys has 970, the fewest of the five categories.",
    "Not included: 18 orders with no items (36,519.00) and 25 items with no order (18,815.00)."]))
check("11", "note claims: Toys without wholesale is below Beauty; March then leads",
      TOYS_NW < REV["Beauty"] and max(range(1, 13), key=lambda m: MONTH[(m, "All")] - (whole.rev.sum() if m == 11 else 0)) == 3)

# ===== Ticket 12 =====
c = next(x for x in CHARTS.values() if not x["bar"])
ser = c["series"][0]
ok = ser["val"] == "calc!$I$34:$I$45" and len(ser["val_cache"]) == 12
for pick, b in BOOKS.items():
    ok &= row_is(series_values(b, ser["val"]), [MONTH[(m, pick)] for m in range(1, 13)])
check("12", "line: 12 points from the dropdown column, follows all six choices", ok,
      f"All: Jan {ser['val_cache'][0]:,.2f}, Nov {ser['val_cache'][10]:,.2f}")
check("12", "months Jan to Dec with 'Aug*', axis from 0, dark blue",
      series_values(A, ser["cat"]) == ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug*", "Sep", "Oct", "Nov", "Dec"]
      and float(c["min"]) == 0 and ser["line"] == ["003A5D"] and c["plot_hidden"])
check("12", "heading is a formula on the dropdown cell", "Sales!$B$4" in wf["Sales"]["A44"].value
      and all(b.cell("Sales", "A44") == f"Revenue by month: {k}" for k, b in BOOKS.items()))
check("12", "both notes present beside the line", wv["Sales"]["J45"].value == missing
      and wv["Sales"]["J49"].value == month_note)

# ===== Ticket 13 =====
check("13", "card: 58.1% and '365 of 628 customers' from formulas",
      wf["Customers"]["A5"].value == "=calc!$B$52" and wf["Customers"]["A8"].value.startswith("=TEXT(calc!")
      and f"{A.cell('Customers', 'A5'):.1%}" == "58.1%" and A.cell("Customers", "A8") == "365 of 628 customers",
      f"{A.cell('Customers', 'A5'):.1%}, {A.cell('Customers', 'A8')}")
check("13", "title and note as written", wv["Customers"]["A4"].value == "58.1% of customers came back in 2025"
      and "Two or more orders in 2025 that were not cancelled, even on the same day. Orders from 11 to 24 August are missing. The data cannot tell who was a first-time customer." in texts("Customers"))

# ===== Ticket 16: Toys without the wholesale order =====
units_nw = {k: sum(q for q, c, w in zip(qty, category, is_whole) if c == k and not w) for k in CATS}
check("16", "data_sales without wholesale: Toys 970, fewer than each other category",
      units_nw["Toys"] == 970 and all(units_nw["Toys"] < v for k, v in units_nw.items() if k != "Toys"), units_nw)
check("16", "Sales!J27 says so", "Without it, Toys has 970, the fewest of the five categories."
      in str(wv["Sales"]["J27"].value))
units_chart = chart_titled("Units sold")
toys = units_chart["series"][0]["cat_cache"].index("Toys")
check("16", "units chart still shows Toys at 1,370; card total still 6,234",
      units_chart["series"][0]["val_cache"][toys] == 1370 and wv["Sales"]["E7"].value == 6234)

# ===== Ticket 17: which way Tanta's large customers change its rate =====
largest = set(u.person.value_counts().head(20).index)
tanta = u[u.city == "Tanta"]
without, theirs = tanta[~tanta.person.isin(largest)], tanta[tanta.person.isin(largest)]
check("17", "without the 20 people with the most orders Tanta is 30.8% late, above its 24.9%; theirs are lower",
      round(without.late.mean() * 100, 1) == 30.8 and theirs.late.mean() < tanta.late.mean() < without.late.mean(),
      f"without {without.late.mean():.1%}, all {tanta.late.mean():.1%}, theirs {theirs.late.mean():.1%}")
report_row = re.search(r"^\| Tanta \| 130 \| 40 \| 30\.8% \|",
                       (ROOT / "reports/python-report.md").read_text(), re.M)
check("17", "the same figure is in reports/python-report.md (Tanta 130 / 40 / 30.8%)",
      report_row and (len(without), int(without.late.sum())) == (130, 40))
check("17", "Delivery!I4 gives the direction", "without the 20 customers with the most orders, its late rate is 30.8%"
      in str(wv["Delivery"]["I4"].value))

# ===== Ticket 18: what Aswan's gap is measured against =====
others = [late for city, late in zip(table_column("data_delivery", "city"),
                                     table_column("data_delivery", "is_late")) if city != "Aswan"]
check("18", "all other orders: 354 of 2,089 = 16.9% late",
      (sum(others), len(others)) == (354, 2089) and f"{sum(others) / len(others):.1%}" == "16.9%",
      f"{sum(others)} of {len(others):,} = {sum(others) / len(others):.1%}")
check("18", "Delivery!I4 names both rates",
      "its gap to all other orders (39.5% against 16.9%)" in str(wv["Delivery"]["I4"].value))

# ===== Ticket 19: cancelled orders do not count =====
check("19", "Customers!F4 says cancelled orders are not counted",
      "that were not cancelled" in str(wv["Customers"]["F4"].value))
check("19", "card still 58.1% and '365 of 628 customers'",
      f"{wv['Customers']['A5'].value:.1%}" == "58.1%" and wv["Customers"]["A8"].value == "365 of 628 customers")


# ===== Ticket 14: the reports, the whole file, personal data =====
def md_tables(path):
    """Markdown tables of a report as {first column: [other columns]}, in file order."""
    out, block = [], []
    for line in (ROOT / path).read_text().splitlines() + [""]:
        if line.startswith("|"):
            block.append([x.strip().replace("*", "") for x in line.strip("|").split("|")])
        elif block:
            out.append((block[0], {r[0]: r[1:] for r in block[2:]}))
            block = []
    return out


def num(text):
    return float(re.sub(r"[,%+]", "", text.split()[0]))


sql, py = md_tables("reports/sql-report.md"), md_tables("reports/python-report.md")
t = next(rows for head, rows in sql if head[:2] == ["City", "Delivered orders"])
ok = True
for city in CITIES + ["Unknown city", "All"]:
    n = 3 + (CITIES + ["Unknown city", "All"]).index(city)
    r = t[city]  # delivered, unusable, used, late, rate, range, days
    ok &= [num(r[2]), num(r[3])] == [A.cell("calc", f"B{n}"), A.cell("calc", f"C{n}")]
    ok &= num(r[4]) == round(A.cell("calc", f"D{n}") * 100, 1) and num(r[6]) == round(A.cell("calc", f"E{n}"), 2)
check("14", "late rate and days late by city = sql-report Q1", ok)
t = next(rows for head, rows in py if head[:3] == ["City", "Usable orders", "Customers"])
check("14", "orders, customers, late orders, rate by city = python-report Q1", all(
    [num(x) for x in t[city][:4]] == [CITY[city][0], PEOPLE[city], CITY[city][1], round(CITY[city][2] * 100, 1)]
    for city in CITIES))
t = next(rows for head, rows in py if head[0] == "What was compared")
for row_name, col in (("Main result: all return reasons", 1), ('Returns for "arrived late" not counted', 2)):
    cells = t[row_name]
    found = [[int(x.replace(",", "")) for x in re.match(r"([\d,]+) of ([\d,]+)", v).groups()] for v in cells[:2]]
    check("14", f"return rates = python-report Q2, '{row_name}'",
          found == [[RET[k][col], RET[k][0]] for k in ("Late", "On time")], found)
t = next(rows for head, rows in sql if head == ["Category", "Revenue", "Units"])
check("14", "revenue and units = sql-report Q3", all(
    same(num(t[k][0]), REV[k]) and num(t[k][1]) == UNITS[k] for k in CATS + ["All"]))
t = next(rows for head, rows in sql if head[:3] == ["Month", "Total", "Change"])
names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug (incomplete)", "Sep", "Oct", "Nov", "Dec"]
check("14", "monthly totals and category values = sql-report Q4", all(
    same(num(t[name][0]), MONTH[(m, "All")]) and
    all(same(num(t[name][2 + j]), MONTH[(m, k)]) for j, k in enumerate(CATS))
    for m, name in enumerate(names, 1)))
check("14", "repeat rate = sql-report Q5",
      "365 of 628 customers came back" in (ROOT / "reports/sql-report.md").read_text().replace("*", ""))

bad_cache, bad_value = [], []
for sheet, address, _ in FORMULAS:
    cached, mine = wv[sheet][address].value, A.cell(sheet, address)
    if mine is ERR or (isinstance(cached, str) and cached in ERRORS):
        bad_value.append(f"{sheet}!{address}")
    elif not (same(cached if cached is not None else "", mine if mine is not None else "", 1e-6)):
        bad_cache.append(f"{sheet}!{address}: cached {cached!r}, formula gives {mine!r}")
check("14", f"all {len(FORMULAS)} formulas: cached value equals what the formula gives", not bad_cache, bad_cache[:5] or "")
errors = [f"{ws.title}!{c.coordinate}" for ws in wv.worksheets for row in ws.iter_rows() for c in row
          if c.value in ERRORS]
for pick, b in BOOKS.items():
    errors += [f"{pick}: {s_}!{a}" for s_, a, _ in FORMULAS if b.cell(s_, a) is ERR]
check("14", "no error value in any cell, for any dropdown choice", not errors and not bad_value, errors[:5] or "")

refs = [s_[k] for c in CHARTS.values() for s_ in c["series"] for k in ("cat", "val")]
refs += [r for c in CHARTS.values() for s_ in c["series"] for r in s_["label_refs"]]
missing_refs = []
for sheet, address, formula in FORMULAS:
    for tok in Tokenizer(formula).items:
        if tok.type == Token.OPERAND and tok.subtype == Token.RANGE:
            m = re.fullmatch(r"(\w+)\[(\w+)\]", tok.value)
            if (m and m.groups() not in TABLES) or ("!" in tok.value and tok.value.split("!")[0] not in wf.sheetnames):
                missing_refs.append(tok.value)
for r in refs:
    sheet, rng = r.lstrip("=").split("!")
    if sheet not in wf.sheetnames or all(v is None for v in A.values(sheet, rng)):
        missing_refs.append(r)
check("14", f"every sheet, table, column and chart reference exists ({len(CHARTS)} charts)",
      len(CHARTS) == 5 and not missing_refs, missing_refs[:5] or "")
zero = [f"{s_}!{a}" for s_, a, _ in FORMULAS
        if wv[s_][a].value in (0, None, "") and A.cell(s_, a) not in (0, None, "")]
check("14", "no formula caches 0 or empty where the value is not 0", not zero, zero[:5] or "")

# Every piece of text in the file: cells, chart caches, titles, properties.
words = []
for name in z.namelist():
    if name.endswith((".xml", ".rels", ".vml")):
        for el in ET.fromstring(z.read(name)).iter():
            if el.tag.split("}")[1] in ("t", "f", "v", "formula1", "title", "creator", "lastModifiedBy",
                                        "subject", "description", "keywords"):
                text = el.text or ""
                # plain numbers are measures (revenue, counts), not text
                if not re.fullmatch(r"-?\d+(\.\d+)?([eE]-?\d+)?", text):
                    words.append(text)
blob = "\n".join(words)
raw = read("data/raw/customers.csv")
ids = re.findall(r"\b(?:O\d{5}|I\d{6}|C\d{4}|R\d{4}|P\d{3})\b", blob)
leaks = {
    "ids": len(ids),
    "emails": len(re.findall(r"[\w.+-]+@[\w-]+\.\w+", blob)),
    "names": sum(1 for x in set(raw.full_name) if x.strip() and x.strip().lower() in blob.lower()),
    "phones": sum(1 for x in set(raw.phone) if len(re.sub(r"\D", "", x)) >= 8
                  and re.sub(r"\D", "", x)[-8:] in re.sub(r"[ \-()]", "", blob)),
    "postal codes": sum(1 for x in set(raw.postal_code) | set(cu.postal_code)
                        if x.strip() and re.search(rf"(?<![\d.,$]){re.escape(x.strip())}(?![\d.,])", blob)),
}
check("14", f"no ids, names, emails, phones or postal codes in {len(words):,} text items",
      not any(leaks.values()), leaks)

failed = sorted({t_ for t_, ok_ in results if not ok_})
print(f"\n{sum(ok_ for _, ok_ in results)} of {len(results)} checks passed"
      + (f"; failing tickets: {', '.join(failed)}" if failed else ""))
sys.exit(1 if failed else 0)
