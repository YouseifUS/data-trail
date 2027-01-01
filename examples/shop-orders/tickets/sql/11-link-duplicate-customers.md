# 11. Link the two ids of the same person

- **Status:** Done
- **Type:** Cleaning
- **Question:** Q5
- **Tables or files:** changes `clean_customers`; reads `raw_customers`
- **Depends on:** 09
- **Source:** P7 in reports/sql-explore.md, Chapter 1 (query 1.4)

## What to do

Add the column `person_id` to `clean_customers`. Keep every `customer_id`.

## Cleaning decision

- **Affected rows:** 12 pairs (24 ids). The second id of each pair is C0881 to C0892.
- **Suggested fix:** rows with the same email (ignoring case and spaces), the same last 10 phone digits and the same name get the lower `customer_id` as `person_id`. All others get their own id. The view uses these personal columns to match, but does not show them.
- **Reason:** in all 12 pairs, email, phone and name match.
- **Alternatives:** no link. The repeat rate would be 56.0% instead of 58.2% (both figures include the test account).

## How to check

- [x] The number of rows does not change
- [x] 12 `person_id` values have exactly 2 rows, and no value has more
- [x] Distinct `person_id` values equal the number of rows minus 12
- [x] C0886 has the `person_id` C0030

## Result

Done. `clean_customers` has `person_id`.

- 892 rows (unchanged), 880 people: 12 `person_id` values have 2 rows, none has more.
- C0886 has the `person_id` C0030.
- Checked before building: email alone, phone alone, and all three together each give the same 12 pairs. The two ids of each pair also share a postal code.
- Code: `sql/02-clean.sql`, `clean_customers`, the parts marked "ticket 11".
