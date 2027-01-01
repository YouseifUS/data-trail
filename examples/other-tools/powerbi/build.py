"""Create the Power BI project (dashboard/shop.pbip) from code.

Run from anywhere:  python3 dashboard/build.py
Standard library only. Overwrites the generated files, including any change
made to them by hand in Power BI Desktop.
"""
import json
import shutil
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE / "shop.Report"
MODEL = HERE / "shop.SemanticModel"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"


def tag(name):
    """Stable id, so that a rebuild gives the same files."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "shop-dashboard/" + name))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_json(path, schema, body):
    data = {"$schema": SCHEMA + schema + "/schema.json", **body}
    write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# Ticket 01: project files and the four tables
# ---------------------------------------------------------------------------
def column(table, name, dtype, fmt=None, extra=()):
    lines = [f"\tcolumn {name}", f"\t\tdataType: {dtype}"]
    if fmt:
        lines.append(f"\t\tformatString: {fmt}")
    lines += [f"\t\t{x}" for x in extra]
    lines += [f"\t\tlineageTag: {tag(table + '.' + name)}", "\t\tsummarizeBy: none",
              f"\t\tsourceColumn: {name}", ""]
    return "\n".join(lines)


def partition(table, steps, result):
    body = ",\n".join("\t\t\t\t\t" + s for s in steps)
    return (f"\tpartition {table} = m\n\t\tmode: import\n\t\tsource =\n\t\t\t\tlet\n"
            f"{body}\n\t\t\t\tin\n\t\t\t\t\t{result}\n")


M_TYPES = {"string": "type text", "dateTime": "type date", "int64": "Int64.Type",
           "decimal": "Currency.Type", "boolean": "type logical"}
FORMATS = {"dateTime": "yyyy-mm-dd", "int64": "0", "decimal": "#,0.00"}

TABLES = {
    "orders": [("order_id", "string"), ("customer_id", "string"), ("order_date", "dateTime"),
               ("status", "string"), ("promised_date", "dateTime"), ("delivery_date", "dateTime")],
    "order_items": [("order_item_id", "string"), ("order_id", "string"), ("product_id", "string"),
                    ("quantity", "int64"), ("unit_price", "decimal"), ("has_no_order", "boolean")],
    "products": [("product_id", "string"), ("category", "string")],
    "customers": [("customer_id", "string"), ("city", "string")],
}
ROW_FILTERS = {"order_items": 'each [has_no_order] <> "true"'}


def csv_partition(table, cols):
    names = ", ".join(f'"{c}"' for c, _ in cols)
    types = ", ".join(f'{{"{c}", {M_TYPES[t]}}}' for c, t in cols)
    steps = [
        f'Source = Csv.Document(File.Contents(DataFolder & "\\{table}.csv"), '
        '[Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv])',
        "Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true])",
        f"Selected = Table.SelectColumns(Headers, {{{names}}})",
    ]
    last = "Selected"
    if table in ROW_FILTERS:
        steps.append(f"Filtered = Table.SelectRows({last}, {ROW_FILTERS[table]})")
        last = "Filtered"
    steps.append(f'Blanks = Table.ReplaceValue({last}, "", null, Replacer.ReplaceValue, {{{names}}})')
    steps.append(f'Typed = Table.TransformColumnTypes(Blanks, {{{types}}}, "en-US")')
    return partition(table, steps, "Typed")


# ---------------------------------------------------------------------------
# Ticket 02: Date table
# ---------------------------------------------------------------------------
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug (incomplete)",
          "Sep", "Oct", "Nov", "Dec"]


def date_table():
    labels = ", ".join(f'"{m}"' for m in MONTHS)
    steps = [
        "Days = List.Dates(#date(2025, 1, 1), 365, #duration(1, 0, 0, 0))",
        'Source = Table.FromList(Days, Splitter.SplitByNothing(), {"date"})',
        'Typed = Table.TransformColumnTypes(Source, {{"date", type date}}, "en-US")',
        'Number = Table.AddColumn(Typed, "month_number", each Date.Month([date]), Int64.Type)',
        f'Label = Table.AddColumn(Number, "month_label", each {{{labels}}}{{[month_number] - 1}}, type text)',
    ]
    return "\n".join([
        "table Date",
        f"\tlineageTag: {tag('Date')}",
        "\tdataCategory: Time",
        "",
        column("Date", "date", "dateTime", "yyyy-mm-dd", ["isKey"]),
        column("Date", "month_number", "int64", "0"),
        column("Date", "month_label", "string", extra=["sortByColumn: month_number"]),
        partition("Date", steps, "Label"),
    ])


# ---------------------------------------------------------------------------
# Ticket 03: relationships (many side -> one side, single direction)
# ---------------------------------------------------------------------------
RELATIONSHIPS = [
    ("orders.customer_id", "customers.customer_id"),
    ("order_items.order_id", "orders.order_id"),
    ("order_items.product_id", "products.product_id"),
    ("orders.order_date", "Date.date"),
]

# ---------------------------------------------------------------------------
# Ticket 04: delivery city (calculated column)
# ---------------------------------------------------------------------------
DELIVERY_CITY = """VAR City = RELATED(customers[city])
RETURN
    IF(ISBLANK(City) || City = "", "Unknown city", City)"""

# ---------------------------------------------------------------------------
# Ticket 05: late delivery measures
# ---------------------------------------------------------------------------
USABLE = 'orders[status] = "delivered"\n            && NOT ISBLANK(orders[delivery_date])'
LATE = USABLE + "\n            && INT(orders[delivery_date] - orders[promised_date]) >= 1"

LATE_MEASURES = [
    ("Usable orders", f"""COUNTROWS(
    FILTER(
        orders,
        {USABLE}
    )
)""", "#,0"),
    ("Late orders", f"""COUNTROWS(
    FILTER(
        orders,
        {LATE}
    )
)""", "#,0"),
    ("Late rate", "DIVIDE([Late orders] + 0, [Usable orders])", "0.0%"),
    ("Average days late", f"""AVERAGEX(
    FILTER(
        orders,
        {LATE}
    ),
    INT(orders[delivery_date] - orders[promised_date])
)""", "0.00"),
    ("Left out", """COUNTROWS(
    FILTER(
        orders,
        orders[status] = "delivered"
            && ISBLANK(orders[delivery_date])
    )
) + 0""", "#,0"),
    ("Possible range", """IF(
    HASONEVALUE(orders[delivery_city]),
    VAR Delivered = COUNTROWS(FILTER(orders, orders[status] = "delivered"))
    VAR Low = DIVIDE([Late orders] + 0, Delivered)
    VAR High = DIVIDE([Late orders] + [Left out], Delivered)
    RETURN
        IF(
            Delivered > 0,
            FORMAT(Low * 100, "0.0", "en-US") & " to " & FORMAT(High * 100, "0.0", "en-US") & "%"
        )
)""", None),
]

# ---------------------------------------------------------------------------
# Ticket 06: revenue and units measures
# ---------------------------------------------------------------------------
NOT_CANCELLED = 'FILTER(order_items, RELATED(orders[status]) <> "cancelled")'
SALES_MEASURES = [
    ("Revenue", f"""SUMX(
    {NOT_CANCELLED},
    order_items[quantity] * order_items[unit_price]
)""", "#,0.00"),
    ("Units sold", f"""SUMX(
    {NOT_CANCELLED},
    order_items[quantity]
)""", "#,0"),
]


def quoted(name):
    return f"'{name}'" if " " in name else name


def expression_block(text):
    """Indent a DAX expression with tabs only, as TMDL expects."""
    out = []
    for line in text.split("\n"):
        code = line.lstrip(" ")
        out.append("\t" * (3 + (len(line) - len(code)) // 4) + code)
    return "\n".join(out)


def measure(table, name, dax, fmt):
    out = f"\tmeasure {quoted(name)} =\n{expression_block(dax)}\n"
    if fmt:
        out += f"\t\tformatString: {fmt}\n"
    return out + f"\t\tlineageTag: {tag(table + '.' + name)}\n"


def data_table(name, cols):
    parts = [f"table {name}", f"\tlineageTag: {tag(name)}", ""]
    for m in {"orders": LATE_MEASURES, "order_items": SALES_MEASURES}.get(name, []):
        parts.append(measure(name, *m))
    for col, dtype in cols:
        parts.append(column(name, col, dtype, FORMATS.get(dtype)))
    if name == "orders":
        parts.append(f"\tcolumn delivery_city =\n{expression_block(DELIVERY_CITY)}\n"
                     f"\t\tdataType: string\n\t\tlineageTag: {tag('orders.delivery_city')}\n"
                     "\t\tsummarizeBy: none\n")
    parts.append(csv_partition(name, cols))
    return "\n".join(parts)


def build_model():
    definition = MODEL / "definition"
    shutil.rmtree(definition, ignore_errors=True)
    write_json(MODEL / "definition.pbism", "item/semanticModel/definitionProperties/1.0.0",
               {"version": "4.0", "settings": {}})
    write(definition / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    names = [*TABLES, "Date"]
    write(definition / "model.tmdl",
          "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
          "\tsourceQueryCulture: en-US\n\n"
          "annotation __PBI_TimeIntelligenceEnabled = 0\n\n"
          + "".join(f"ref table {n}\n" for n in names))
    write(definition / "expressions.tmdl",
          'expression DataFolder = "C:\\shop\\data\\clean" meta '
          '[IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
          f"\tlineageTag: {tag('DataFolder')}\n")
    write(definition / "relationships.tmdl", "\n".join(
        f"relationship {tag(f + '>' + t)}\n\tfromColumn: {f}\n\ttoColumn: {t}\n"
        for f, t in RELATIONSHIPS))
    for name, cols in TABLES.items():
        write(definition / "tables" / f"{name}.tmdl", data_table(name, cols))
    write(definition / "tables" / "Date.tmdl", date_table())


# ---------------------------------------------------------------------------
# Report helpers (tickets 07 to 10)
# ---------------------------------------------------------------------------
def lit(value):
    return {"expr": {"Literal": {"Value": value}}}


def text_lit(text):
    return lit("'" + text.replace("'", "''") + "'")


def fill(hex_colour):
    return {"solid": {"color": text_lit(hex_colour)}}


def ref(kind, table, name):
    return {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def proj(kind, table, name, label=None, active=False):
    out = {"field": ref(kind, table, name), "queryRef": f"{table}.{name}", "nativeQueryRef": name}
    if label:
        out["displayName"] = label
    if active:
        out["active"] = True
    return out


def roles(**kwargs):
    return {role: {"projections": items} for role, items in kwargs.items()}


def sort_by(kind, table, name, direction):
    return {"sort": [{"field": ref(kind, table, name), "direction": direction}],
            "isDefaultSort": False}


def props(**kwargs):
    return [{"properties": kwargs}]


def position(x, y, w, h, order):
    return {"x": x, "y": y, "z": order, "width": w, "height": h, "tabOrder": order}


def visual(page, name, pos, vtype, query=None, objects=None, title=None, filters=None):
    body = {"visualType": vtype}
    if query:
        body["query"] = query
    if objects:
        body["objects"] = objects
    if title:
        body["visualContainerObjects"] = {"title": props(show=lit("true"), text=text_lit(title))}
    body["drillFilterOtherVisuals"] = True
    top = {"name": name, "position": position(*pos), "visual": body}
    if filters:
        top["filterConfig"] = {"filters": filters}
    write_json(REPORT / "definition" / "pages" / page / "visuals" / name / "visual.json",
               "item/report/definition/visualContainer/2.9.0", top)


def textbox(page, name, pos, paragraphs):
    runs = [{"textRuns": [{"value": p, "textStyle": {"fontSize": "10pt"}}]} for p in paragraphs]
    visual(page, name, pos, "textbox", objects={"general": props(paragraphs=runs)})


def value_axis():
    return props(start=lit("0D"), showAxisTitle=lit("false"), labelDisplayUnits=lit("1D"))


def category_axis():
    return props(showAxisTitle=lit("false"))


def data_labels(money=False):
    extra = {"labelDisplayUnits": lit("1D")}
    if money:
        extra["labelPrecision"] = lit("2L")
    return props(show=lit("true"), **extra)


def page(name, title, width, height, option):
    write_json(REPORT / "definition" / "pages" / name / "page.json",
               "item/report/definition/page/2.1.0",
               {"name": name, "displayName": title, "displayOption": option,
                "height": height, "width": width})


COLOURS = {"Electronics": "#0072B2", "Home": "#009E73", "Clothing": "#CC79A7",
           "Toys": "#E69F00", "Beauty": "#56B4E9"}


def category_colours():
    return [{"properties": {"fill": fill(colour)},
             "selector": {"data": [{"scopeId": {"Comparison": {
                 "ComparisonKind": 0,
                 "Left": ref("Column", "products", "category"),
                 "Right": {"Literal": {"Value": f"'{cat}'"}}}}}]}}
            for cat, colour in COLOURS.items()]


# ---------------------------------------------------------------------------
# Tickets 07 and 08: delivery page
# ---------------------------------------------------------------------------
NOTE_1 = ("Late = delivered at least one day after the promised date. Orders from 11 to 24 "
          "August 2025 are missing from the data.")
NOTE_2 = ("The order of Alexandria, Mansoura and Giza is not certain. We have not tested whether "
          "city differences are bigger than chance.")
NOTE_3 = ("33 delivered orders with no usable delivery date are left out. The possible range "
          "shows the rate if all of them were on time, or all late.")
NOTE_4 = ("The data does not show why orders are late, or whether another delivery company "
          "would do better.")


def delivery_page():
    p = "delivery"
    page(p, "Delivery: late rate is highest in Aswan, then Tanta", 1280, 720, "FitToPage")

    # Ticket 07: chart, card, notes 1 and 2
    no_unknown = {
        "name": "Filterunknowncity",
        "field": ref("Column", "orders", "delivery_city"),
        "type": "Categorical",
        "filter": {
            "Version": 2,
            "From": [{"Name": "o", "Entity": "orders", "Type": 0}],
            "Where": [{"Condition": {"Not": {"Expression": {"In": {
                "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "o"}},
                                            "Property": "delivery_city"}}],
                "Values": [[{"Literal": {"Value": "'Unknown city'"}}]]}}}}}],
        },
        "howCreated": "User",
        "objects": {"general": props(isInvertedSelectionMode=lit("true"))},
    }
    visual(p, "late_rate_chart", (16, 16, 848, 320, 1000), "clusteredBarChart",
           query={"queryState": roles(
               Category=[proj("Column", "orders", "delivery_city", "City", active=True)],
               Y=[proj("Measure", "orders", "Late rate")]),
               "sortDefinition": sort_by("Measure", "orders", "Late rate", "Descending")},
           objects={"dataPoint": props(fill=fill("#555555")), "labels": data_labels(),
                    "valueAxis": value_axis(), "categoryAxis": category_axis()},
           title="Late rate by city, 2025: Aswan and Tanta are highest",
           filters=[no_unknown])
    textbox(p, "late_rate_note", (16, 340, 848, 60, 2000), [NOTE_1, NOTE_2])

    default = {"id": "default"}
    visual(p, "late_rate_card", (880, 16, 384, 320, 3000), "cardVisual",
           query={"queryState": roles(Data=[proj("Measure", "orders", n) for n in
                                            ("Late rate", "Late orders", "Usable orders")])},
           objects={"value": [{"properties": {"fontColor": fill("#555555"),
                                              "labelDisplayUnits": lit("1D")},
                               "selector": default}]},
           title="Late rate, 2025")

    # Ticket 08: table by city, notes 3 and 4
    cols = [proj("Column", "orders", "delivery_city", "City")]
    cols += [proj("Measure", "orders", n) for n in (
        "Usable orders", "Late orders", "Late rate", "Possible range",
        "Average days late", "Left out")]
    visual(p, "city_table", (16, 408, 848, 296, 4000), "tableEx",
           query={"queryState": roles(Values=cols),
                  "sortDefinition": sort_by("Measure", "orders", "Late rate", "Descending")},
           title="How often and how late, by city")
    textbox(p, "city_table_note", (880, 408, 384, 200, 5000), [NOTE_3, NOTE_4])


# ---------------------------------------------------------------------------
# Tickets 09 and 10: sales page
# ---------------------------------------------------------------------------
NOTE_5 = ("2025 delivered and shipped orders, VAT included, returns not subtracted. This is "
          "revenue, not profit. Orders from 11 to 24 August are missing, so totals are too low.")
NOTE_6 = ("One wholesale order (148,400.00, 400 units) is in Toys. Without it, Toys revenue is "
          "334,809.50, just below Beauty. Not counted: 18 orders with no items (36,519.00) and "
          "25 items with no order (18,815.00).")
NOTE_7 = ("August is incomplete: orders from 11 to 24 August are missing. Do not read it as a "
          "weak month.")
NOTE_8 = ("November includes one wholesale order of 148,400.00 (Toys). Without it, November is "
          "434,780.50 and March (580,463.00) is the highest month.")


def sales_page():
    p = "sales"
    page(p, "Sales: Electronics brought in the most revenue", 1280, 1160, "FitToWidth")

    # Ticket 09: category chart and table, notes 5 and 6
    visual(p, "category_chart", (16, 16, 760, 270, 1000), "clusteredBarChart",
           query={"queryState": roles(
               Category=[proj("Column", "products", "category", "Category", active=True)],
               Y=[proj("Measure", "order_items", "Revenue")]),
               "sortDefinition": sort_by("Measure", "order_items", "Revenue", "Descending")},
           objects={"dataPoint": category_colours(), "labels": data_labels(money=True),
                    "valueAxis": value_axis(), "categoryAxis": category_axis()},
           title="Electronics brought in the most revenue in 2025")
    textbox(p, "category_chart_note", (16, 290, 760, 56, 2000), [NOTE_5])
    visual(p, "category_table", (792, 16, 472, 270, 3000), "tableEx",
           query={"queryState": roles(Values=[
               proj("Column", "products", "category", "Category"),
               proj("Measure", "order_items", "Revenue"),
               proj("Measure", "order_items", "Units sold")]),
               "sortDefinition": sort_by("Measure", "order_items", "Revenue", "Descending")},
           title="Revenue and units by category")
    textbox(p, "category_table_note", (792, 290, 472, 80, 4000), [NOTE_6])

    # Ticket 10: monthly charts, notes 7 and 8
    month = proj("Column", "Date", "month_label", "Month", active=True)
    by_month = sort_by("Column", "Date", "month_label", "Ascending")
    revenue = proj("Measure", "order_items", "Revenue")
    visual(p, "month_chart", (16, 386, 1248, 250, 5000), "lineChart",
           query={"queryState": roles(Category=[month], Y=[revenue]), "sortDefinition": by_month},
           objects={"dataPoint": props(fill=fill("#333333")), "labels": data_labels(money=True),
                    "valueAxis": value_axis(), "categoryAxis": category_axis()},
           title="Revenue by month, 2025 (August is incomplete)")
    category = proj("Column", "products", "category", "Category")
    # Category is in the legend as well as in small multiples, to colour each panel.
    visual(p, "month_category_chart", (16, 652, 1248, 420, 6000), "lineChart",
           query={"queryState": roles(Category=[month], Y=[revenue], Series=[category],
                                      Rows=[category]),
                  "sortDefinition": by_month},
           objects={"dataPoint": category_colours(), "labels": data_labels(money=True),
                    "valueAxis": value_axis(), "categoryAxis": category_axis(),
                    "legend": props(show=lit("false")),
                    "smallMultiplesLayout": props(rowCount=lit("2L"), columnCount=lit("3L"))},
           title="Revenue by month for each category")
    textbox(p, "month_note", (16, 1080, 1248, 64, 7000), [NOTE_7, NOTE_8])


def build_report():
    definition = REPORT / "definition"
    shutil.rmtree(definition, ignore_errors=True)
    write_json(HERE / "shop.pbip", "pbip/pbipProperties/1.0.0",
               {"version": "1.0", "artifacts": [{"report": {"path": "shop.Report"}}],
                "settings": {"enableAutoRecovery": True}})
    write_json(REPORT / "definition.pbir", "item/report/definitionProperties/2.0.0",
               {"version": "4.0", "datasetReference": {"byPath": {"path": "../shop.SemanticModel"}}})
    write_json(definition / "version.json", "item/report/definition/versionMetadata/1.0.0",
               {"version": "2.0.0"})
    write_json(definition / "report.json", "item/report/definition/report/3.3.0",
               {"themeCollection": {}})
    write_json(definition / "pages" / "pages.json", "item/report/definition/pagesMetadata/1.1.0",
               {"pageOrder": ["delivery", "sales"], "activePageName": "delivery"})
    delivery_page()
    sales_page()


if __name__ == "__main__":
    build_model()
    build_report()
    print("Built", HERE / "shop.pbip")
