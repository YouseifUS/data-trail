"""Make the five input files of the dashboard in dashboard/data/ (ticket 01).

Run from any folder:  python3 prepare_data.py
Reads data/clean/ and never changes it.
"""
import csv
import shutil
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLEAN = HERE.parent / "data" / "clean"
OUT = HERE / "data"

COPIES = ["orders.csv", "order_items.csv", "products.csv"]


def main():
    OUT.mkdir(exist_ok=True)

    for name in COPIES:
        shutil.copyfile(CLEAN / name, OUT / name)

    # Only id and city. customers.csv holds postal codes, which must not be shared.
    with open(CLEAN / "customers.csv", newline="", encoding="utf-8") as src, \
            open(OUT / "customers_city.csv", "w", newline="", encoding="utf-8") as dst:
        writer = csv.writer(dst, lineterminator="\n")
        writer.writerow(["customer_id", "city"])
        for row in csv.DictReader(src):
            writer.writerow([row["customer_id"], row["city"]])

    with open(OUT / "date.csv", "w", newline="", encoding="utf-8") as dst:
        writer = csv.writer(dst, lineterminator="\n")
        writer.writerow(["date"])
        day = date(2025, 1, 1)
        while day.year == 2025:
            writer.writerow([day.isoformat()])
            day += timedelta(days=1)

    print("Wrote", ", ".join(sorted(p.name for p in OUT.iterdir())), "to", OUT.name + "/")


if __name__ == "__main__":
    main()
