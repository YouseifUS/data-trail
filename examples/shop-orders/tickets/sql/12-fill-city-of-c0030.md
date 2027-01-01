# 12. Fill the city of C0030 from the same person's other id

- **Status:** Done
- **Type:** Cleaning
- **Question:** Q1
- **Tables or files:** changes `clean_customers`
- **Depends on:** 09, 11
- **Source:** P10 in reports/sql-explore.md, Chapter 6 (query 6.2)

## What to do

C0030 has the city `N/A`. C0886 is the same person and lives in Cairo. Put Cairo on C0030, and mark the row in a new column, `is_city_filled`.

## Cleaning decision

- **Affected rows:** 1 customer, with 1 order (O00010, delivered late)
- **Suggested fix:** fill as above.
- **Reason:** name, email and phone match. The city still comes from a customer record of this person.
- **Alternatives:** leave it empty (delete this ticket). O00010 stays under "unknown city". The brief says the city is the one in the customer's record, and this one is from the person's other record.

## How to check

- [x] C0030 has `city` Cairo and is the only row with `is_city_filled` true
- [x] One city less is empty than before: 14 instead of 15

## Result

Done. C0030 has the city Cairo.

- It is the only row with `is_city_filled` true. Empty cities: 14 instead of 15.
- Its order O00010 (2 days late) now counts in Cairo: 94 late orders instead of 93, and 23 unknown-city delivered orders instead of 24.
- Code: `sql/02-clean.sql`, `clean_customers`, the parts marked "ticket 12".
