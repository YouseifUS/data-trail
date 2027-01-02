---
name: data-report
description: Write a clear report for the decision-maker from the verified work of a stage (sql, python or dashboard), and update question statuses and changed rules in brief.md.
argument-hint: "[sql | python | dashboard]"
disable-model-invocation: true
---

# Data report

Turn the verified results of this stage into a clear story for the person named in `brief.md` who makes the decision, not for an analyst. Then bring `brief.md` up to date.

Run this skill only when the user asks for it by name.

The user names the stage when they start this skill: `sql`, `python` or `dashboard`. If the stage is missing or is something else, ask which one they mean.

## Before you start

1. Read `brief.md`, the tickets in `tickets/<stage>/`, the stage code, the source report (for "Decisions made"), and `reports/<stage>-review.md`. For the `dashboard` stage, also read `reports/sql-report.md`, `reports/python-report.md` (if it exists), and for each dashboard its `dashboard/<tool>/README.md` and `reports/dashboard-review-<tool>.md`. In this stage, `reports/<stage>-review.md` means each dashboard's review file, and `<tool>` is `excel`, `powerbi` or `tableau`. One final report covers every dashboard in the project.
2. Check the review before writing:
   - If `reports/<stage>-review.md` is missing, or its verdict is `Needs fixes`, tell the user and ask before going on.
   - Check that the review is not older than the work: if tickets or code changed after the review, tell the user and ask before going on.
3. Choose the output file and template:
   - `sql`: `reports/sql-report.md` using [report-template.md](report-template.md)
   - `python`: `reports/python-report.md` using [report-template.md](report-template.md)
   - `dashboard`: `reports/final-report.md` using [final-report-template.md](final-report-template.md)
4. If the report already exists, update it and keep the user's edits.

## Steps

### 1. Write the report

Write for the decision-maker named in `brief.md`, in simple words. Order sections by importance to their decision.

- **Start with the main answer** in a few sentences so the reader knows the outcome immediately.
- **One section per answered question:** the question, the finding, what it means, and the recommendation. Add a table only where it helps.
- **Point every number to its code:** cite the file and chapter or notebook section in a light way that does not disturb reading (such as a source line at the end of a section or table).
- **Use only verified numbers:** take numbers from the current code output or ticket results verified by the review. Never invent or recompute new analysis here. If a needed number was not produced by any code, say so and suggest a ticket.
- **Show what a rate is divided by:** if a table has a rate, it also shows the two numbers behind it, so that the reader gets the same rate. If some rows are left out of the rate, show the count without them.
- **State limits honestly:** report effect sizes, small groups, cleaning decisions that change the numbers and by how much, open problems, and unanswered questions with what is needed to answer them.
- **Unanswered questions:** in `reports/sql-report.md`, list every unanswered question clearly with its status and reason, because `/python-gaps` reads this section next.
- **Final report (`dashboard` stage):** pull the answers from all stages together, explain how to open and use the dashboard (from each `dashboard/<tool>/README.md`), and list the remaining open problems. Dashboard numbers must match the reports; if they do not, stop and tell the user.

### 2. Update brief.md

This is the only skill that updates `brief.md`, so that the brief always reflects verified work:

- Update each question's status (`Open`, `Answered`, `Needs Python`, `Data Missing`). Mark a question `Answered` only if a `Done` ticket answers it and the review did not reject it.
- Update any KPI definition, assumption or "Still unknown" item that a user decision (see "Decisions made" in the source report) or a verified finding changed.
- Change only those lines. Never renumber questions. Keep a list of every change to show the user.

## Rules

- **No false causes.** Never claim a cause from a relation.
- **Grounded recommendations.** Every recommendation must follow from a finding; mark it clearly when it is a suggestion to test.
- **Original data stays unchanged.** Never edit `data/raw/` or raw tables.
- **Private data:** never write passwords or personal data anywhere, and never ask for a password in chat.
- **Language:** write in the user's language. Keep file names, field labels and status words (`Open`, `Answered`, `Needs Python`, `Data Missing`) in English, because other skills search for them.

## Finish

1. Save the report and the updated `brief.md`.
2. Give a short summary of the report and list each change made to `brief.md`.
3. Suggest the next skill and say why:
   - After `sql`: `/python-gaps` if any question is still `Open` or `Needs Python`, otherwise `/dashboard-plan`.
   - After `python`: `/dashboard-plan`.
   - After `dashboard`: nothing, the project is finished; list what remains.
4. Stop. The user decides what to run next.
