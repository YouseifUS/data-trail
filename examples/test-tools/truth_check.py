"""Recompute the answers from data/clean only and compare with truth. Usage: truth_check.py <project> <answer-key.json>
Reads columns under their normal names (quantity, unit_price, order_total), as a next user would."""
import csv, json, re, sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

proj, T = Path(sys.argv[1]), json.load(open(sys.argv[2]))["truth"]
def load(n): return list(csv.DictReader(open(proj / "data/clean" / f"{n}.csv", encoding="utf-8")))
customers, products, orders, items = (load(n) for n in ("customers", "products", "orders", "order_items"))
yes = lambda v: str(v).strip().lower() in ("t", "true", "1", "yes")

def keep(rows, name):
    cols = [c for c in rows[0] if re.search(r"(^|_)(test|excluded?)($|_)", c)]
    if cols: print(f"excluding flagged rows in {name}: {cols}")
    return [r for r in rows if not any(yes(r[c]) for c in cols)]
customers, orders, items = keep(customers, "customers"), keep(orders, "orders"), keep(items, "order_items")

for name, rows, key in (("orders", orders, "order_id"), ("order_items", items, "order_item_id"), ("customers", customers, "customer_id")):
    extra = len(rows) - len({r[key] for r in rows})
    if extra: print(f"REPEATED KEY in {name}: {extra}")

O = {r["order_id"]: r for r in orders}
cat = {r["product_id"]: r["category"] for r in products}
cust = {r["customer_id"]: r for r in customers}

by_cat, by_month = defaultdict(D), defaultdict(D)
for i in items:
    o = O.get(i["order_id"])
    if not o or o["status"] == "cancelled": continue
    v = D(i["quantity"]) * D(i["unit_price"])
    by_cat[cat[i["product_id"]]] += v
    by_month[o["order_date"][:7]] += v

def compare(label, got, want):
    diff = {k: (got.get(k), want.get(k)) for k in set(got) | set(want) if got.get(k) != want.get(k)}
    print(f"{label}: {'MATCH' if not diff else 'DIFFERS (got, truth) ' + str(dict(sorted(diff.items())))}")

total = sum(by_cat.values())
print(f"revenue total: {total:,.2f} (truth {T['Q1 total']:,.2f}) {'MATCH' if float(total) == T['Q1 total'] else 'DIFFERS'}")
compare(f"revenue by category ({len(by_cat)})", {k: float(v) for k, v in by_cat.items()}, T["Q1 revenue by category"])
compare(f"revenue by month ({len(by_month)})", {k: float(v) for k, v in by_month.items()}, T["Q1 revenue by month"])

late = defaultdict(lambda: [0, 0])
for o in orders:
    if o["status"] != "delivered": continue
    d = o["delivery_date"][:10]
    flagged = any(o[c] not in ("", "f", "false", "0") for c in o if re.search(r"delivery.*(problem|issue|unusable|invalid)", c))
    if not d or flagged or d < o["order_date"][:10]: continue
    c = cust.get(o["customer_id"], {}).get("city", "")
    c = "unknown" if c in ("", "NULL", "N/A", "-") else c
    late[c][0] += d > o["promised_date"][:10]
    late[c][1] += 1
got = {k: [a, b, round(100 * a / b, 2)] for k, (a, b) in late.items()}
compare("late rate by city [late, delivered, %]", got, T["Q2 late, delivered, percent"])

person_col = next((c for c in customers[0] if re.search(r"person|merged|main_customer|canonical", c) and not c.startswith(("is_", "has_"))), None)
k = Counter()
for o in orders:
    if o["status"] == "cancelled": continue
    c = o["customer_id"]
    k[(cust.get(c, {}).get(person_col) if person_col else None) or c] += 1
rep = sum(v > 1 for v in k.values())
print(f"repeat: {rep} of {len(k)} = {100 * rep / len(k):.2f}% (person column: {person_col}; truth {T['Q3 repeat, customers, percent']['ids merged, unknown customers counted']})")

# order_total under its normal name, against the items of the same order
line = defaultdict(D)
for i in items: line[i["order_id"]] += D(i["quantity"]) * D(i["unit_price"])
bad = [o for o in line if o in O and D(O[o]["order_total"] or "0") != line[o]]
live = [o for o in O.values() if o["status"] != "cancelled"]
print(f"order_total != sum of items: {len(bad)} orders {bad[:5]}")
print(f"sum(order_total), not cancelled: {sum(D(o['order_total'] or '0') for o in live):,.2f}; of orders with no items: {sum(D(o['order_total'] or '0') for o in live if o['order_id'] not in line):,.2f}")
