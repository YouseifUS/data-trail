---
name: python-gaps
description: Decide what Python should do for business questions that SQL did not answer. Checks data conditions read-only and writes reports/python-gaps.md without running the analysis.
disable-model-invocation: true
---

# Python gaps

Decide which unanswered questions truly need Python, choose the simplest method that fits each one, and check whether the data meets its conditions. Write only `reports/python-gaps.md`: no notebooks, no code files, no charts, and no analysis results.

Run this skill only when the user asks for it by name.

## Before you start

1. Read `brief.md` and `reports/sql-report.md`.
2. If `brief.md` is missing, ask whether it was skipped on purpose or if the user wants to run `/data-brief` first. Without it, ask for the business questions.
3. If `reports/sql-report.md` is missing, ask whether the SQL stage was skipped on purpose:
   - If yes, inspect `data/csv/` (or `data/raw/` if `data/csv/` is empty) read-only. If the only files are Excel files, suggest `/excel-prep` and stop.
   - If no, suggest running the SQL stage first and stop.
4. Check `data/clean/` when it exists, to verify whether the data is enough for each planned method.
5. If `reports/python-gaps.md` already exists, update it and keep the user's edits.

## Steps

### 1. Inspect the data read-only

Use small read-only commands to verify the facts you need, without running the actual analysis or reporting its result:

- Check sample sizes per group, repeated rows per entity (such as several orders from the same customer), time range and missingness in `data/clean/` (or `data/csv/` if SQL was skipped).
- **If SQL was skipped on purpose:** inspect `data/csv/` (or `data/raw/` CSV files) for content problems (duplicates, missing values, mixed formats, outliers, broken links) in the same way as `/sql-explore`. For each problem, count affected rows, measure its effect on each question, and record evidence. List items that look wrong but are valid under "Looks wrong, but is valid", because `/data-tickets python` needs both sections to write cleaning tickets.

### 2. Plan each unanswered question

Review every question that is not `Answered`:

- **Can SQL answer it after all?** If yes, say so and suggest `/data-tickets sql` instead of Python.
- **`Data Missing` stays `Data Missing`.** State exactly what data is needed and who might have it. Never invent a proxy silently; you may offer a proxy as a choice under "Decisions for you", along with its weakness.
- **For each `Needs Python` question**, record: why it is still open, what analysis it needs, the simplest method that answers it, the method's conditions and whether the data meets them, what the output will look like, and what the method cannot prove.
- **Simplest method first.** Prefer a count, a comparison with a confidence interval or a simple test before a regression, and a regression before machine learning. Propose machine learning only when the question genuinely requires prediction and simpler methods cannot answer it, and explain why.

### 3. Optional extra questions

You may suggest at most three extra questions that only Python can answer, and only if they directly help the decision in `brief.md`. Mark them clearly as suggestions and include them in the plan only if the user agrees. Never edit `brief.md`.

### 4. Write `reports/python-gaps.md`

Use [gaps-template.md](gaps-template.md). Include the packages needed for the planned methods. If nothing is left for Python, state that clearly and still write the short report so the project record is complete.

## Rules

- **Plan only.** Do not run the analysis itself, do not report analysis results, and do not create notebooks, scripts or charts.
- **Original data stays unchanged.** Never edit `data/raw/`, `data/csv/`, `data/clean/` or `brief.md`.
- **No false causes.** Always state what each method cannot prove; a relation does not prove a cause.
- **Ask, do not guess.** Put proxies, suggested extra questions and unresolved data choices under "Decisions for you".
- **Private data:** never write passwords or personal data in reports or commands. Use counts and ids.
- **Language:** write in the user's language. Keep file names, field labels and status words (`Open`, `Answered`, `Needs Python`, `Data Missing`) in English, because other skills search for them.

## Finish

1. Save `reports/python-gaps.md`.
2. Give a short summary: which questions need Python and with what method, which remain `Data Missing` or belong in SQL, and any decisions for the user.
3. Suggest the next skill and say why: `/data-tickets python` to turn the plan into ordered tickets, or `/dashboard-plan` if nothing is left for Python.
4. Stop. The user decides what to run next.
