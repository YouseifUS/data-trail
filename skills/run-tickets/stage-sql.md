# SQL stage guide

The database and the login method are at the top of `reports/sql-explore.md`. If that file is missing, ask the user.

## Where the code goes

| File | Content |
|---|---|
| `sql/02-clean.sql` | All clean views, in the order they depend on each other |
| `sql/03-answers.sql` | One chapter per question. Reads clean views only |
| `sql/04-export.sql` (or `.sh`) | Writes the clean views to `data/clean/` |

Mark each block with its ticket and question, for example `-- Ticket 03 (Q1, Q2): repeated orders`, so that a report can point to it. Two or more tickets often change the same view. Keep one view per table, and mark the part that belongs to each ticket.

## Clean views

- Name them `clean_<table>`. Set the correct type for every column here, because the raw tables are all TEXT when they come from CSV files.
- `02-clean.sql` must be safe to run again. Start by dropping the clean views, and only those, in reverse order.
- If you have no permission to create views in the user's database, stop and ask where to create them.
- **A corrected value goes in the original column.** A separate column, such as `is_quantity_corrected`, marks the rows that changed, and it is exported too. This applies to every corrected value. Never leave the wrong value under the normal name with the right one beside it, because the next person will use the normal name. The old value is still in the raw table. Ids are the exception: keep them as they are, and link two ids of the same person or thing in a separate column, such as `person_id`.
- **Explain every missing row.** Raw rows minus the rows each ticket removed must equal the clean rows. Write this sum in the ticket.
- **Never lose a value silently.** When a value cannot be converted, make it `NULL` and count it. The count must match the affected rows in the ticket. If it does not, the ticket is based on a wrong assumption.
- After each cleaning ticket, check that the key is unique and that the rows listed as valid in `reports/sql-explore.md` are still there.

Casts that go wrong:

- **PostgreSQL** stops on a bad value. Test it first with `pg_input_is_valid(col, 'numeric')` (version 16 or later) or a pattern. Use `to_date` with an explicit format for dates with slashes, because a plain cast depends on a setting.
- **MySQL** returns a wrong number without an error: `CAST('1,200.00' AS DECIMAL(10,2))` is `1.00`, and `'N/A'` becomes `0.00`. Remove separators, then test with `REGEXP` before the cast. Its default text comparison also ignores case, so use `COLLATE utf8mb4_0900_bin` when you need to see the exact values.

In MySQL, start every SQL file with `SET NAMES utf8mb4;`. Without it, Arabic or accented text in a condition may match nothing, and the view gives a wrong result without an error.

## Answers

Write `03-answers.sql` as a story, like `01-explore.sql`. Before each query, a comment says which question it answers and how the KPI is defined. After you run it, a comment says what the answer is.

Before you accept an answer:

- Compare the row count before and after each join. An extra match multiplies the totals.
- Reach the main number in a second way, such as a total from another table.
- Ask whether the result answers the question as it is written in `brief.md`, or only something close to it.

## Export

If a run created or changed a clean view, refresh `data/clean/` at the end, with one CSV per view: `clean_orders` becomes `data/clean/orders.csv`. Python and the dashboard read these files, so an old export would give them old numbers.

- Leave out personal columns (names, emails, phone numbers), as the tickets say. Keep every id column, such as `customer_id`, because Python and the dashboard need it for joins.
- **PostgreSQL:** use `\copy (SELECT ...) TO 'data/clean/orders.csv' WITH (FORMAT csv, HEADER true)`, on one line.
- **MySQL:** the client cannot write CSV. Its `--batch` output separates values with tabs and prints missing values as the word `NULL`. Run it with `--default-character-set=utf8mb4`, or text such as Arabic is lost. Convert it to real CSV with a small script, and write missing values as empty.
- Write marker columns as the words `true` and `false`. PostgreSQL writes `t` and `f` by default, and MySQL writes `1` and `0`, so Python and the dashboard would need different code for each. Use `col::text` in PostgreSQL and `IF(col, 'true', 'false')` in MySQL.
- Check that each file has the same number of records as its view, and that missing values are empty.

## At the end

Run `02-clean.sql`, `03-answers.sql` and the export from start to end. Compare the output with the numbers in the comments and tickets.
