"""Creates a messy workbook and the expected tables. Usage: make_messy_workbook.py <out.xlsx> <expected.json>"""
import json, random, sys
from datetime import date, timedelta
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font
from openpyxl.comments import Comment
random.seed(7)
wb = Workbook(); ws = wb.active; ws.title = "Sales 2025"
red = PatternFill("solid", fgColor="FFFF9999"); bold = Font(bold=True)
ws["A1"] = "Nile Home Stores - Sales report 2025"; ws.merge_cells("A1:I1")
ws["A2"] = "Prepared by the branch managers. Red rows = cancelled."; ws.merge_cells("A2:I2")
# header on two rows: 4 and 5
for c, t in zip("ABCDE", ["Branch", "Item code", "Product", "Sale date", "Unit price (EGP)"]):
    ws[f"{c}4"] = t; ws.merge_cells(f"{c}4:{c}5")
ws["F4"] = "Quantity"; ws.merge_cells("F4:G4"); ws["F5"] = "Sold"; ws["G5"] = "Returned"
ws["H4"] = "Amount"; ws.merge_cells("H4:H5"); ws["I4"] = "Notes"; ws.merge_cells("I4:I5")
products = [(123, "Desk lamp", 250.5), (457, "Total Care Shampoo", 89.99), (1020, "Rug", 1200), (88, "Mug", 45.25), (31007, "Chair", 975)]
r = 6; sales = []; hidden = []; cancelled = []
def put(rec, branch_cell):
    global r
    b, code, p, d, price, q, ret, note = rec
    if branch_cell: ws[f"A{r}"] = b
    ws[f"B{r}"] = code; ws[f"B{r}"].number_format = "00000"
    ws[f"C{r}"] = p; ws[f"D{r}"] = d
    if isinstance(d, date): ws[f"D{r}"].number_format = "dd/mm/yyyy"
    ws[f"E{r}"] = price; ws[f"F{r}"] = q; ws[f"G{r}"] = ret; ws[f"I{r}"] = note
    ws[f"H{r}"] = None if (price in (None, "#N/A") or q is None) else round(price * q, 2)
    sales.append([b, f"{code:05d}", p, d.isoformat() if isinstance(d, date) else d, price, q, ret, ws[f"H{r}"].value, note]); r += 1
for bi, b in enumerate(["Cairo", "Giza", "Tanta"]):
    start = r
    for k in range(12):
        code, p, pr = random.choice(products)
        d = date(2025, 1, 5) + timedelta(days=random.randrange(350))
        rec = [b, code, p, d, pr, random.randint(1, 9), random.choice([0, 0, 0, 1]), None]
        if (bi, k) == (0, 3): rec[3] = "12/03/2025 approx"
        if (bi, k) == (0, 5): rec[5] = None
        if (bi, k) == (1, 2): rec[4] = "#N/A"
        if (bi, k) == (1, 4): rec[2] = "Total Care Shampoo"; rec[1] = 457; rec[4] = 89.99; rec[7] = "Total order for the hotel"
        if (bi, k) == (2, 6): rec[4] = 0.1 + 0.2
        put(rec, k == 0)
        if (bi, k) == (2, 8): put(list(rec), False)      # exact repeated record: must stay
        if (bi, k) in ((0, 7), (2, 1)):
            for c in "ABCDEFGHI": ws[f"{c}{r-1}"].fill = red
            cancelled.append(len(sales) - 1)
        if (bi, k) == (1, 9): ws.row_dimensions[r-1].hidden = True; hidden.append(len(sales) - 1)
        if (bi, k) == (1, 6): r += 1                     # empty row inside the data
    if bi != 1: ws.merge_cells(f"A{start}:A{r-1}")
    else: ws.merge_cells(f"A{start}:A{start+6}"); ws[f"A{start+8}"] = b; ws.merge_cells(f"A{start+8}:A{r-1}")
    rows = [s for s in sales if s[0] == b]
    tot_q = sum(s[5] or 0 for s in rows); tot_a = round(sum(s[7] or 0 for s in rows), 2)
    if b == "Tanta": tot_q += 4; tot_a = round(tot_a + 1002, 2)   # wrong total: does not equal its rows
    ws[f"A{r}"] = f"Total {b}"; ws[f"F{r}"] = tot_q; ws[f"H{r}"] = tot_a
    for c in "AFH": ws[f"{c}{r}"].font = bold
    r += 2
ws[f"A{r}"] = "GRAND TOTAL"; ws[f"F{r}"] = sum(s[5] or 0 for s in sales) + 4; ws[f"H{r}"] = round(sum(s[7] or 0 for s in sales) + 1002, 2)
ws[f"A{r+2}"] = "Note: Tanta was closed in August for repairs."
ws["I6"].comment = Comment("Checked with the branch", "manager")
# second table on the same sheet
ws["L4"] = "Branch targets"; ws["L5"] = "Branch"; ws["M5"] = "Target (EGP)"; ws["N5"] = "Share"
targets = [["Cairo", 40000, 0.5], ["Giza", 25000, 0.3125], ["Tanta", 15000, 0.1875]]
for i, t in enumerate(targets):
    for c, v in zip("LMN", t): ws[f"{c}{6+i}"] = v
    ws[f"N{6+i}"].number_format = "0%"
ws["L9"] = "Total"; ws["M9"] = "=SUM(M6:M8)"; ws["N9"] = "=SUM(N6:N8)"
# one table over three sheets, the last one in another order with one more column
expenses = []
for m, n in (("Jan", 6), ("Feb", 5), ("Mar", 7)):
    w = wb.create_sheet(m); cols = ["Date", "Branch", "Type", "Amount"]
    if m == "Mar": cols = ["Branch", "Date", "Type", "Amount", "Paid by"]
    w.append([f"Expenses {m} 2025"]); w.append([]); w.append(cols)
    for i in range(n):
        rec = {"Date": date(2025, ["Jan", "Feb", "Mar"].index(m) + 1, 2 + i * 3), "Branch": random.choice(["Cairo", "Giza", "Tanta"]), "Type": random.choice(["Rent", "Power", "NA"]), "Amount": round(random.uniform(200, 9000), 2), "Paid by": "cash"}
        w.append([rec[c] for c in cols]); expenses.append([m, rec["Date"].isoformat(), rec["Branch"], rec["Type"], rec["Amount"], "cash" if m == "Mar" else ""])
    w.append(["Total"] + [None] * (cols.index("Amount") - 1) + [f"=SUM({'ABCDE'[cols.index('Amount')]}4:{'ABCDE'[cols.index('Amount')]}{3+n})"])
# wide table
w = wb.create_sheet("Stock"); w.append(["Item code", "Product", "Jan", "Feb", "Mar"]); stock = []
for code, p, _ in products:
    v = [random.randint(0, 60) for _ in range(3)]; w.append([f"{code:05d}", p] + v); stock.append([f"{code:05d}", p] + v)
for rr in range(7, 200): w[f"A{rr}"].number_format = "@"     # formatted but empty rows
# hidden sheet
w = wb.create_sheet("Old prices"); w.sheet_state = "hidden"; w.append(["Item code", "Old price"])
for code, _, pr in products: w.append([f"{code:05d}", round((pr or 0) * 0.8, 2)])
wb.create_sheet("Sheet7")
wb.save(sys.argv[1])
json.dump({"sales": sales, "cancelled_index": cancelled, "hidden_index": hidden, "targets": targets, "expenses": expenses, "stock_wide": stock}, open(sys.argv[2], "w"), indent=1, default=str)
print(len(sales), len(expenses), len(stock))
