---
name: data-tickets
description: Turn the exploration summary or plan of a stage (sql, python or dashboard) into small, ordered tickets in tickets/<stage>/. Executes nothing.
argument-hint: "[sql | python | dashboard] [excel | powerbi | tableau]"
disable-model-invocation: true
---

# Data tickets

Split the work of this stage into small tickets that can each be run and checked alone. The user reads and edits them before anything is executed, so each ticket must be clear without this conversation.

Run this skill only when the user asks for it by name.

The user names the stage when they start this skill: `sql`, `python` or `dashboard`. If the stage is missing or is something else, ask which one they mean. For `dashboard`, they can also name the tool: `excel`, `powerbi` or `tableau`.

## Before you start

Read `brief.md` and the source file for the stage:

| Stage | Source | Written by |
|---|---|---|
| sql | `reports/sql-explore.md` | `/sql-explore` |
| python | `reports/python-gaps.md` | `/python-gaps` |
| dashboard | `reports/dashboard-plan-<tool>.md` | `/dashboard-plan` |

There is one dashboard plan per tool (`excel`, `powerbi`, `tableau`). Use the plan for the tool the user named. If they named none and more than one plan exists, ask which one this run is for.

If a file is missing, ask the user: did they skip that step on purpose, or do they want to run its skill first?

In the sql stage, open the chapter in `sql/01-explore.sql` when you need the evidence behind a problem. Take row counts from there. Do not estimate them.

Read the tickets that already exist in `tickets/<stage>/`. Do not overwrite, renumber or repeat them, because the user may have edited them and other files point to their numbers. New tickets continue from the highest number.

## Steps

### 1. Split the work

- **One ticket, one change or one answer.** If one part could be right while the other is wrong, split it.
- **Cleaning comes first.** An answer from dirty data has to be done twice.
- **Every problem gets a ticket, or a reason.** If a listed problem needs no fix, tell the user when you show the list.
- **Every question with the status `Open` gets a ticket in the sql stage.** Questions marked `Needs Python` or `Data Missing` do not. In the python and dashboard stages, follow the plan.
- **Nothing that the source lists as valid gets cleaned.**
- **Remove rows only when the evidence proves that they are wrong, or the user decided it.** If the source says that the data cannot settle it, the ticket keeps the rows and marks them in a new column, even if the source suggests removing them. List removal as an alternative. This way, a user who does not notice the choice does not lose real data.
- **In the sql stage, every table that the questions use needs a clean view with correct types,** even a table with no problems. Add a ticket for this if no other ticket covers it.
- **In the dashboard stage,** the order is: data model, calculations, pages, then a check of the numbers against the reports.
- **Use the standard places for files,** because `/run-tickets`, `/data-review` and `/data-report` look there: clean views, answers and export in `sql/`; one notebook per question in `notebooks/`, named with the ticket number, such as `notebooks/03-delivery-time-and-returns.ipynb`; each dashboard and its build script in `dashboard/<tool>/`. Every dashboard ticket names its tool folder, because `tickets/dashboard/` can hold tickets for more than one dashboard. Do not write a ticket for installing packages: `/run-tickets` does that.

### 2. Write the tickets

Use [ticket-template.md](ticket-template.md). Save each ticket as `tickets/<stage>/<number>-<short-title>.md`, for example `tickets/sql/01-remove-duplicate-orders.md`. Use two digits and English file names.

Three fields need the most care:

- **Suggested fix** (cleaning tickets): prefer the fix that loses the least information. Marking a row or emptying one bad value is better than deleting the row, because the rest of the row is often still good. Give the real alternatives, and say how each would change the results. When a value is corrected, put the corrected value in the original column, and mark the changed rows in a separate column. Never leave the wrong value under the normal name with the right one beside it, because the next person will use the normal name. The old value is still in the raw table. Ids are the exception: never overwrite or remove one. If two ids belong to the same person or thing, keep both rows and add a column that links them, such as `person_id`, because other tables and files still use the old id.
- **Depends on:** only tickets that must be finished first. An extra dependency blocks work for no reason, and a missing one gives a wrong answer.
- **How to check:** a test that can fail, with the expected result. Write "`clean_orders` has 5,210 rows: 5,240 raw rows minus 30 copies", not "check that the duplicates are gone". The expected number may assume only the tickets under "Depends on", because the user may delete, change or skip the others. For a question ticket, suggest a second way to reach the same number.

For a question ticket, copy the exact KPI rule from `brief.md` into the ticket. If a decision of the user in the source report changed that rule, use the new one and say so in the ticket. If the rule is missing, ask the user, because a KPI with a guessed rule gives a believable wrong number.

### 3. Show the list

Show a table with the number, title, type, question, affected rows and dependencies. Under it, list the tickets where the user has a real choice, with your suggestion for each. Update the files if the user asks for changes.

## Rules

- **Execute nothing.** Do not run cleaning or analysis, and do not create views. You may run a read-only query to confirm a count.
- **Original data stays unchanged.** No ticket may edit `data/raw/` or the raw tables. Cleaning goes into new views, tables or files.
- **Private data:** never write passwords or personal data in a ticket. Use counts and record ids. In the sql stage, say in the clean view tickets which personal columns (names, emails, phone numbers, street addresses) will be left out of `data/clean/`. Keep one only if a question needs it. Keep every other column, even if no question needs it now, because Python or the dashboard may. Always keep id columns such as `customer_id`, because joins need them.
- **Keep tickets short.** They are instructions, not reports.
- **Language:** write in the user's language. Keep file names, field labels and status words in English, because other skills search for them. The ticket statuses are `Open`, `Done` and `Blocked`.

## Finish

1. Save the tickets and show the list.
2. Remind the user to edit the tickets now, because running them means approving them.
3. Suggest the next skill and say why: `/run-tickets` with the same stage (and the same tool for a dashboard), to run the open tickets in order.
4. Stop. The user decides what to run next.
