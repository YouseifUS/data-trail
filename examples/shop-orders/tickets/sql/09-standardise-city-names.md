# 09. Create the customer view with one spelling per city

- **Status:** Done
- **Type:** Cleaning
- **Question:** Q1
- **Tables or files:** reads `raw_customers`; creates `clean_customers`
- **Depends on:** None
- **Source:** P4 and P10 in reports/sql-explore.md, Chapter 6 (queries 6.1, 6.2)

## What to do

Create `clean_customers` with `customer_id`, `city`, `is_city_corrected`, `postal_code` and `signup_date` (as a date). **Leave out `full_name`, `email` and `phone`**, from the view and from `data/clean/`. No question needs them.

## Cleaning decision

- **Affected rows:** 90 customers with a non-standard spelling, 15 with `N/A` or `-`
- **Suggested fix:** ignore case and extra spaces, and read `Alex` as Alexandria. Mark the 90 rewritten rows in `is_city_corrected`. Make `N/A` and `-` empty.
- **Reason:** 32 written values stand for 6 real cities.
- **Alternatives:** do not fill a missing city from the postal code: 98 of 99 code areas span several cities.

## How to check

- [x] `clean_customers` has 893 rows and `customer_id` is unique
- [x] `city` has only Alexandria, Aswan, Cairo, Giza, Mansoura, Tanta, or empty
- [x] `city` is empty in 15 rows
- [x] `is_city_corrected` is true in 90 rows
- [x] No `signup_date` is empty, and all are in 2024
- [x] The view has no name, email or phone column

## Result

Done. `clean_customers` has one spelling per city and no name, email or phone.

- 893 rows, 893 distinct `customer_id` (892 after ticket 10).
- Only the 6 cities or empty. 15 empty (14 after ticket 12). `is_city_corrected` is true in 90 rows.
- All signup dates are filled, from 2024-01-01 to 2024-12-25.
- Code: `sql/02-clean.sql`, `clean_customers`, the parts marked "ticket 09".
