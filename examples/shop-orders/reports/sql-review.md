# Data review: Shop orders 2025 (sql)

- **Stage:** sql
- **Reviewed on:** 2027-01-01
- **Run:** 1st review
- **Verdict:** Ready for report

## Summary

The SQL stage is reliable. Every key number for Q1, Q3, Q4 and Q5 was reproduced from the raw CSV files by separate Python code, and the views and exports match the code. No `Fix` ticket was opened; the limits listed under "Open problems for the report" should be stated there.

## What was checked

- **Method:**
  - Database `shop` was read in read-only sessions. `sql/01-explore.sql` and `sql/03-answers.sql` were rerun. `sql/02-clean.sql` was not run.
  - The five raw tables are identical to the files in `data/raw/`.
  - The `SELECT` of each view in `sql/02-clean.sql` returns the same rows as the live view.
  - The five files in `data/clean/` are identical to a fresh export of their views.
  - Cleaning and KPIs were rebuilt in Python from `data/raw/`. No field differed from `data/clean/`.
  - Removed and changed rows: 35 order copies, 20 item copies, 15 test orders with their items (no returns), the quantity of I001539, and 22 order totals.
  - Valid rows are kept: the wholesale order, 15 free items, 134 cancelled and 26 shipped orders without a delivery date, 241 customers without orders, P040, and the two similar order pairs.
  - Duplicate people: matching on email or phone alone gives the same 12 pairs as the view.
  - All 296 returns belong to delivered orders.
  - Privacy: no customer name, email or phone number, and no password, was found in the project files outside `data/raw/` and `.claude/`.
  - Q1 robustness: without the 20 customers with the most orders, Aswan (35.5%) and Tanta (30.8%) are still first and second.
- **Scope:** `sql/00-load.sql` to `sql/04-export.sql`, the five clean views, `data/clean/`, tickets 01 to 19, `reports/sql-explore.md`.
- **Could not check:**
  - Whether `sql/02-clean.sql` runs from start to end, because it drops and creates views.
  - The facts confirmed by the user or owners: the test account, the lost August orders and the wholesale sale.

## Recalculated numbers

| Question | Reported value | Recalculated value | Method | Match |
|---|---|---|---|---|
| Q1 late rate: Aswan, Tanta, Alexandria | 39.5%, 24.9%, 18.6% | 39.47%, 24.89%, 18.64% | Python from raw CSV | Yes |
| Q1 late rate: Mansoura, Giza, Cairo | 16.2%, 15.8%, 14.2% | 16.16%, 15.80%, 14.24% | Python from raw CSV | Yes |
| Q1 unknown city | 4 late of 23, 17.4% | 4 of 23, 17.39% | Python from raw CSV | Yes |
| Q1 all cities | 399 late of 2,203, 18.1%, 33 unusable dates | 399 of 2,203, 18.11%, 33 | Python from raw CSV | Yes |
| Q1 average days late, known cities | 3.30 to 3.72 | 3.298 to 3.724 | Python from raw CSV | Yes |
| Q3 total revenue and units | 5,928,350.25 and 6,234 | 5,928,350.25 and 6,234 | Python from raw CSV | Yes |
| Q3 revenue: Electronics, Home, Clothing | 3,666,585.50, 865,635.00, 575,822.75 | Same | Python from raw CSV | Yes |
| Q3 revenue: Toys, Beauty | 483,209.50, 337,097.50 | Same | Python from raw CSV | Yes |
| Q3 units: Electronics, Home, Clothing, Toys, Beauty | 1,285, 1,218, 1,197, 1,370, 1,164 | Same | Python from raw CSV | Yes |
| Q3 wholesale share of Toys | 30.7%; Toys without it 334,809.50 | 30.71%; 334,809.50 | Python from raw CSV | Yes |
| Q3 live orders without items | 18 orders, 36,519.00 | 18, 36,519.00 | Python from raw CSV | Yes |
| Q4 12 monthly totals and categories | Ticket 18 table and chapter Q4 output | Same in every month and category | Python from raw CSV | Yes |
| Q4 November without wholesale | 434,780.50 | 434,780.50 (583,180.50 - 148,400.00) | Python from raw CSV | Yes |
| Q5 repeat rate | 365 of 628, 58.1% | 365 of 628, 58.12% | Python, people matched on email or phone | Yes |
| Q2 return rates (exploration only) | 23.8% late, 9.8% on time | 95 of 399 = 23.81%, 176 of 1,804 = 9.76% | Python from raw CSV | Yes |

## Problems found

None

## Blocked or Open tickets

None

## Open problems for the report

- **Q2** needs Python. The 41 on-time orders with an "arrived late" return are kept.
- **Q6** is `Data Missing`: no file has product costs.
- **Missing orders, 11 to 24 August:** the note is on Q3, Q4 and Q5. Q1 also lacks these orders, so its note should say so too.
- **Q1:** 33 delivered orders with an unusable date are left out. The order of Alexandria, Mansoura and Giza is not certain. SQL did not test whether the differences between cities are bigger than chance.
- **Q1:** 23 delivered orders have no known city.
- **Not decided by the user, handled by the tickets:**
  - O02392 to O02395 may be double entries. They are counted (3,047.00). Without them Q5 is 364 of 628 (58.0%).
  - 25 items without an order (18,815.00, 25 units) are not in revenue or units. The Q3 and Q4 result notes do not say this; see ticket 14.
  - 18 live orders without items (36,519.00) are shown separately.
  - 15 free units are counted as units sold.
- **`brief.md`** still has the old late-rate definition. `/data-report` should update it to the user's decision of 2027-01-01.
- **`data/clean/customers.csv`** keeps `postal_code`, as ticket 09 asked. No question uses it, and most codes belong to one customer only. Consider this before sharing the folder.
- **Comment only:** query 7.4 in `sql/01-explore.sql` says one customer has 61 orders. With the possible double entries counted it is 62. No result uses this number.
