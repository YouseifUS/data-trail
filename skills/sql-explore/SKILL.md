---
name: sql-explore
description: Explore a database or CSV files with SQL before any cleaning. Writes the exploration as a story in sql/01-explore.sql, and a short list of problems and their effect on each business question in reports/sql-explore.md.
disable-model-invocation: true
---

# SQL explore

Find out what the data really contains, what is wrong with it, and what that means for each business question. Cleaning comes later, in tickets, so change nothing here.

Run this skill only when the user asks for it by name.

## Before you start

1. Read `brief.md`. If it is missing, ask the user: did they skip that step on purpose, or do they want to run `/data-brief` first? Without it, ask for the business questions, because every problem is judged by its effect on them.
2. Find the data: a database named in the brief, or CSV files in `data/csv/` (or in `data/raw/` if that folder is empty). If the only files are Excel files, suggest `/excel-prep` and stop.
3. If neither the user nor `brief.md` names the database, ask which one to use, and wait for the answer. Ask even if you find only one that works: it may belong to another project, and loading files adds tables to it. Ask also before you create a new database.
4. Connect with a login that is already set up, such as `~/.pgpass`, a MySQL login path, or an environment variable. If none works, tell the user how to set one up. Never ask for a password in the chat, because the chat is saved.
5. Read [database-notes.md](database-notes.md). Some databases hide the exact problems you are looking for.
6. If `sql/01-explore.sql` already exists, update it and keep the user's edits.

## Steps

### 1. Load CSV files (only if the source is CSV)

Write `sql/00-load.sql` and run it. It creates one table per file, named `raw_<file>`, with **every column as TEXT**. A typed column would reject or change bad values, and those values are what you came to find.

Use plain `CREATE TABLE`, with no `DROP`, so that running the file again cannot replace the raw tables. If they already exist, ask before you reload.

Compare the row count of each table with its file. Count records with a CSV parser, because a quoted value can contain a line break. Stop if the counts differ.

### 2. Explore, one query at a time

Write `sql/01-explore.sql` as a story, in the format of [explore-example.sql](explore-example.sql). For each query:

1. Write the comment that says what you ask and why.
2. Write the query and **run it**.
3. Only then write what you found, with the real numbers, and the question it leads to.

A finding written before the query runs is a guess, and later skills will trust it as a fact.

Let each finding lead to the next query. When something looks odd, follow it until you can explain it. By the end, the chapters must cover:

- **The tables:** what each table is, what one row represents, how many rows, and which period.
- **Keys:** whether the supposed key is unique. If not, whether the repeated rows are identical or different. Look also for the same real thing under two different keys.
- **Relationships:** how tables connect, rows with no match **in both directions**, and whether a join multiplies rows.
- **Missing values:** empty values, values that mean "missing" (`N/A`, `-`, `9999-12-31`), and missing days or months. Check whether the gap has a reason, such as a cancelled order with no delivery date.
- **Values that cannot be right:** text that is not a number or a date, mixed formats, different spellings of one category, events in an impossible order, test records, and totals that do not match their parts.
- **Outliers:** unusually large or small values. Look at the whole record before you call it an error.
- **The questions:** for each question in the brief, a query that shows whether the needed data exists and is usable.

For each problem, count the affected rows and measure the effect on a number the questions use. "40 repeated rows, which add 3% to revenue" helps the user decide. "Some duplicates" does not.

Some things look wrong but are valid. Two similar orders can both be real, and a huge order can come from a wholesale customer. If the data cannot settle it, give both readings and the evidence for each, and leave the decision to the user. Until they decide, suggest **keeping** the rows: a doubtful row can still be removed later, but nobody notices a real sale that is gone.

### 3. Decide what each question needs

Give each question one of these statuses in your report:

- `Open`: SQL can answer it, after the cleaning you describe.
- `Needs Python`: it needs something SQL does badly, such as a statistical test or a forecast. Say what.
- `Data Missing`: the needed data is not there. Say exactly what is missing and who might have it.

Do not change `brief.md`. Only `data-report` updates it, so that the brief always shows finished results.

### 4. Check the whole file

Run `sql/01-explore.sql` from start to end, and compare every number in the comments with the new output. Fix any difference. Then write `reports/sql-explore.md` from [summary-template.md](summary-template.md), taking the numbers from the SQL file.

## Rules

- **Read-only.** Apart from `00-load.sql`, never create, update or delete anything in the database. Start `01-explore.sql` by making the session read-only, so the database enforces this rule.
- **No guessing.** If a column or code is unclear and the data cannot explain it, ask the user.
- **Private data:** never write passwords or personal data in the files. Describe a problem with counts and record ids, not with names, emails or phone numbers. Do not select those columns when an id is enough.
- **Large tables:** check the size first. On a shared database, a heavy query can slow down other people.
- **Language:** comments and reports use the user's language. Keep file names, field labels and status words in English, because other skills search for them.

## Finish

1. Save `sql/01-explore.sql`, `reports/sql-explore.md`, and `sql/00-load.sql` if you loaded files.
2. Summarize in a few lines: the most serious problems, and the status of each question.
3. List the decisions that only the user can make.
4. Suggest the next skill and say why: normally `/data-tickets sql`, to turn the problems and questions into tickets. If no question can be answered with SQL, suggest `/python-gaps`.
5. Stop. The user decides what to run next.

If the user answers some of the decisions now, move them to "Decisions made" in the report, with the date. If a decision changes a rule in `brief.md`, say so there, because later skills must know which rule is the valid one.
