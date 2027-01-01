# 08. Create the product view with one Electronics category

- **Status:** Done
- **Type:** Cleaning
- **Question:** Q3, Q4
- **Tables or files:** reads `raw_products`; creates `clean_products`
- **Depends on:** None
- **Source:** P8 in reports/sql-explore.md, Chapter 6 (query 6.3)

## What to do

Create `clean_products` with `list_price` as a number. Write `Electronic` as `Electronics`, and mark the changed rows in `is_category_corrected`. No personal columns.

## Cleaning decision

- **Affected rows:** 3 products
- **Suggested fix:** as above.
- **Reason:** both spellings are the same category.
- **Alternatives:** keep both. The largest category would be split in two.
- **Keep:** P040 was never sold. It is valid.

## How to check

- [x] `clean_products` has 40 rows and `product_id` is unique
- [x] There are 5 categories: Electronics, Home, Clothing, Beauty, Toys
- [x] `is_category_corrected` is true in 3 rows
- [x] No `list_price` is empty

## Result

Done. `clean_products` was created.

- 40 rows, 40 distinct `product_id`, no empty `list_price`. P040 is there.
- 5 categories. `is_category_corrected` is true in 3 rows.
- Code: `sql/02-clean.sql`, `clean_products`.
