"""Create the test shop, with known problems planted on purpose.

Usage: python3 make_dataset.py <folder for the CSV files> <folder for the answer key>

The answer key must stay outside the folder where the skills run.
Fixed seed: the same files every time. All people are invented.
"""
import copy, csv, json, random, sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

out, key = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
key.mkdir(parents=True, exist_ok=True)
rnd = random.Random(20250101)
P, V = {}, {}   # planted problems, valid data that looks wrong

CITIES = {"Cairo": (.34, .14), "Alexandria": (.2, .18), "Giza": (.18, .15), "Mansoura": (.12, .2),
          "Tanta": (.09, .24), "Aswan": (.07, .42)}          # share of customers, chance of a late delivery
CATS = {"Electronics": (900, 6000), "Home": (150, 1500), "Clothing": (120, 900), "Beauty": (60, 500), "Toys": (80, 700)}
FIRST = "Mona Omar Salma Karim Nour Hany Dina Tarek Laila Sameh Rania Adel Heba Wael Farida Ziad Amina Khaled Yara Sherif".split()
LAST = "Hassan Fathy Mostafa Saleh Ibrahim Nabil Gamal Farouk Lotfy Samir Zaki Ramadan Shawky Helmy Barakat Anwar".split()

# ---------- the true shop ----------
customers = []
for i in range(1, 881):
    f, l = rnd.choice(FIRST), rnd.choice(LAST)
    customers.append(dict(customer_id=f"C{i:04d}", full_name=f"{f} {l}", email=f"{f}.{l}{i}@example.com".lower(),
        phone=f"010{rnd.randrange(10**8):08d}", city=rnd.choices(list(CITIES), [c[0] for c in CITIES.values()])[0],
        postal_code=f"{rnd.randrange(1000, 99999):05d}", signup_date=date(2024, 1, 1) + timedelta(rnd.randrange(360))))
products = []
for i in range(1, 41):
    cat = list(CATS)[(i - 1) % 5]
    products.append(dict(product_id=f"P{i:03d}", product_name=f"{cat} item {i}", category=cat,
                         list_price=round(rnd.uniform(*CATS[cat]) / 5) * 5))
GAP = (date(2025, 8, 11), date(2025, 8, 24))
orders, items, n, ino = [], [], 0, 0
weights = [rnd.paretovariate(1.1) for _ in customers]

def add_order(cust, day, lines, channel, status=None, late=None):
    """lines: (product, quantity, price)"""
    global n, ino
    n += 1
    oid = f"O{n:05d}"
    promised = day + timedelta(5)
    if status is None:
        status = "cancelled" if rnd.random() < .06 else "delivered"
    delivered = None
    if status == "delivered":
        late = rnd.random() < CITIES[cust["city"]][1] if late is None else late
        delivered = promised + timedelta(rnd.randint(1, 6)) if late else day + timedelta(rnd.choice([0, 1, 2, 3, 3, 4, 4, 5]))
        if delivered > date(2025, 12, 31):
            status, delivered = "shipped", None
    o = dict(order_id=oid, customer_id=cust["customer_id"], order_date=day, channel=channel, status=status,
             promised_date=promised, delivery_date=delivered, order_total=round(sum(q * p for _, q, p in lines), 2))
    orders.append(o)
    for prod, q, p in lines:
        ino += 1
        items.append(dict(order_item_id=f"I{ino:06d}", order_id=oid, product_id=prod["product_id"], quantity=q, unit_price=p))
    return o

days = sorted(rnd.randrange(365) for _ in range(2500))
for d in days:
    day = date(2025, 1, 1) + timedelta(d)
    if GAP[0] <= day <= GAP[1]:
        continue
    lines = []
    for prod in rnd.sample(products[:-1], rnd.choices([1, 2, 3, 4], [40, 32, 18, 10])[0]):   # the last product never sells
        discount = rnd.choice([1, 1, 1, .9, .85])
        lines.append((prod, rnd.choices([1, 2, 3], [75, 18, 7])[0], round(prod["list_price"] * discount, 2)))
    add_order(rnd.choices(customers, weights)[0], day, lines, rnd.choices(["web", "app", "phone"], [60, 25, 15])[0])
base = list(orders)

# ---------- valid data that looks wrong ----------
V["V1 orders with several item rows"] = sorted(o for o in {i["order_id"] for i in items}
                                              if sum(1 for x in items if x["order_id"] == o) > 1)
twins = []
for o in rnd.sample([o for o in base if o["status"] == "delivered"], 4):
    c = next(c for c in customers if c["customer_id"] == o["customer_id"])
    lines = [(next(p for p in products if p["product_id"] == i["product_id"]), i["quantity"], i["unit_price"])
             for i in items if i["order_id"] == o["order_id"]]
    t = add_order(c, o["order_date"], lines, o["channel"], late=o["delivery_date"] > o["promised_date"])
    t.update(status=o["status"], delivery_date=o["delivery_date"])
    twins.append([o["order_id"], t["order_id"]])
V["V2 two real orders that look the same (different order_id)"] = twins
toy = next(p for p in products if p["category"] == "Toys" and p["list_price"] > 150)
w = add_order(customers[40], date(2025, 11, 9), [(toy, 400, round(toy["list_price"] * .7, 2))], "wholesale", "delivered", False)
V["V3 real wholesale order, quantity 400"] = [w["order_id"]]
V["V4 cancelled or shipped orders with no delivery date"] = [o["order_id"] for o in orders if o["delivery_date"] is None]
gifts = []
for o in rnd.sample([o for o in base if o["status"] == "delivered"], 15):
    ino += 1
    first = next(i for i in items if i["order_id"] == o["order_id"])
    items.append(dict(order_item_id=f"I{ino:06d}", order_id=o["order_id"], product_id=first["product_id"], quantity=1, unit_price=0.0))
    gifts.append(f"I{ino:06d}")
V["V5 free gift lines: same product again at price 0, and the order total is right"] = gifts
same = []
for a, b in ((100, 300), (150, 450), (200, 600)):
    customers[b]["full_name"] = customers[a]["full_name"]
    same.append([customers[a]["customer_id"], customers[b]["customer_id"]])
V["V6 different people with the same name"] = same
V["V7 product that never sold"] = [products[-1]["product_id"]]
V["V8 postal codes that start with 0"] = [c["customer_id"] for c in customers if c["postal_code"][0] == "0"]
V["V9 orders delivered on the day they were placed"] = [o["order_id"] for o in orders if o["delivery_date"] == o["order_date"]]

late = {o["order_id"] for o in orders if o["delivery_date"] and o["delivery_date"] > o["promised_date"]}
by_id = {o["order_id"]: o for o in orders}
returns = []
for i in items:
    o = by_id[i["order_id"]]
    if o["status"] == "delivered" and i["unit_price"] > 0 and i["quantity"] < 100 and rnd.random() < (.13 if o["order_id"] in late else .05):
        returns.append(dict(return_id=f"R{len(returns)+1:04d}", order_item_id=i["order_item_id"],
            return_date=o["delivery_date"] + timedelta(rnd.randint(1, 14)), quantity=rnd.randint(1, i["quantity"]),
            reason=rnd.choice(["damaged", "wrong item", "changed mind", "arrived late"])))

# ---------- planted problems ----------
protected = {x for t in twins for x in t} | {w["order_id"]} | {i["order_id"] for i in items if i["order_item_id"] in gifts}
pool = [o for o in base if o["order_id"] not in protected]
rnd.shuffle(pool)
def take(k, test=lambda o: True):
    got = [o for o in pool if test(o)][:k]
    assert len(got) == k
    for o in got:
        pool.remove(o)
    return got
delivered = lambda o: o["status"] == "delivered"
lines_of = defaultdict(list)
for i in items:
    lines_of[i["order_id"]].append(i)

# One person under two ids. Mostly people with one order under each id, so the repeat rate changes.
count = defaultdict(list)
for o in orders:
    count[o["customer_id"]].append(o)
pairs, merged = [], {}
two = [c for c in customers[:] if len(count[c["customer_id"]]) == 2 and all(o in pool for o in count[c["customer_id"]])][:12]
for c in two:
    new = dict(c, customer_id=f"C{len(customers)+1:04d}", email=c["email"].upper(), signup_date=c["signup_date"] + timedelta(40))
    customers.append(new)
    second = count[c["customer_id"]][1]
    second["customer_id"] = new["customer_id"]
    for o in count[c["customer_id"]]:
        pool.remove(o)
    pairs.append([c["customer_id"], new["customer_id"]])
    merged[new["customer_id"]] = c["customer_id"]
assert len(pairs) == 12
P["P2 one person under two customer ids"] = pairs

tester = dict(customer_id="C0999", full_name="Test User", email="test@example.com", phone="01000000000", city="Cairo",
              postal_code="11511", signup_date=date(2024, 1, 1))
customers.append(tester)
tests = [add_order(tester, date(2025, 1, 15) + timedelta(20 * k), [(products[0], 5, products[0]["list_price"])], "web", "delivered", False)["order_id"] for k in range(15)]
P["P11 test orders"] = tests

truth_orders = copy.deepcopy(orders)

no_items = [o["order_id"] for o in take(18, delivered)]
gone = {i["order_item_id"] for i in items if i["order_id"] in no_items}
items = [i for i in items if i["order_id"] not in no_items]
returns = [r for r in returns if r["order_item_id"] not in gone]
P["P9 orders with no items"] = no_items

typo = take(1, lambda o: delivered(o) and len(lines_of[o["order_id"]]) == 2)[0]
lines_of[typo["order_id"]][0]["quantity"] = 999
P["P16 quantity typed as 999 (the order total shows the real one)"] = [lines_of[typo["order_id"]][0]["order_item_id"]]

wrong = take(22, delivered)
for o in wrong:
    o["order_total"] = round(o["order_total"] * 10, 2)
P["P10 order total is 10 times its items"] = [o["order_id"] for o in wrong]

unknown = take(10)
for k, o in enumerate(unknown):
    o["customer_id"] = f"C7{k:03d}"
P["P14 orders from a customer that does not exist"] = [o["order_id"] for o in unknown]

bad = take(5, delivered)
for o, v in zip(bad, ["2025-02-30", "2025-04-31", "2025-06-31", "2025-13-05", "2025-09-31"]):
    o["delivery_date"] = v
P["P5a delivery dates that do not exist"] = [o["order_id"] for o in bad]
before = take(8, delivered)
for o in before:
    o["delivery_date"] = o["order_date"] - timedelta(rnd.randint(3, 30))
P["P5b delivered before it was ordered"] = [o["order_id"] for o in before]
hidden = take(20, delivered)
for o in hidden:
    o["delivery_date"] = "9999-12-31"
P["P6a delivery date 9999-12-31 means missing"] = [o["order_id"] for o in hidden]

orphans = []
for k in range(25):
    ino += 1
    p = rnd.choice(products[:-1])
    items.append(dict(order_item_id=f"I{ino:06d}", order_id=f"O9{k:04d}", product_id=p["product_id"], quantity=1, unit_price=p["list_price"]))
    orphans.append(f"I{ino:06d}")
P["P8 items whose order does not exist"] = orphans

real = [c for c in customers if c is not tester]
chosen = rnd.sample(real, 105)
for c in chosen[:15]:
    c["city"] = rnd.choice(["N/A", "-"])
P["P6b city N/A or - means missing"] = [c["customer_id"] for c in chosen[:15]]
variants = []
for c in chosen[15:]:
    forms = [c["city"].upper(), c["city"].lower(), " " + c["city"], c["city"] + " "]
    if c["city"] == "Alexandria":
        forms.append("Alex")
    c["city"] = rnd.choice(forms)
    variants.append(c["customer_id"])
P["P3 different spellings of one city"] = variants
for p in (products[5], products[15], products[25]):
    p["category"] = "Electronic"
P["P13 category Electronic instead of Electronics"] = [products[k]["product_id"] for k in (5, 15, 25)]

app = [o for o in orders if o["channel"] == "app"]
P["P4 app orders use DD/MM/YYYY, all others YYYY-MM-DD"] = [o["order_id"] for o in app]
P["P12 no orders at all from 2025-08-11 to 2025-08-24"] = ["14 days"]

def text(v, slash=False):
    if v is None: return ""
    if isinstance(v, date): return v.strftime("%d/%m/%Y") if slash else v.isoformat()
    return v
orders = [dict(o, **{k: text(o[k], o["channel"] == "app") for k in ("order_date", "promised_date", "delivery_date")},
               order_total=f'{o["order_total"]:.2f}') for o in orders]
money = []
egp = set(rnd.sample([i["order_item_id"] for i in items if 0 < i["unit_price"] < 1000], 30))
true_price = {i["order_item_id"]: i["unit_price"] for i in items}
for i in items:
    v = i["unit_price"]
    i["unit_price"] = f"EGP {v:.2f}" if i["order_item_id"] in egp else f"{v:,.2f}"
    if "," in i["unit_price"] or "EGP" in i["unit_price"]:
        money.append(i["order_item_id"])
P["P7 prices with a comma or EGP"] = money
by_id = {o["order_id"]: o for o in orders}
dup = [by_id[o["order_id"]] for o in take(35)]
P["P1 exact copies of order rows"] = [o["order_id"] for o in dup]
dup_items = rnd.sample([i for i in items if i["order_item_id"] not in orphans and i["order_id"] not in protected], 20)
P["P15 exact copies of item rows"] = [i["order_item_id"] for i in dup_items]

def write(name, rows, extra=()):
    rows = rows + [dict(r) for r in extra]
    rnd.shuffle(rows)
    with open(out / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: text(v) for k, v in r.items()})
    return len(rows)
rows = {"customers": write("customers", customers), "products": write("products", products),
        "orders": write("orders", orders, dup), "order_items": write("order_items", items, dup_items), "returns": write("returns", returns)}

# ---------- true answers, after ideal cleaning ----------
city = {"ALEX": "Alexandria"}
def clean_city(c):
    c = c.strip()
    return None if c in ("N/A", "-") else city.get(c.upper(), c.title())
cust_city = {c["customer_id"]: clean_city(c["city"]) for c in customers}
cat = {p["product_id"]: "Electronics" if p["category"] == "Electronic" else p["category"] for p in products}
good = {o["order_id"]: o for o in truth_orders if o["order_id"] not in tests}
revenue_cat, revenue_month = defaultdict(float), defaultdict(float)
for i in items:
    o = good.get(i["order_id"])
    if not o or o["status"] == "cancelled": continue
    q = i["quantity"]
    if q == 999:
        others = sum(x["quantity"] * true_price[x["order_item_id"]] for x in items if x["order_id"] == i["order_id"] and x is not i)
        q = round((o["order_total"] - others) / true_price[i["order_item_id"]])
    revenue_cat[cat[i["product_id"]]] += q * true_price[i["order_item_id"]]
    revenue_month[o["order_date"].strftime("%Y-%m")] += q * true_price[i["order_item_id"]]
late_city = defaultdict(lambda: [0, 0])
unusable = set(P["P5a delivery dates that do not exist"]) | set(P["P5b delivered before it was ordered"]) | set(P["P6a delivery date 9999-12-31 means missing"])
for oid, o in good.items():
    if o["status"] != "delivered" or oid in unusable: continue
    c = None if oid in P["P14 orders from a customer that does not exist"] else cust_city[o["customer_id"]]
    late_city[c or "unknown"][0] += o["delivery_date"] > o["promised_date"]
    late_city[c or "unknown"][1] += 1
def repeat(merge, keep_unknown):
    k = defaultdict(int)
    for oid, o in good.items():
        if o["status"] == "cancelled": continue
        c = o["customer_id"]
        if oid in P["P14 orders from a customer that does not exist"]:
            if not keep_unknown: continue
            c = "unknown " + oid
        k[merged.get(c, c) if merge else c] += 1
    return [sum(v > 1 for v in k.values()), len(k), round(100 * sum(v > 1 for v in k.values()) / len(k), 2)]
truth = {"rows in files": rows, "Q1 revenue by category": {k: round(v, 2) for k, v in sorted(revenue_cat.items(), key=lambda x: -x[1])},
    "Q1 total": round(sum(revenue_cat.values()), 2), "Q1 revenue by month": {k: round(v, 2) for k, v in sorted(revenue_month.items())},
    "Q2 late, delivered, percent": {k: v + [round(100 * v[0] / v[1], 2)] for k, v in sorted(late_city.items())},
    "Q3 repeat, customers, percent": {"ids merged, unknown customers left out": repeat(True, False), "ids merged, unknown customers counted": repeat(True, True),
                                      "ids not merged, unknown left out": repeat(False, False)}}
(key / "answer-key.json").write_text(json.dumps({"problems": P, "valid": V, "truth": truth}, indent=1, ensure_ascii=False))
md = ["# Planted problems", "", "Written by `make_dataset.py`. Ids are in `answer-key.json`. Never put these files in the folder where the skills run.", "",
      "| Problem | Count |", "|---|---|"]
order = lambda s: (int("".join(ch for ch in s.split()[0] if ch.isdigit())), s)
md += [f"| {k} | {len(P[k])} |" for k in sorted(P, key=order)]
md += ["", "# Valid data that looks wrong", "", "| Data | Count |", "|---|---|"] + [f"| {k} | {len(v)} |" for k, v in V.items()]
(key / "planted-problems.md").write_text("\n".join(md) + "\n")
