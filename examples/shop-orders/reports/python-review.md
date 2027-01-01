# Data review: Shop orders 2025 (python)

- **Stage:** python
- **Reviewed on:** 2027-01-01
- **Run:** 2nd review after fixes
- **Verdict:** Ready for report

## Summary

The stage is reliable. The fix for ticket 08 works: Tanta's result is now shown as uncertain, the main result is unchanged, and every recalculated number matches. No new problem was found, but the notebooks were not run again in this review.

## What was checked

- **Method:**
  - The order table was rebuilt with `awk` from the raw customers, orders, items and returns. All 2,203 rows match `data/analysis/order_flags.csv` in every column.
  - Differences and clustered intervals were recalculated from their formula in `awk` for Q2, S1, the ticket 08 check and S2. Critical values were approximated.
  - Whole customers were resampled 10,000 times with a new seed, for Q2 and for each city.
  - Ticket 08: all its "How to check" items were verified against the recalculation and the notebook. The one-customer figure (without `C0190`) was also recalculated.
  - The fix broke nothing found: notebook 06 still gives the ticket 06 main table.
  - Saved notebooks: cells are numbered in order and show no errors or warnings. Installed versions of the packages match `notebooks/requirements.txt`.
  - Claims: no result says that lateness causes returns, or that the delivery company causes the city differences.
  - Privacy: no customer full name was found in the notebooks, python tickets 01, 02, 06 and 08, the reports, `brief.md`, `data/clean/customers.csv` or `data/analysis/`. A search of the project outside `data/raw/`, `.claude/` and `.venv/` found no email address, Egyptian mobile number or written password.
- **Scope:** tickets 01 to 08, the four notebooks, `data/analysis/order_flags.csv`, `reports/python-gaps.md`.
- **Could not check:**
  - Running the notebooks from first to last cell on a copy: the command needed an approval it did not get. A clean run is not proven, including the statement in ticket 08 that all four ran.
  - P-values were not recalculated; differences and intervals were.
- **Since the 1st review:** the `python/` scripts and ticket 09 (`Low`, ticket numbers in those scripts) are no longer in the project. The four notebooks do not use the scripts, so nothing is left to fix for 09.

## Recalculated numbers

| Question | Reported value | Recalculated value | Method | Match |
|---|---|---|---|---|
| Order table | 2,203 orders, 399 late, 624 people, 33 unusable dates left out | Same | Rebuilt from raw CSV | Yes |
| Q2 return rates | 95 of 399 (23.8%), 176 of 1,804 (9.8%) | Same | Rebuilt table | Yes |
| Q2 difference and interval | 14.05, 10.02 to 18.09 | 14.05, 10.02 to 18.09 | Clustered formula | Yes |
| Q2 without "arrived late" | 10.98, 7.10 to 14.87 | Same | Clustered formula | Yes |
| Q2 without top 20 people | 15.14, 10.28 to 20.00 | Same | Clustered formula | Yes |
| Q2 resampled interval | 10.06 to 18.28 | 10.12 to 18.24 | New seed | Yes |
| S1 Aswan | 22.5, 9.0 to 36.0 | Same | Clustered formula | Yes |
| S1 Tanta | 7.6, -1.1 to 16.2 | Same | Clustered formula | Yes |
| S1 Alexandria, Mansoura, Giza | 0.7, -2.3, -2.8, all include zero | Same | Clustered formula | Yes |
| S1 Cairo | -5.5, -10.0 to -1.1 | Same | Clustered formula | Yes |
| 08: Aswan, Tanta, Cairo without top 20 | 18.8 (6.0 to 31.7), 14.2 (3.0 to 25.4), -5.8 (-11.1 to -0.6) | Same | Clustered formula | Yes |
| 08: Alexandria, Mansoura, Giza without top 20 | 1.8, -3.8, -4.2, all include zero | Same, intervals too | Clustered formula | Yes |
| 08: Tanta's large customers | 3 of the 20 people, 99 of 229 orders, 17 late | Same | Rebuilt table | Yes |
| 08: Tanta without `C0190` (in the ticket only) | 9.7, 0.4 to 18.9 | 9.66, 0.37 to 18.95 | Clustered formula | Yes, within rounding |
| S2 same city and size | 13.69, 9.66 to 17.72 | Same | City and size removed, then formula | Yes |
| S2 second way | 14.06, 30 groups, 398 late orders | Same | Rebuilt table | Yes |

Resampling gives Tanta 1.0 to 19.8 on all orders, which excludes zero, while the formula gives -1.1 to 16.2. This supports the ticket 08 wording: Tanta's result is uncertain. Every other city gets the same answer both ways.

## Problems found

None. Ticket 08 (`Medium`) from the 1st review is `Done` and its fix works.

## Blocked or Open tickets

None

## Open problems for the report

- **Tanta** is uncertain: the data neither shows nor rules out that its late rate is higher than chance would explain. Do not leave it out of the delivery company review because of "not shown".
- **Aswan** is the city result that held in every check made here.
- **Unusable delivery dates and the city tests.** The main results leave out 33 orders, as `brief.md` says. In extreme cases, filling them in changes two S1 results: if Cairo's 7 were all late and the other 26 all on time, Cairo's gap is -4.3 points (-8.7 to 0.1), no longer bigger than chance. If Tanta's 4 were all late and the other 29 all on time, Tanta's gap is 9.1 points (0.4 to 17.8), bigger than chance. Aswan stays bigger than chance either way.
- **Q2** is a link, not a cause. S2 holds only city and number of product lines the same; product and time of year were not tested.
- **Missing orders, 11 to 24 August**, affect Q2 and S1.
- **Q6** stays `Data Missing`: no file has product costs.
- **`data/clean/customers.csv`** still has `postal_code`, as noted in `reports/sql-review.md`. No question uses it.
