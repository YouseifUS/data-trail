# Planted problems

Written by `make_dataset.py`. Ids are in `answer-key.json`. Never put these files in the folder where the skills run.

| Problem | Count |
|---|---|
| P1 exact copies of order rows | 35 |
| P2 one person under two customer ids | 12 |
| P3 different spellings of one city | 90 |
| P4 app orders use DD/MM/YYYY, all others YYYY-MM-DD | 630 |
| P5a delivery dates that do not exist | 5 |
| P5b delivered before it was ordered | 8 |
| P6a delivery date 9999-12-31 means missing | 20 |
| P6b city N/A or - means missing | 15 |
| P7 prices with a comma or EGP | 1279 |
| P8 items whose order does not exist | 25 |
| P9 orders with no items | 18 |
| P10 order total is 10 times its items | 22 |
| P11 test orders | 15 |
| P12 no orders at all from 2025-08-11 to 2025-08-24 | 1 |
| P13 category Electronic instead of Electronics | 3 |
| P14 orders from a customer that does not exist | 10 |
| P15 exact copies of item rows | 20 |
| P16 quantity typed as 999 (the order total shows the real one) | 1 |

# Valid data that looks wrong

| Data | Count |
|---|---|
| V1 orders with several item rows | 1413 |
| V2 two real orders that look the same (different order_id) | 4 |
| V3 real wholesale order, quantity 400 | 1 |
| V4 cancelled or shipped orders with no delivery date | 160 |
| V5 free gift lines: same product again at price 0, and the order total is right | 15 |
| V6 different people with the same name | 3 |
| V7 product that never sold | 1 |
| V8 postal codes that start with 0 | 67 |
| V9 orders delivered on the day they were placed | 226 |
