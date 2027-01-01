# SQL exploration: <project name>

- **Database:** <type and version, database name, host>
- **Login:** <the method, for example `~/.pgpass`. Never the password>
- **Evidence:** `sql/01-explore.sql`, run on <date>

## In short

<Two or three sentences: can we trust this data, and what must be fixed first?>

## Tables

| Table | One row is | Rows | Key |
|---|---|---|---|
| <name> | <meaning> | <count> | <column, and whether it is unique> |

## Problems

Most serious first.

| No. | Problem | Rows affected | Effect on the questions | Evidence |
|---|---|---|---|---|
| P1 | <what is wrong> | <count> | <Q1: too high by 3%> | <Chapter 1, query 1.2> |

## Looks wrong, but is valid

Do not clean these.

| What | Why it is valid | Evidence |
|---|---|---|
| <for example, cancelled orders with no delivery date> | <reason> | <Chapter 4, query 4.3> |

## Questions

| No. | Status | Why | Evidence |
|---|---|---|---|
| Q1 | <Open, Needs Python or Data Missing> | <one sentence> | <Chapter 6, query 6.1> |

## Decisions made

- <What the user decided, and the date. If it changes a rule in `brief.md`, give the old and the new rule. Write "None yet" if empty.>

## Decisions for you

- <What the data cannot settle, the possible readings, and what you suggest. If you are not sure that rows are wrong, suggest keeping them.>
