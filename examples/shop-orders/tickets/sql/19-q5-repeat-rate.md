# 19. Q5: share of customers who came back

- **Status:** Done
- **Type:** Question
- **Question:** Q5
- **Tables or files:** reads `clean_orders`, `clean_customers`; adds to `sql/03-answers.sql`
- **Depends on:** 01, 09, 10, 11
- **Source:** reports/sql-explore.md, Questions, Chapter 7 (query 7.4)

## What to do

What share of customers came back in 2025?

KPI rules from `brief.md`:

- **Came back:** "A customer with two or more orders in 2025 that are not cancelled, even on the same day."
- **Repeat rate:** "Customers who came back, divided by customers with at least one order that is not cancelled."

Count people, not ids: use `person_id`. Customers who are not in the customer file (C7000 to C7009) keep their own id (use a left join).

Add this note: "The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low." Some customers and repeat orders are therefore missing. The data cannot tell who was a first-time customer.

## How to check

- [x] The repeat rate is about 58.1% (the report has 58.2% with the test account, and 58.0% also without the possible double entries)
- [x] The customers' orders add up to the number of orders in `clean_orders` that are not cancelled
- [x] Second way: query 7.4 in `sql/01-explore.sql`, row "3 and without test", gives the same two counts

## Result

Done. 365 of 628 customers came back: a repeat rate of 58.1%.

- The orders from 11 to 24 August 2025 are missing from the export, so August and the yearly totals are too low. Some customers and repeat orders are therefore missing.
- The data cannot tell who was a first-time customer.
- Their orders add up to 2,262, the number of orders that are not cancelled.
- Second way: query 7.4 in `sql/01-explore.sql`, row "3 and without test", gives 628 and 365 too.
- Code: `sql/03-answers.sql`, chapter Q5.
