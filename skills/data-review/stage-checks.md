# Stage review checks

Read only the section for the stage you are reviewing.

## SQL stage

- **Stay read-only.** Do not run `sql/02-clean.sql` (it contains `DROP` and `CREATE`) and do not recreate views or write to the database. Start a read-only database session (`SET default_transaction_read_only = on;` in PostgreSQL, `SET SESSION TRANSACTION READ ONLY;` in MySQL).
- **Compare live views with code.** Query the existing `clean_*` views and make sure they match `sql/02-clean.sql`, because the file may have changed after the views were created. The database rewrites the text of a view, so compare results: run the `SELECT` of each view from the file and compare its rows with the view.
- **Check `sql/03-answers.sql`.** Run the answer queries read-only and compare the output with the comments and ticket results.
- **Check `data/clean/`.** Compare every exported CSV in `data/clean/` against its view: row counts, column names, values, empty nulls, and `true`/`false` markers. Check that no personal columns leaked into the exports unless a question needs them.
- **Recalculate independently.** Recompute every key number in a different way, for example directly from the `raw_*` tables in SQL or from `data/clean/` with Python.
- **Inspect removed and changed rows.** Query the raw rows that were dropped or modified by `clean_*` views to confirm no valid data was lost and nothing in "Looks wrong, but is valid" was cleaned.

## Python stage

- **Run notebooks on a temporary copy.** Copy each notebook to a temporary folder before running it from the first cell to the last in a fresh process, so the original notebooks are never changed. Check that every cell executes cleanly and matches the saved outputs.
- **Check data consistency.** Verify that row counts and known totals match `reports/sql-report.md` (if SQL was run) and `data/clean/`.
- **Check method conditions.** Verify that the data satisfies the assumptions of each statistical test or model.
- **Check for leakage.** Verify that preprocessing, scaling, encoding or feature selection was fit only on training data, and that time-based splits test on a later period.
- **Check baseline and seed.** Confirm that predictions are compared against a simple baseline and that a fixed random seed makes results reproducible.
- **Check effect size and uncertainty.** Confirm that results report effect sizes and confidence intervals or uncertainty, not only p-values or "significant".
- **Recalculate independently.** Recompute key summary numbers or check results with an independent script or alternative calculation.
- **Check outputs for privacy.** Confirm no table, print output or chart in the notebooks shows personal data.

## Dashboard stage

- **Do not open desktop tools.** Review the file without opening or controlling Excel, Power BI or Tableau.
- **Parse and inspect the file.** Use a script or library to inspect the `.xlsx`, `.pbip` or `.twb`/`.twbx` structure. Check formulas, measures, table/column/sheet references, and filters.
- **Compare numbers with reports.** Recalculate KPIs from `data/clean/` and compare them with `reports/sql-report.md` and `reports/python-report.md`. Every number must match.
- **Check for personal data.** Inspect embedded tables, caches and metadata inside the dashboard file to confirm no personal data is included.
- **Write a layout checklist.** Because you cannot see the rendered dashboard, add a short checklist in `reports/dashboard-review-<tool>.md` of what the user must verify by eye after opening it (charts render without overlap, labels and numbers are readable, filters update every visual, formatting and units are clear, and the key numbers match `dashboard/<tool>/README.md`).
