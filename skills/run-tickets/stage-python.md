# Python stage guide

## Setup

Use a virtual environment in the project (`.venv/`), so that the user's other projects are not affected. If there is none, create it with `uv` or `python3 -m venv`. List the packages with their versions in `notebooks/requirements.txt`.

## Where the code goes

One notebook per question, named with the ticket number: `notebooks/03-delivery-time-and-returns.ipynb`. Give each step a heading, so that a report can point to it.

Inside a notebook, tell the story in order: the question, the data, the method and why it fits, the result, and what it means.

## Data

- Read from `data/clean/`. If the SQL stage was done, do not clean the data again, because two different cleanings give two different numbers.
- If the SQL stage was skipped, put all cleaning in one notebook that runs before the others (for example `notebooks/01-clean.ipynb`), reading `data/csv/` and writing `data/clean/` in the same export form as [stage-sql.md](stage-sql.md): put each corrected value in the original column with a separate marker column, write marker columns as the words `true` and `false`, never overwrite ids (link duplicate ids in a new column), leave out personal columns unless a question needs them, and verify that raw rows minus removed rows equal clean rows.
- When reading CSV files with `pandas`, read id columns as text (`dtype={"customer_id": str}`) so leading zeros are not lost, and pass `keep_default_na=False, na_values=[""]` so text values such as `"NA"` or `"None"` are not turned into missing values by accident.

## Method

- Use the method named in the ticket. If the data does not meet its conditions, mark the ticket `Blocked`, and do not switch to another method silently.
- Account for repeated measures when rows are not independent (such as several orders from the same customer), for example by aggregating to the customer level, using cluster-robust standard errors or running a cluster bootstrap, instead of treating every row as independent.
- Report the size of an effect and its uncertainty, not only whether it is "significant". With many rows, a tiny difference is also significant.
- For a prediction, compare with a simple baseline, such as "same as last month". Test on data that the model has not seen, and for dates, on a later period. A model that does not beat the baseline is not useful, and that is a valid result.
- Set a random seed, so that the numbers are the same in each run.
- Give every chart a clear title, labelled axes and units.

## Checks

- Run each notebook in a fresh process from the first cell to the last and save it with its output using `.venv/bin/python -m nbconvert --to notebook --execute --inplace <notebook>`. A plain `jupyter` command may start the one installed on the system, which has other packages. Cells run in a different order can hide mistakes.
- At the start, compare the row count and one known total with `reports/sql-report.md`, if it exists.
- Check that no table or chart in the notebook shows personal data.
