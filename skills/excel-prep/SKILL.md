---
name: excel-prep
description: Turn messy Excel workbooks (.xlsx, .xls, .xlsm) or structurally messy CSV files into tidy CSV files in data/csv/. Fixes structure only, never content.
disable-model-invocation: true
---

# Excel prep

Turn messy spreadsheets or structurally messy CSV files into tidy CSV files in `data/csv/` that SQL and Python can read reliably. Produce only the CSV files in `data/csv/`, with no report file and no analysis.

Run this skill only when the user asks for it by name.

## Before you start

1. Read `brief.md` if it exists. Do not ask about it if it is missing.
2. Look for original files in `data/raw/`. If the originals are somewhere else, offer to **copy** them into `data/raw/`. Never move, edit, save or convert an original file in place.
3. Read [workbook-notes.md](workbook-notes.md) before writing any code. Spreadsheets hide traps that silently drop data or corrupt values.
4. Check if `data/csv/` already contains files with the names you plan to write. Ask before replacing them.
5. Run a small Python script from a temporary folder using the project's `.venv/`. Install needed packages (`openpyxl` for `.xlsx`/`.xlsm`, `xlrd` for `.xls`) in `.venv/`, never globally. Do not keep the script by default, because the only output is the CSV files; tell the user if they want to keep it.

## Steps

### 1. Inspect every sheet and file

Inspect the whole workbook before planning any output:

- Check every sheet, including hidden and very hidden sheets, hidden rows and columns, and filtered rows. Tell the user what is hidden and whether you plan to include it; ask when it is not clear.
- Check for notes, comments and cell colours that carry meaning (such as red for cancelled orders). CSV files lose these, so tell the user and offer to add a column for them.
- Locate every table: titles or notes above the header, headers not in row 1, headers split over two rows, merged cells, empty rows and columns, and multiple tables on one sheet.
- Check if the same table is split across several sheets (for example, one sheet per month). If the columns agree, plan to join them and add a column for what the sheet name says.
- Check for wide tables with periods as columns. Turning them into one record per row changes what one row is, so do it only if the user agrees.
- Prove every total or subtotal row before planning to drop it: confirm it equals the sum of the rows above, or is a label plus a formula. If it does not equal the sum, tell the user, because that points to missing or wrong rows. A record that merely contains the word "total" is not a total row.

### 2. Show the plan and confirm doubts

Before writing any file, show a short plan: which tables you found and where, what each CSV in `data/csv/` will hold, which rows you plan to drop and why, and the column name mapping when original headers are in another language. Ask only about real doubts (hidden data, meaningful comments or colours, unpivoting wide tables, replacing existing CSVs), then wait for the answer.

### 3. Write tidy CSV files to `data/csv/`

Fix **structure only**: unmerge cells by copying the top-left value across or down into the merged range, remove titles, empty rows and columns, and proved total rows, combine two-row headers, split multiple tables per sheet, join matching split sheets, and unpivot wide tables only if agreed.

Write one CSV per table with:

- Clear lowercase `snake_case` English column names (keeping the meaning of non-English headers).
- One record per row, UTF-8 encoding, comma separated, header in row 1, and empty cells written as empty values.
- **No content fixes:** do not remove duplicates, fill missing values, fix spellings or guess types. Those need a decision with evidence in `sql-explore` and cleaning tickets.
- **Values preserved as they are:** ids keep leading zeros, text dates stay as text, formula error cells such as `#N/A` stay visible as text, real Excel dates are written as `YYYY-MM-DD` (with time if present), and numbers are written in full without rounding, scientific notation or float noise.

### 4. Prove no record was lost

Check every output CSV before finishing:

- For each table, verify that rows in the used range equal header + title + empty + total rows + records, and that records equal the row count read back with Python's `csv` parser (not line count, because quoted fields can contain line breaks).
- Verify that the sum of every numeric column in the sheet equals its sum in the CSV.
- If any count or sum does not match, stop and report the difference to the user.
- Delete the temporary script unless the user asked to keep it.

## Rules

- **Structure only.** Never clean or alter cell content.
- **Original data stays unchanged.** Never edit, save or convert files in `data/raw/`.
- **Ask, do not guess.** Confirm hidden data, questionable totals, wide tables and overwrites.
- **Private data:** never write passwords or personal data in chat or scripts.
- **Language:** write in the user's language. Keep file names, column names, field labels and status words in English.

## Finish

1. Confirm that only the files in `data/csv/` were written.
2. Summarize in two or three lines: each file with its row count, what structural rows were removed, and the reconciliation check result.
3. Suggest the next skill and say why: `/sql-explore` to inspect the data for content problems, or `/data-brief` if `brief.md` does not exist yet.
4. Stop. The user decides what to run next.
