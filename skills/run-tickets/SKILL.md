---
name: run-tickets
description: Run the open tickets of a stage (sql, python or dashboard) in order, or one ticket by number. Checks each result and writes it in the ticket.
argument-hint: "[sql | python | dashboard] [excel | powerbi | tableau] [ticket number]"
disable-model-invocation: true
---

# Run tickets

Do the work in the tickets, check it, and record what happened. Running this skill means that the user approves the tickets, so do not ask for approval again. But approval does not make a wrong ticket right: the user relies on you to notice.

Run this skill only when the user asks for it by name.

The user names the stage when they start this skill: `sql`, `python` or `dashboard`. If the stage is missing or is something else, ask which one they mean. For `dashboard`, they can also name the tool: `excel`, `powerbi` or `tableau`. They can add a ticket number to run only that ticket. Without a number, run all open tickets of the stage, or of the chosen tool for a dashboard.

## Before you start

1. Read `brief.md` and every ticket in `tickets/<stage>/`. If either is missing, ask the user: did they skip that step on purpose, or do they want to run `/data-brief` or `/data-tickets` first?
2. Read the guide for this stage only. It says where the code goes and what to check:
   - sql: [stage-sql.md](stage-sql.md)
   - python: [stage-python.md](stage-python.md)
   - dashboard: [stage-dashboard.md](stage-dashboard.md)
3. In the dashboard stage, choose the tool first. Each ticket names its tool folder, such as `dashboard/excel/`. Use the tool the user named, or the tool of the ticket number they gave. If they gave neither and the open tickets are for more than one tool, ask which one to run. Leave the tickets of the other tools alone.
4. Choose the tickets:
   - **No ticket number:** all tickets with the status `Open` (in the dashboard stage, only those for the chosen tool), in number order, but always after the tickets they depend on.
   - **A ticket number:** only that ticket, whatever its status. This is how the user retries a `Blocked` ticket. If it depends on a ticket that is not `Done`, say so and ask.

If there is nothing to run, say so and stop.

## For each ticket

1. **Read it again.** The user may have changed the suggested fix. The ticket decides, not your memory of the exploration.
2. **Test its assumption before you change anything.** Use a read-only query to look at the rows it affects. Are they really what the ticket says they are?
   - **The ticket is wrong** if it would remove or change valid data, give a wrong number, or break a KPI rule in `brief.md` that the user has not changed since. Do not follow it, and do not replace it with your own fix. Mark it `Blocked` and stop work on it.
   - **The ticket is right, but you see a better way.** Do what it says, and write the alternative in the result. The user approved this ticket, not your alternative.
3. **Check it.** Run every test under "How to check", and the checks in the stage guide. A query that runs without an error can still be wrong.
4. **Write the result** in the ticket: the outcome in a few lines, the numbers from the checks, and where the code is. Tick the tests that passed.
5. **Set the status:**
   - `Done`, only if every check passed.
   - `Blocked`, if it failed or is wrong. Write the reason, the evidence, and what the user has to decide. Remove its unfinished code, so that the files still run from start to end.
6. **Protect the tickets that depend on it.** Do not run a ticket that depends on a `Blocked` one. Leave it `Open` and write "Waiting for ticket <number>" in its result. Continue with the tickets that do not depend on it.

Never adjust a check until it passes. A failed check is information that the user needs.

## When finished work changes

If you changed something that `Done` tickets depend on, such as a clean view, their results may now be wrong. Run those tickets again, update their results, and tell the user which numbers changed from what to what.

## Rules

- **Original data stays unchanged.** Never edit `data/raw/` or the raw tables. All cleaning goes into new views, tables or files. If a mistake is found later, the original must still be there.
- **Every number points to its code.** In each result, name the file and the section that produced the number.
- **No false causes.** If the analysis shows only that two things move together, say that. Do not say that one causes the other.
- **No guessing.** If a ticket is missing something that changes the result, mark it `Blocked` and ask.
- **Private data:** never write passwords or personal data in tickets or code. Use ids and counts. Connect with a login that is already set up, and never ask for a password in the chat.
- **Language:** write in the user's language. Keep file names, field labels and status words in English, because other skills search for them.
- **Do not change `brief.md`.** `data-report` updates the question statuses after the review.

## Finish

1. Make sure that the code of the whole stage runs from start to end, not only the last ticket.
2. Summarize in a few lines: how many tickets are `Done`, `Blocked` and waiting, and the main answers.
3. For each `Blocked` ticket, give the reason and the decision you need.
4. Suggest the next step and say why:
   - `/data-review` with the same stage (and the same tool for a dashboard), in a **new session**, so that the review is not influenced by this work.
   - If tickets are `Blocked`, suggest solving those first.
5. Stop. The user decides what to run next.
