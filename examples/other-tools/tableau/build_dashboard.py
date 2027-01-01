"""Build shop_orders_2025.twb and shop_orders_2025.twbx from dashboard/data/.

Run from any folder, after prepare_data.py:  python3 build_dashboard.py
Uses only the Python standard library. Each section names the ticket it belongs to.
"""
import csv
import re
import uuid
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
TWB = HERE / "shop_orders_2025.twb"
TWBX = HERE / "shop_orders_2025.twbx"
DATA_FILES = ["orders.csv", "order_items.csv", "products.csv", "customers_city.csv", "date.csv"]

VERSION = "26.3"  # matches schema/twb_2026.3.0.xsd
USER_NS = "http://www.tableausoftware.com/xml/user"
ET.register_namespace("user", USER_NS)

BLUE, ORANGE, GREY = "#4e79a7", "#f28e2b", "#bab0ac"

MONEY = "n#,##0.00;-#,##0.00"
WHOLE = "n#,##0;-#,##0"
PERCENT = "p0.0%"
ONE_DECIMAL = "n#,##0.0;-#,##0.0"

REMOTE_TYPE = {"string": "129", "integer": "20", "real": "5", "date": "133", "boolean": "11"}
DERIVATION = {"none": "None", "sum": "Sum", "usr": "User", "min": "Min", "tmn": "Month-Trunc"}


def el(parent, tag, attrs=None, text=None):
    node = ET.SubElement(parent, tag, attrs or {}) if parent is not None else ET.Element(tag, attrs or {})
    if text is not None:
        node.text = text
    return node


def guid(*parts):
    return "{%s}" % str(uuid.uuid5(uuid.NAMESPACE_URL, "shop-orders/" + "/".join(parts))).upper()


def field_kind(datatype, role):
    if role == "measure":
        return "quantitative"
    return "ordinal" if datatype in ("date", "integer") else "nominal"


# --------------------------------------------------------------------------------------------
# Data sources
# --------------------------------------------------------------------------------------------
class DataSource:
    def __init__(self, caption, key):
        self.caption = caption
        self.name = "federated." + key
        self.connection = "textscan." + key
        self.tables = []   # (table, [(column, datatype, role)])
        self.fields = {}   # local name -> dict
        self.calcs = {}    # local name -> dict
        self.joins = []    # (kind, left field, table, right field)
        self.filter_not_equal = None
        self.palettes = []  # (attr, field, type, [(value, member)])

    def table(self, table, columns):
        with open(DATA / f"{table}.csv", newline="", encoding="utf-8") as handle:
            header = next(csv.reader(handle))
        if header != [c[0] for c in columns]:
            raise SystemExit(f"{table}.csv has columns {header}, expected {[c[0] for c in columns]}")
        self.tables.append((table, columns))
        for ordinal, (column, datatype, role) in enumerate(columns):
            local = column if column not in self.fields else f"{column} ({table}.csv)"
            self.fields[local] = dict(table=table, remote=column, datatype=datatype, role=role, ordinal=ordinal)

    def join(self, kind, left_field, table, right_field):
        self.joins.append((kind, left_field, table, right_field))

    def calc(self, name, caption, datatype, role, formula, fmt=None):
        self.calcs[name] = dict(caption=caption, datatype=datatype, role=role, formula=formula, fmt=fmt)

    # ---- field references ------------------------------------------------------------------
    def instance_name(self, field, derivation):
        info = self.calcs.get(field) or self.fields[field]
        if derivation == "none":
            suffix = {"nominal": "nk", "ordinal": "ok", "quantitative": "qk"}[field_kind(info["datatype"], info["role"])]
        else:
            suffix = "qk"
        return f"[{derivation}:{field}:{suffix}]"

    def ref(self, field, derivation):
        return f"[{self.name}].{self.instance_name(field, derivation)}"

    def column_xml(self, parent, name):
        if name in self.calcs:
            calc = self.calcs[name]
            attrs = {"caption": calc["caption"], "datatype": calc["datatype"], "name": f"[{name}]",
                     "role": calc["role"], "type": field_kind(calc["datatype"], calc["role"])}
            if calc["fmt"]:
                attrs["default-format"] = calc["fmt"]
            column = el(parent, "column", attrs)
            el(column, "calculation", {"class": "tableau", "formula": calc["formula"]})
        else:
            info = self.fields[name]
            attrs = {"datatype": info["datatype"], "name": f"[{name}]", "role": info["role"],
                     "type": field_kind(info["datatype"], info["role"])}
            el(parent, "column", attrs)

    def instance_xml(self, parent, field, derivation):
        name = self.instance_name(field, derivation)
        kind = {"nk": "nominal", "ok": "ordinal", "qk": "quantitative"}[name[-3:-1]]
        el(parent, "column-instance", {"column": f"[{field}]", "derivation": DERIVATION[derivation],
                                       "name": name, "pivot": "key", "type": kind})

    def closure(self, fields):
        """The fields plus every field their formulas use."""
        seen, queue = [], list(fields)
        while queue:
            name = queue.pop(0)
            if name in seen:
                continue
            seen.append(name)
            if name in self.calcs:
                queue += [f for f in re.findall(r"\[([^\]]+)\]", self.calcs[name]["formula"])
                          if f in self.calcs or f in self.fields]
        return sorted(seen, key=lambda n: (n in self.calcs, n))

    # ---- XML ---------------------------------------------------------------------------------
    def relation_xml(self, parent, directory):
        def leaf(node, table, columns):
            rel = el(node, "relation", {"connection": self.connection, "name": f"{table}.csv",
                                        "table": f"[{table}#csv]", "type": "table"})
            cols = el(rel, "columns", {"character-set": "UTF-8", "header": "yes", "locale": "en_US", "separator": ","})
            for ordinal, (column, datatype, _) in enumerate(columns):
                el(cols, "column", {"datatype": datatype, "name": column, "ordinal": str(ordinal)})

        columns_of = dict(self.tables)

        def build(node, count):
            if count == 0:
                leaf(node, self.tables[0][0], self.tables[0][1])
                return
            kind, left, table, right = self.joins[count - 1]
            rel = el(node, "relation", {"join": kind, "type": "join"})
            clause = el(rel, "clause", {"type": "join"})
            equals = el(clause, "expression", {"op": "="})
            left_info = self.fields[left]
            el(equals, "expression", {"op": f"[{left_info['table']}.csv].[{left_info['remote']}]"})
            el(equals, "expression", {"op": f"[{table}.csv].[{right}]"})
            build(rel, count - 1)
            leaf(rel, table, columns_of[table])

        build(parent, len(self.joins))

    def xml(self, parent, directory):
        object_id = self.caption + "_" + uuid.uuid5(uuid.NAMESPACE_URL, self.name).hex.upper()
        source = el(parent, "datasource", {"caption": self.caption, "inline": "true",
                                           "name": self.name, "version": VERSION})
        connection = el(source, "connection", {"class": "federated"})
        named = el(el(connection, "named-connections"), "named-connection",
                   {"caption": self.tables[0][0], "name": self.connection})
        el(named, "connection", {"class": "textscan", "directory": directory,
                                 "filename": f"{self.tables[0][0]}.csv", "password": "", "server": ""})
        self.relation_xml(connection, directory)
        cols = el(connection, "cols")
        for local, info in self.fields.items():
            el(cols, "map", {"key": f"[{local}]", "value": f"[{info['table']}.csv].[{info['remote']}]"})
        records = el(connection, "metadata-records")
        for local, info in self.fields.items():
            record = el(records, "metadata-record", {"class": "column"})
            el(record, "remote-name", text=info["remote"])
            el(record, "remote-type", text=REMOTE_TYPE[info["datatype"]])
            el(record, "local-name", text=f"[{local}]")
            el(record, "parent-name", text=f"[{info['table']}.csv]")
            el(record, "remote-alias", text=info["remote"])
            el(record, "ordinal", text=str(info["ordinal"]))
            el(record, "local-type", text=info["datatype"])
            aggregation = {"integer": "Sum", "real": "Sum", "date": "Year"}.get(info["datatype"], "Count")
            el(record, "aggregation", text=aggregation)
            el(record, "contains-null", text="true")
            el(record, "object-id", text=f"[{object_id}]")

        el(source, "aliases", {"enabled": "yes"})
        el(source, "column", {"caption": self.caption, "datatype": "table",
                              "name": f"[__tableau_internal_object_id__].[{object_id}]",
                              "role": "measure", "type": "quantitative"})
        for name in list(self.fields) + list(self.calcs):
            self.column_xml(source, name)
        for field in ([self.filter_not_equal[0]] if self.filter_not_equal else []) + [p[1] for p in self.palettes]:
            self.instance_xml(source, field, "none")

        if self.palettes:
            style = el(source, "style")
            rule = el(style, "style-rule", {"element": "mark"})
            for attr, field, kind, mapping in self.palettes:
                encoding = el(rule, "encoding", {"attr": attr, "field": self.instance_name(field, "none"), "type": kind})
                for value, member in mapping:
                    el(el(encoding, "map", {"to": value}), "bucket", text=f'"{member}"')

        if self.filter_not_equal:
            field, member = self.filter_not_equal
            level = self.instance_name(field, "none")
            flt = el(source, "filter", {"class": "categorical", "column": level})
            group = el(flt, "groupfilter", {"function": "except", f"{{{USER_NS}}}ui-domain": "database",
                                            f"{{{USER_NS}}}ui-enumeration": "exclusive",
                                            f"{{{USER_NS}}}ui-marker": "enumerate"})
            el(group, "groupfilter", {"function": "level-members", "level": level})
            el(group, "groupfilter", {"function": "member", "level": level, "member": f'"{member}"'})

        graph = el(source, "object-graph")
        obj = el(el(graph, "objects"), "object", {"caption": self.caption, "id": object_id})
        properties = el(obj, "properties", {"context": ""})
        self.relation_xml(properties, directory)


ORDER_COLUMNS = [
    ("order_id", "string", "dimension"), ("customer_id", "string", "dimension"),
    ("order_date", "date", "dimension"), ("channel", "string", "dimension"),
    ("status", "string", "dimension"), ("promised_date", "date", "dimension"),
    ("delivery_date", "date", "dimension"), ("delivery_date_issue", "string", "dimension"),
    ("order_total", "real", "measure"), ("is_order_total_corrected", "boolean", "dimension"),
    ("is_possible_double_entry", "boolean", "dimension"),
]
ITEM_COLUMNS = [
    ("order_item_id", "string", "dimension"), ("order_id", "string", "dimension"),
    ("product_id", "string", "dimension"), ("quantity", "integer", "measure"),
    ("unit_price", "real", "measure"), ("is_quantity_corrected", "boolean", "dimension"),
    ("has_no_order", "boolean", "dimension"),
]
PRODUCT_COLUMNS = [
    ("product_id", "string", "dimension"), ("product_name", "string", "dimension"),
    ("category", "string", "dimension"), ("list_price", "real", "measure"),
    ("is_category_corrected", "boolean", "dimension"),
]


# ---- Ticket 02: Delivery data source --------------------------------------------------------
def delivery_source():
    ds = DataSource("Delivery", "delivery")
    ds.table("orders", ORDER_COLUMNS)
    ds.table("customers_city", [("customer_id", "string", "dimension"), ("city", "string", "dimension")])
    ds.join("left", "customer_id", "customers_city", "customer_id")
    delivery_calcs(ds)
    return ds


# ---- Ticket 03: Sales data source -----------------------------------------------------------
def sales_source():
    ds = DataSource("Sales", "sales")
    ds.table("order_items", ITEM_COLUMNS)
    ds.table("orders", ORDER_COLUMNS)
    ds.table("products", PRODUCT_COLUMNS)
    ds.table("date", [("date", "date", "dimension")])
    ds.join("inner", "order_id", "orders", "order_id")
    ds.join("inner", "product_id", "products", "product_id")
    ds.join("inner", "order_date", "date", "date")
    ds.filter_not_equal = ("status", "cancelled")
    sales_calcs(ds)
    return ds


# ---- Ticket 04: Delivery calculations -------------------------------------------------------
def delivery_calcs(ds):
    usable = '[status] = "delivered" AND NOT ISNULL([delivery_date])'
    days = "DATEDIFF('day', [promised_date], [delivery_date])"
    ds.calc("calc_late_order", "Late order", "integer", "measure",
            f"IF {usable} AND {days} >= 1 THEN 1 ELSE 0 END", WHOLE)
    ds.calc("calc_usable_order", "Usable delivered order", "integer", "measure",
            f"IF {usable} THEN 1 ELSE 0 END", WHOLE)
    ds.calc("calc_late_rate", "Late rate", "real", "measure",
            "SUM([calc_late_order]) / SUM([calc_usable_order])", PERCENT)
    ds.calc("calc_days_late", "Days late", "integer", "measure",
            f"IF [calc_late_order] = 1 THEN {days} END", WHOLE)
    ds.calc("calc_avg_days_late", "Average days late", "real", "measure",
            "AVG([calc_days_late])", ONE_DECIMAL)
    ds.calc("calc_unusable_date", "Unusable delivery date", "integer", "measure",
            'IF [status] = "delivered" AND ISNULL([delivery_date]) THEN 1 ELSE 0 END', WHOLE)
    ds.calc("calc_city", "City label", "string", "dimension",
            'IF ISNULL([city]) OR [city] = "" THEN "Unknown city" ELSE [city] END')
    ds.calc("calc_city_group", "City group", "string", "dimension",
            'IF [calc_city] = "Unknown city" THEN "Unknown city" ELSE "Known city" END')
    ds.calc("calc_all_orders_rate", "Late rate of all orders", "real", "measure",
            "{ SUM([calc_late_order]) } / { SUM([calc_usable_order]) }", PERCENT)
    ds.palettes.append(("color", "calc_city_group", "palette", [(BLUE, "Known city"), (GREY, "Unknown city")]))


# ---- Ticket 05: Sales calculations ----------------------------------------------------------
def sales_calcs(ds):
    ds.calc("calc_revenue", "Revenue", "real", "measure", "[quantity] * [unit_price]", MONEY)
    ds.calc("calc_units", "Units sold", "integer", "measure", "[quantity]", WHOLE)
    ds.calc("calc_month", "Month", "date", "dimension", "DATE(DATETRUNC('month', [date]))")
    ds.calc("calc_revenue_no_wholesale", "Revenue without wholesale", "real", "measure",
            'IF [order_id] <> "O02396" THEN [quantity] * [unit_price] ELSE 0 END', MONEY)
    # Helpers for the warning marks of tickets 11 and 12.
    ds.calc("calc_total_warning", "Warning", "string", "dimension",
            'IF MONTH([date]) = 8 THEN "Aug incomplete" '
            'ELSEIF MONTH([date]) = 11 THEN "Nov without wholesale order" END')
    ds.calc("calc_total_warning_value", "Warning value", "real", "measure",
            "IF MONTH([date]) = 8 THEN [calc_revenue] "
            "ELSEIF MONTH([date]) = 11 THEN [calc_revenue_no_wholesale] END", MONEY)
    ds.calc("calc_category_warning", "Category warning", "string", "dimension",
            'IF MONTH([date]) = 8 THEN "Aug incomplete" '
            'ELSEIF MONTH([date]) = 11 AND [category] = "Toys" THEN "Without wholesale order" END')
    ds.calc("calc_category_warning_value", "Category warning value", "real", "measure",
            "IF MONTH([date]) = 8 THEN [calc_revenue] "
            'ELSEIF MONTH([date]) = 11 AND [category] = "Toys" THEN [calc_revenue_no_wholesale] END', MONEY)
    ds.palettes.append(("shape", "calc_total_warning", "shape",
                        [(":filled/diamond", "Aug incomplete"), (":filled/square", "Nov without wholesale order")]))
    ds.palettes.append(("shape", "calc_category_warning", "shape",
                        [(":filled/diamond", "Aug incomplete"), (":filled/square", "Without wholesale order")]))


# --------------------------------------------------------------------------------------------
# Worksheets
# --------------------------------------------------------------------------------------------
def runs(parent, parts):
    """parts: list of (text, attributes)."""
    formatted = el(parent, "formatted-text")
    for text, attrs in parts:
        el(formatted, "run", attrs, text)


NEWLINE = "Æ\n"  # how Tableau writes a line break between runs


def pane_xml(panes, ds, mark, encodings=(), label=None, color=None, labels=False, refline=None,
             attrs=None):
    pane = el(panes, "pane", dict({"selection-relaxation-option": "selection-relaxation-allow"}, **(attrs or {})))
    el(el(pane, "view"), "breakdown", {"value": "auto"})
    el(pane, "mark", {"class": mark})
    if encodings:
        box = el(pane, "encodings")
        for kind, field, derivation in encodings:
            el(box, kind, {"column": ds.ref(field, derivation)})
    if refline:
        el(pane, "reference-line", refline)
    if label:
        runs(el(pane, "customized-label"), label)
    rule = el(el(pane, "style"), "style-rule", {"element": "mark"})
    if color:
        el(rule, "format", {"attr": "mark-color", "value": color})
    el(rule, "format", {"attr": "mark-labels-show", "value": "true" if labels else "false"})
    if labels:
        el(rule, "format", {"attr": "mark-labels-cull", "value": "false"})


def worksheet(parent, name, ds, title, uses, rows="", cols="", panes=(), sort=None, axis_rules=(),
              refline_color=None):
    """uses: list of (field, derivation) that the sheet refers to."""
    sheet = el(parent, "worksheet", {"name": name})
    runs(el(el(sheet, "layout-options"), "title"), [(title, {"bold": "true", "fontsize": "11"})])
    table = el(sheet, "table")
    view = el(table, "view")
    el(el(view, "datasources"), "datasource", {"caption": ds.caption, "name": ds.name})
    deps = el(view, "datasource-dependencies", {"datasource": ds.name})
    for field in ds.closure([u[0] for u in uses]):
        ds.column_xml(deps, field)
    for field, derivation in uses:
        ds.instance_xml(deps, field, derivation)
    if sort:
        sort(view)
    el(view, "aggregation", {"value": "true"})

    style = el(table, "style")
    if axis_rules:
        rule = el(style, "style-rule", {"element": "axis"})
        for tag, attrs in axis_rules:
            el(rule, tag, attrs)
    if refline_color:
        rule = el(style, "style-rule", {"element": "refline"})
        el(rule, "format", {"attr": "stroke-color", "id": "refline0", "value": refline_color})

    box = el(table, "panes")
    for kwargs in panes:
        pane_xml(box, ds, **kwargs)
    el(table, "rows", text=rows or None)
    el(table, "cols", text=cols or None)
    el(sheet, "simple-id", {"uuid": guid("sheet", name)})
    return sheet


def zero_axis(ds, field, derivation, scope, title=None, **extra):
    ref = ds.ref(field, derivation)
    attrs = {"attr": "space", "class": "0", "field": ref, "field-type": "quantitative",
             "min": "0.0", "range-type": "fixedmin", "scope": scope, "type": "space"}
    attrs.update(extra)
    rules = [("encoding", attrs)]
    if title is not None:
        rules.append(("format", {"attr": "title", "class": "0", "field": ref, "scope": scope, "value": title}))
    return rules


# ---- Ticket 06: late rate by city -----------------------------------------------------------
CITY_ORDER = ["Aswan", "Tanta", "Alexandria", "Mansoura", "Giza", "Cairo", "Unknown city"]


def late_rate_sheet(sheets, ds):
    rate, city = ("calc_late_rate", "usr"), ("calc_city", "none")
    late, usable = ("calc_late_order", "sum"), ("calc_usable_order", "sum")
    days, overall = ("calc_avg_days_late", "usr"), ("calc_all_orders_rate", "min")
    group = ("calc_city_group", "none")

    def sort(view):
        manual = el(view, "manual-sort", {"column": ds.ref(*city), "direction": "ASC"})
        dictionary = el(manual, "dictionary")
        for member in CITY_ORDER:
            el(dictionary, "bucket", text=f'"{member}"')

    plain = {"fontsize": "9"}
    label = [(f"<{ds.ref(*rate)}>", {"bold": "true", "fontsize": "10"}),
             ("   ", plain), (f"<{ds.ref(*late)}>", plain), (" of ", plain), (f"<{ds.ref(*usable)}>", plain),
             (" late   ", plain), (f"<{ds.ref(*days)}>", plain), (" days late on average", plain)]
    refline = {"axis-column": ds.ref(*rate), "enable-instant-analytics": "true", "formula": "average",
               "id": "refline0", "label": "All orders: <Value>", "label-type": "custom", "scope": "per-table",
               "value-column": ds.ref(*overall), "z-order": "1"}
    worksheet(
        sheets, "Late rate by city", ds, "Aswan and Tanta had the highest late rates in 2025",
        uses=[city, group, rate, late, usable, days, overall],
        rows=ds.ref(*city), cols=ds.ref(*rate), sort=sort, refline_color="#7f7f7f",
        axis_rules=zero_axis(ds, *rate, "cols", title="Late rate", max="0.7", **{"range-type": "fixed"}),
        panes=[dict(mark="Bar", labels=True, label=label, refline=refline, encodings=[
            ("color", *group), ("text", *rate), ("text", *late), ("text", *usable), ("text", *days),
            ("lod", *overall)])],
    )


# ---- Ticket 08: the two total numbers -------------------------------------------------------
def total_sheets(sheets, ds):
    for name, field in [("Revenue 2025", "calc_revenue"), ("Units sold 2025", "calc_units")]:
        worksheet(sheets, name, ds, name, uses=[(field, "sum")], panes=[dict(
            mark="Text", labels=True, encodings=[("text", field, "sum")],
            label=[(f"<{ds.ref(field, 'sum')}>", {"bold": "true", "fontsize": "22", "fontcolor": BLUE})])])


# ---- Tickets 09 and 10: category bars -------------------------------------------------------
def category_sheets(sheets, ds):
    category = ("category", "none")
    for name, field, title, axis in [
        ("Revenue by category", "calc_revenue", "Electronics brought in more than half of revenue", "Revenue (EGP)"),
        ("Units by category", "calc_units", "How many units did each category sell?", "Units sold"),
    ]:
        value = (field, "sum")

        def sort(view, value=value):
            el(view, "computed-sort", {"column": ds.ref(*category), "direction": "DESC", "using": ds.ref(*value)})

        worksheet(sheets, name, ds, title, uses=[category, value], rows=ds.ref(*category), cols=ds.ref(*value),
                  sort=sort, axis_rules=zero_axis(ds, *value, "cols", title=axis),
                  panes=[dict(mark="Bar", color=BLUE, labels=True, encodings=[("text", *value)])])


# ---- Tickets 11 and 12: monthly lines with warning marks ------------------------------------
def monthly_sheet(sheets, ds, name, title, warning, warning_value, by_category):
    month, revenue = ("date", "tmn"), ("calc_revenue", "sum")
    flag, flag_value = (warning, "none"), (warning_value, "sum")
    category = ("category", "none")
    first, second = ds.ref(*revenue), ds.ref(*flag_value)
    measures = f"({first} + {second})"
    rows = f"({ds.ref(*category)} / {measures})" if by_category else measures

    extra = {"range-type": "fixedminindependentmax"} if by_category else {}
    axis_rules = zero_axis(ds, *revenue, "rows", title="Revenue (EGP)", **extra)
    axis_rules += zero_axis(ds, *flag_value, "rows", fold="true", synchronized="true", **extra)
    axis_rules.append(("format", {"attr": "display", "class": "0", "field": second,
                                  "scope": "rows", "value": "false"}))

    # In the small charts only the Toys value is written out; August is named by its label.
    small = {"fontsize": "8", "fontcolor": ORANGE, "bold": "true"}
    label = [(f"<{ds.ref(*flag)}>", small), (": ", small), (f"<{second}>", small)]

    uses = [month, revenue, flag, flag_value] + ([category] if by_category else [])
    worksheet(
        sheets, name, ds, title, uses=uses, rows=rows, cols=ds.ref(*month), axis_rules=axis_rules,
        panes=[
            dict(mark="Automatic", color=BLUE),
            dict(mark="Line", color=BLUE, attrs={"id": "1", "y-axis-name": first}),
            dict(mark="Shape", color=ORANGE, labels=True, label=label, attrs={"id": "2", "y-axis-name": second},
                 encodings=[("shape", *flag), ("text", *flag), ("text", *flag_value)]),
        ],
    )


# --------------------------------------------------------------------------------------------
# Dashboards
# --------------------------------------------------------------------------------------------
WIDTH, HEIGHT = 1200, 800


def dashboard(parent, name, items):
    """items: ('text', x, y, w, h, text, attrs) or ('sheet', x, y, w, h, sheet name, show title)."""
    board = el(parent, "dashboard", {"name": name})
    el(board, "style")
    el(board, "size", {"maxheight": str(HEIGHT), "maxwidth": str(WIDTH), "minheight": str(HEIGHT),
                       "minwidth": str(WIDTH), "sizing-mode": "fixed"})
    zones = el(board, "zones")

    def box(x, y, w, h):
        return {"x": str(round(x * 100000 / WIDTH)), "y": str(round(y * 100000 / HEIGHT)),
                "w": str(round(w * 100000 / WIDTH)), "h": str(round(h * 100000 / HEIGHT))}

    root = el(zones, "zone", dict(box(0, 0, WIDTH, HEIGHT), id="1", **{"type-v2": "layout-basic"}))
    for number, item in enumerate(items, start=2):
        kind, x, y, w, h = item[:5]
        if kind == "text":
            zone = el(root, "zone", dict(box(x, y, w, h), id=str(number), **{"type-v2": "text"}))
            runs(zone, [(item[5], item[6])])
        else:
            attrs = dict(box(x, y, w, h), id=str(number), name=item[5])
            if not item[6]:
                attrs["show-title"] = "false"
            el(root, "zone", attrs)
    el(board, "simple-id", {"uuid": guid("dashboard", name)})
    return [item[5] for item in items if item[0] == "sheet"]


HEAD = {"bold": "true", "fontsize": "16"}
SUB = {"fontsize": "11"}
NOTE = {"fontsize": "9"}
PERIOD = "2025 orders only. These figures do not update."


# ---- Ticket 07: Delivery page ---------------------------------------------------------------
def delivery_page(boards):
    notes = [
        "33 delivered orders have no usable delivery date and are left out.",
        "Orders from 11–24 August 2025 are missing. We do not know how many of them were late.",
        "The order of Alexandria, Mansoura and Giza is not certain.",
        "We have not tested whether the differences between cities are bigger than chance. "
        "Aswan has the fewest orders of the known cities.",
        "23 delivered orders have no known city.",
        "The data does not show why orders are late, or whether another delivery company would do better.",
    ]
    items = [
        ("text", 8, 8, 1184, 40, "Aswan and Tanta had the highest late rates in 2025", HEAD),
        ("text", 8, 48, 760, 30, "Late = delivered at least one day after the promised date.", SUB),
        ("text", 768, 48, 424, 30, PERIOD, SUB),
        ("sheet", 8, 86, 1184, 522, "Late rate by city", False),
    ]
    items += [("text", 8, 614 + 29 * i, 1184, 29, note, {"fontsize": "10"}) for i, note in enumerate(notes)]
    return dashboard(boards, "Delivery", items)


# ---- Ticket 13: Sales page ------------------------------------------------------------------
def sales_page(boards):
    items = [
        ("text", 8, 4, 300, 36, "Sales 2025", HEAD),
        ("text", 640, 8, 552, 30, PERIOD, SUB),
        # Left column: totals, then the two category charts.
        ("sheet", 8, 40, 276, 86, "Revenue 2025", True),
        ("sheet", 284, 40, 276, 86, "Units sold 2025", True),
        ("text", 8, 126, 552, 24, "Totals are too low: 11–24 Aug orders are missing.", NOTE),
        ("text", 8, 150, 552, 24,
         "Orders from 11–24 August 2025 are missing, so August and the yearly totals are too low.", NOTE),
        ("text", 8, 174, 552, 24, "Includes the wholesale order of 2025-11-09 (148,400.00).", NOTE),
        ("sheet", 8, 200, 552, 226, "Revenue by category", True),
        ("text", 8, 426, 552, 40,
         "Toys includes a wholesale order of 148,400.00. Without it: 334,809.50, just below Beauty.", NOTE),
        ("sheet", 8, 468, 552, 226, "Units by category", True),
        ("text", 8, 694, 552, 40,
         "Toys includes 400 units from one wholesale order, so do not read it as the most popular category.", NOTE),
        # Right column: the monthly charts.
        ("sheet", 568, 40, 624, 246, "Revenue by month", True),
        ("text", 568, 286, 624, 40,
         "Aug is incomplete (11–24 Aug missing). Nov is highest only because of one wholesale order; "
         "without it, March is highest (580,463.00).", NOTE),
        ("sheet", 568, 328, 624, 382, "Category revenue by month", True),
        ("text", 568, 710, 624, 24, "Each category has its own scale.", NOTE),
        # Footnote.
        ("text", 8, 738, 1184, 58,
         "Revenue is not profit. It includes VAT, and returns are not subtracted. Not included: 18 orders with "
         "no items (36,519.00) and 25 items with no order (18,815.00). Included: 15 free units, and four "
         "orders that may have been entered twice (3,047.00).", NOTE),
    ]
    return dashboard(boards, "Sales", items)


# --------------------------------------------------------------------------------------------
# Workbook
# --------------------------------------------------------------------------------------------
def workbook(directory):
    book = ET.Element("workbook", {"original-version": VERSION, "source-build": "0.0.0 (0000.0.0.0)",
                                   "source-platform": "mac", "version": VERSION})
    el(el(book, "document-format-change-manifest"), "ManifestByVersion")
    delivery, sales = delivery_source(), sales_source()
    sources = el(book, "datasources")
    delivery.xml(sources, directory)
    sales.xml(sources, directory)

    sheets = el(book, "worksheets")
    late_rate_sheet(sheets, delivery)
    total_sheets(sheets, sales)
    category_sheets(sheets, sales)
    monthly_sheet(sheets, sales, "Revenue by month", "How did revenue change by month?",
                  "calc_total_warning", "calc_total_warning_value", by_category=False)
    monthly_sheet(sheets, sales, "Category revenue by month", "Monthly revenue by category",
                  "calc_category_warning", "calc_category_warning_value", by_category=True)

    boards = el(book, "dashboards")
    pages = {"Delivery": delivery_page(boards), "Sales": sales_page(boards)}

    windows = el(book, "windows")
    for sheet in sheets:
        window = el(windows, "window", {"class": "worksheet", "hidden": "true", "name": sheet.get("name")})
        cards = el(window, "cards")
        left = el(el(cards, "edge", {"name": "left"}), "strip", {"size": "160"})
        for card in ("pages", "filters", "marks"):
            el(left, "card", {"type": card})
        top = el(cards, "edge", {"name": "top"})
        for card in ("columns", "rows", "title"):
            el(el(top, "strip", {"size": "2147483647"}), "card", {"type": card})
        el(window, "simple-id", {"uuid": guid("window", sheet.get("name"))})
    for name, shown in pages.items():
        attrs = {"class": "dashboard", "name": name}
        if name == "Delivery":
            attrs["maximized"] = "true"  # the tab the workbook opens on
        window = el(windows, "window", attrs)
        viewpoints = el(window, "viewpoints")
        for sheet in shown:
            el(el(viewpoints, "viewpoint", {"name": sheet}), "zoom", {"type": "entire-view"})
        el(window, "active", {"id": "-1"})
        el(window, "simple-id", {"uuid": guid("window", name)})
    return book


def to_bytes(directory):
    book = workbook(directory)  # not indented: that would add whitespace inside formatted text
    return b"<?xml version='1.0' encoding='utf-8' ?>\n" + ET.tostring(book, encoding="utf-8") + b"\n"


# ---- Ticket 14: package ---------------------------------------------------------------------
def package():
    """The .twb at the root and the five input files under Data/."""
    def add(archive, name, content):
        info = zipfile.ZipInfo(name, date_time=(2027, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        archive.writestr(info, content)

    with zipfile.ZipFile(TWBX, "w") as archive:
        add(archive, TWB.name, to_bytes("Data"))
        for name in DATA_FILES:
            add(archive, f"Data/{name}", (DATA / name).read_bytes())


def main():
    TWB.write_bytes(to_bytes("data"))
    package()
    print("Wrote", TWB.name, "and", TWBX.name)


if __name__ == "__main__":
    main()
