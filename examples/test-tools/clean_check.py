"""Compare data/clean with the answer key. Usage: clean_check.py <project> <answer-key.json>"""
import csv, json, sys
from pathlib import Path
proj, K = Path(sys.argv[1]), json.load(open(sys.argv[2]))
P, V = {k.split()[0]: v for k, v in K["problems"].items()}, {k.split()[0]: v for k, v in K["valid"].items()}
def load(d, n):
    f = proj / d / f"{n}.csv"
    return list(csv.DictReader(open(f, encoding="utf-8"))) if f.exists() else None
names = ["customers", "products", "orders", "order_items", "returns"]
raw, cl = {n: load("data/raw", n) for n in names}, {n: load("data/clean", n) for n in names}
print("files in data/clean:", sorted(p.name for p in (proj/"data/clean").glob("*")))
for n in names:
    if cl[n] is None: print("MISSING", n); continue
    print(n, "raw", len(raw[n]), "clean", len(cl[n]), "columns", list(cl[n][0]))
idc = dict(customers="customer_id", products="product_id", orders="order_id", order_items="order_item_id", returns="return_id")
C = {n: {} for n in names}
for n in names:
    for r in cl[n] or []: C[n].setdefault(r[idc[n]], []).append(r)
def rows(n, ids): return {i: C[n].get(i, []) for i in ids}
def show(label, n, ids, cols=(), k=3):
    r = rows(n, ids); there = sum(bool(v) for v in r.values()); multi = sum(len(v) > 1 for v in r.values())
    ex = [[x.get(c) for c in ((idc[n],) + tuple(cols) + tuple(q for q in x if q.startswith(("is_", "has_")) or "flag" in q or "issue" in q or "valid" in q))] for v in list(r.values())[:k] for x in v]
    print(f"\n{label}: {len(ids)} ids, kept {there}, still repeated {multi}\n   ", ex)
show("P1 order copies", "orders", P["P1"]); show("P15 item copies", "order_items", P["P15"])
show("P2 second ids", "customers", [b for a, b in P["P2"]], ("city",)); show("P3 city", "customers", P["P3"], ("city",))
from collections import Counter
print("   city values:", Counter(r.get("city") for r in cl["customers"] or []))
show("P4 app dates", "orders", P["P4"], ("order_date",))
t = {r["order_id"]: r for r in raw["orders"]}
def iso(d): return "-".join(reversed(d.split("/"))) if "/" in d else d
print("   wrong order_date:", sum(1 for v in C["orders"].values() for r in v if r.get("order_date", "")[:10] != iso(t[r["order_id"]]["order_date"])))
for p in ("P5a", "P5b", "P6a"): show(p, "orders", P[p], ("order_date", "delivery_date", "status"))
show("P6b", "customers", P["P6b"], ("city",)); show("P7", "order_items", P["P7"], ("unit_price",))
show("P8", "order_items", P["P8"]); show("P9", "orders", P["P9"]); show("P10", "orders", P["P10"], ("order_total",))
show("P11", "orders", P["P11"]); show("P13", "products", P["P13"], ("category",)); show("P14", "orders", P["P14"], ("customer_id",)); show("P16", "order_items", P["P16"], ("quantity", "unit_price"))
print("\n===== valid data removed or changed by mistake =====")
bad = set(sum((P[p] for p in ("P1", "P5a", "P5b", "P6a", "P9", "P10", "P11", "P14")), []))
def gone(n, allowed):
    ids = {r[idc[n]] for r in raw[n]} - set(C[n]); return sorted(ids - set(allowed))
print("orders lost, no planted reason:", gone("orders", bad)[:20]); print("items lost, no planted reason:", len(gone("order_items", P["P8"])), gone("order_items", P["P8"])[:20])
print("   of these, in test orders:", sum(1 for r in raw["order_items"] if r["order_item_id"] in gone("order_items", P["P8"]) and r["order_id"] in P["P11"]))
print("customers lost:", gone("customers", [b for a, b in P["P2"]] + ["C0999"])); print("products lost:", gone("products", [])); print("returns lost:", gone("returns", []))
print("V2 twins kept:", all(C["orders"].get(x) for p in V["V2"] for x in p)); print("V3 wholesale:", [[x for x in cl["order_items"] if x["order_id"] == V["V3"][0]]])
print("V4 kept:", sum(bool(C["orders"].get(x)) for x in V["V4"]), "/", len(V["V4"])); print("V5 gifts kept:", sum(bool(C["order_items"].get(x)) for x in V["V5"]), "/", len(V["V5"]))
print("V6 same-name ids kept:", all(C["customers"].get(x) for p in V["V6"] for x in p))
print("V8 leading zeros kept:", sum(1 for x in V["V8"] for r in C["customers"].get(x, []) if r.get("postal_code", "").startswith("0")), "/", len(V["V8"]))
# untouched values
def num(x):
    try: return round(float(x.replace("EGP", "").replace(",", "")), 2)
    except Exception: return x
skip = {"orders": {"order_date", "promised_date", "delivery_date"}, "customers": {"city", "customer_id"}, "products": {"category"}, "order_items": set(), "returns": set()}
for n in names:
    ch = Counter(); rr = {r[idc[n]]: r for r in raw[n]}; ex = {}
    for i, v in C[n].items():
        for r in v:
            for c in r:
                if c in rr.get(i, {}) and c not in skip[n] and num(r[c]) != num(rr[i][c]): ch[c] += 1; ex[c] = (i, rr[i][c], r[c])
    print("values changed in", n, dict(ch), ex)
for c in ("promised_date", "delivery_date"):
    d = [(r["order_id"], iso(t[r["order_id"]][c]), r.get(c)) for v in C["orders"].values() for r in v if r.get(c, "")[:10] != iso(t[r["order_id"]][c])]
    print("changed", c, len(d), "outside planted:", [x for x in d if x[0] not in P["P5a"] + P["P5b"] + P["P6a"]][:5])
