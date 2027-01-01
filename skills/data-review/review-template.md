# Data review: <project name> (<stage>)

- **Stage:** <sql, python or dashboard>
- **Reviewed on:** <date>
- **Run:** <1st review, or 2nd review after fixes>
- **Verdict:** <Ready for report | Needs fixes>

## Summary

<Two or three sentences: overall reliability of the stage, the main findings, and why the verdict was given.>

## What was checked

- **Method:** <how code was rerun read-only or parsed, and how results were verified>
- **Scope:** <files, views, notebooks or dashboard files checked>
- **Could not check:** <anything that could not be verified and why, or "Nothing">

## Recalculated numbers

| Question | Reported value | Recalculated value | Method | Match |
|---|---|---|---|---|
| Q1 | <value from ticket/code> | <independent value> | <how recalculated> | <Yes / No> |

## Problems found

Write "None" if no problems were found.

| Ticket | Severity | Summary | Status |
|---|---|---|---|
| <number> | <High, Medium or Low> | <one-line description> | <Open or Done> |

## Blocked or Open tickets

Write "None" if all tickets are Done.

| Ticket | Status | What it affects |
|---|---|---|
| <number> | <Blocked or Open> | <questions or outputs affected, and what is needed> |

## Open problems for the report

List items that do not block the report (such as Low tickets, user-decision blocks or missing data) so `/data-report` states them honestly. Write "None" if empty.

- <item and its effect>

## Layout checklist (dashboard stage only)

Delete this section for sql and python stages.

- [ ] <visual or layout check the user must perform after opening the file>
