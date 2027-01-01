# Database notes

Read the section for your database. For a database that is not here, find out the same six things from its official documentation before you explore:

1. What does an empty CSV value become?
2. What happens when a cast fails?
3. Does text comparison ignore case, accents or trailing spaces?
4. How do you make the session read-only?
5. Does a script stop at the first error?
6. Does dividing two integers drop the decimals?

## In every database

- **Count both kinds of empty.** Check `NULL` and `''` together, for example with `SUM(CASE WHEN col IS NULL OR TRIM(col) = '' THEN 1 ELSE 0 END)`.
- **Test before you cast.** Raw columns are TEXT. Check the pattern first, and count what does not fit. Otherwise one bad value stops the file, or silently becomes a wrong number.
- **`03/02/2026` has two meanings.** It can be 3 February or 2 March. Look for values with a part above 12 in the same column or source to learn the order. If they do not settle it, ask the user.
- **Joins multiply.** Count rows before and after each join.

## PostgreSQL

- **Load:** `\copy raw_orders FROM 'data/csv/orders.csv' WITH (FORMAT csv, HEADER true)`. Write it on one line. An empty value becomes `NULL`, and a quoted empty value (`""`) becomes `''`.
- **Run:** `psql -d <database> -v ON_ERROR_STOP=1 -f sql/01-explore.sql`. Without `ON_ERROR_STOP`, psql continues after an error and the run looks successful.
- **Read-only:** `SET default_transaction_read_only = on;`
- **Casts:** a bad value stops the query. Since version 16, `pg_input_is_valid(col, 'numeric')` and `pg_input_is_valid(col, 'date')` test a value safely.
- **Slash dates:** `'03/02/2026'::date` works, but the result depends on the `DateStyle` setting. With the common `MDY` setting it is 2 March. Use `to_date(col, 'DD/MM/YYYY')` after you know the format.
- **Text comparison:** exact by default. `Cairo`, `cairo` and `Cairo ` are three values.
- **Integer division:** `1 / 2` is `0`. Cast one side to `numeric`.

## MySQL

- **Load:** `LOAD DATA LOCAL INFILE` works only if `local_infile` is on in **both** the server and the client (`mysql --local-infile=1`). If the server setting is off, ask the user to turn it on, because it is a server-wide setting.

  ```sql
  LOAD DATA LOCAL INFILE 'data/csv/orders.csv' INTO TABLE raw_orders
  CHARACTER SET utf8mb4
  FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY ''
  LINES TERMINATED BY '\n'
  IGNORE 1 LINES;
  ```

  Files from Windows need `LINES TERMINATED BY '\r\n'`. With the wrong setting, the last column keeps a hidden `\r` and never matches anything. After loading, check the last column for it, and run `SHOW WARNINGS`.
- **Empty values** become `''`, not `NULL`. A check with `IS NULL` finds nothing.
- **Run:** `mysql <database> < sql/01-explore.sql`. It stops at the first error.
- **Text encoding:** start every SQL file with `SET NAMES utf8mb4;`. Without it, the client may use `latin1`, depending on the computer's language settings. Then Arabic or accented text shows as `?`, and comparing it with text in your query finds nothing.
- **Read-only:** `SET SESSION TRANSACTION READ ONLY;`
- **Casts never fail in a SELECT. They return a wrong number.** `CAST('1,200.00' AS DECIMAL(10,2))` is `1.00`, and `CAST('N/A' AS DECIMAL(10,2))` is `0.00`. Always test with `REGEXP` first. An invalid date becomes `NULL`.
- **Text comparison hides variants.** The default collation treats `Cairo` and `cairo` as equal, so `GROUP BY` merges them and `COUNT(DISTINCT ...)` is too low. To see the real values, use `col COLLATE utf8mb4_0900_bin`. Do not use `utf8mb4_bin` for this, because it ignores trailing spaces.
- **No `FULL OUTER JOIN`.** Use two `LEFT JOIN` queries, one in each direction.
