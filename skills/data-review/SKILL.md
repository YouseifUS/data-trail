---
name: data-review
description: Review the completed work of a stage (sql, python or dashboard) by rerunning and recalculating results read-only. Writes reports/<stage>-review.md and opens Fix tickets for problems found.
argument-hint: "[sql | python | dashboard] [excel | powerbi | tableau]"
disable-model-invocation: true
---

# Data review

Check the work of this stage independently, without changing code, data or existing tickets. Start your reply with one line noting that this skill works best in a new session, because a reviewer who did the work sees what they expect; then continue without stopping.

Run this skill only when the user asks for it by name.

The user names the stage when they start this skill: `sql`, `python` or `dashboard`. If the stage is missing or is something else, ask which one they mean. For `dashboard`, they can also name the tool: `excel`, `powerbi` or `tableau`.

## Before you start

Read `brief.md`, the source report for the stage, all tickets in `tickets/<stage>/`, the stage code, and any earlier stage reports (`reports/sql-report.md`, `reports/python-report.md`):

| Stage | Source report | Written by |
|---|---|---|
| sql | `reports/sql-explore.md` | `/sql-explore` |
| python | `reports/python-gaps.md` | `/python-gaps` |
| dashboard | `reports/dashboard-plan-<tool>.md` | `/dashboard-plan` |

There is one dashboard plan per tool (`excel`, `powerbi`, `tableau`). Review the dashboard for the tool the user named. If they named none and more than one plan exists, ask which dashboard to review. Read only that tool's tickets and `dashboard/<tool>/`, and write the review to `reports/dashboard-review-<tool>.md`. Wherever this skill says `reports/<stage>-review.md`, that is the file for the dashboard stage.

If a needed file is missing, ask whether that step was skipped on purpose or if the user wants to run its skill first. If `reports/<stage>-review.md` already exists, this is a re-review after fixes: verify every `Fix` ticket again, whatever its status says, and check whether any fix broke something else.

Read [stage-checks.md](stage-checks.md) for the checks specific to this stage.

## Steps

### 1. Check the work, not the comments

Rerun the code read-only or recompute the results as described in [stage-checks.md](stage-checks.md). Never trust ticket results or comments without checking the actual output.

Check every stage for:

- **Row counts and joins:** row counts from raw to clean, and joins that multiply or lose rows.
- **Totals, filters and logic:** match every filter and calculation against the KPI rules in `brief.md` and any rule changed under "Decisions made" in the source report.
- **Valid data kept:** inspect the removed and changed rows themselves, and verify that nothing listed under "Looks wrong, but is valid" was cleaned.
- **Independent recalculation:** recalculate every key number in a different way from the original code (such as from raw tables, or from `data/clean/` with Python). Repeating the same query proves nothing.
- **Answers and claims:** check that each answer really answers its question as written in `brief.md`, and that no result claims a cause from a relation.
- **Privacy:** check that no passwords or personal data appear in reports, tickets, code or `data/clean/`. Ids are fine, and a personal column kept because a question needs it is fine.

### 2. Open Fix tickets for real problems

Before opening a ticket, try to prove the problem wrong: a false alarm costs the user time and can break correct work. Do not report a decision the user made as a problem, and do not open a second ticket for a problem that already has one. The exception is a `Done` fix that did not work: open a new ticket that names the old one, because you do not change existing tickets.

Open one ticket per problem in `tickets/<stage>/` using [ticket-template.md](ticket-template.md), with Type `Fix` and numbers continuing from the highest existing ticket. Include evidence, the expected value, and a check that can fail; both the expected numbers and suggested fix must come from evidence.

- `High`: a wrong answer, lost valid data or leaked personal data.
- `Medium`: could mislead, or will go wrong later, but no main answer changes.
- `Low`: clarity or tidiness.

### 3. Write the review report

Write or update `reports/<stage>-review.md` using [review-template.md](review-template.md). Record what was checked and how, what could not be checked, the recalculated numbers table, and what any `Blocked` or `Open` tickets affect.

Set **Verdict** on its own field line to one of two exact English phrases:

- `Needs fixes`: a `Fix` ticket with severity `High` or `Medium` is not `Done`, or its fix did not work. A `Blocked` one counts too, because the wrong result is still there. It stops counting only if the user decided to accept the problem.
- `Ready for report`: everything else. `Low` tickets do not stop the report. Neither do other tickets that are `Blocked` or `Open`, or questions with no data, but list them as open problems for the report.

## Rules

- **Fix nothing.** Never change code, views, data, existing tickets or `brief.md`. Write only `reports/<stage>-review.md` and new `Fix` tickets.
- **Original data stays unchanged.** Never edit `data/raw/` or raw tables.
- **Private data:** never write passwords or personal data anywhere, and never ask for a password in chat.
- **Language:** write in the user's language. Keep file names, field labels, status words, severity (`High`, `Medium`, `Low`) and verdict (`Ready for report`, `Needs fixes`) in English, because other skills search for them.

## Finish

1. Save `reports/<stage>-review.md` and any new `Fix` tickets.
2. Give a short summary with the verdict, the key findings, and any open problems.
3. Suggest the next skill and say why: `/run-tickets` with the same stage (and the same tool for a dashboard) if `Needs fixes` (then `/data-review` again after fixes), or `/data-report` with the same stage if `Ready for report`.
4. Stop. The user decides what to run next.
