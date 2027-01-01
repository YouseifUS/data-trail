# 10. Exclude the test account C0999

- **Status:** Done
- **Type:** Cleaning
- **Question:** All
- **Tables or files:** changes `clean_orders`, `clean_order_items`, `clean_customers`
- **Depends on:** 01, 02, 09
- **Source:** P2 in reports/sql-explore.md, Chapter 1 (query 1.5)

## What to do

Remove customer C0999, its orders (O02397 to O02411) and their items from the clean views.

## Cleaning decision

- **Affected rows:** 15 orders, 15 items, 1 customer. No returns.
- **Suggested fix:** remove them from all clean views. They stay in the raw tables.
- **Reason:** you confirmed on 2027-01-01 that this is the shop's own test account: "exclude it everywhere".
- **Alternatives:** keep them. Revenue would be 285,750.00 too high, and Cairo's late rate would change.

## How to check

- [x] `clean_orders` has 2,396 rows: 2,411 minus 15
- [x] `clean_order_items` has 4,680 rows: 4,695 minus 15
- [x] `clean_customers` has 892 rows: 893 minus 1
- [x] C0999 and O02397 to O02411 appear in no clean view
- [x] O02396 (wholesale) is still there

## Result

Done. The test account is out of all clean views. The raw tables keep it.

- Orders: 2,411 - 15 = 2,396. Items: 4,695 - 15 = 4,680. Customers: 893 - 1 = 892.
- C0999 and O02397 to O02411 appear in no clean view. It has no returns.
- The wholesale order O02396 is still there.
- Code: `sql/02-clean.sql`, the lines marked "ticket 10".
