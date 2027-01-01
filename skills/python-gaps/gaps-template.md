# Python gaps: <project name>

- **Data checked:** <`data/clean/`, or `data/csv/` if SQL was skipped>
- **SQL report:** <`reports/sql-report.md`, or "Skipped on purpose">
- **Checked on:** <date>

## In short

<Two or three sentences: which questions need Python, whether the data supports the planned methods, or that nothing is left for Python.>

## Questions

| No. | Status | Method or reason | Conditions met? |
|---|---|---|---|
| Q<n> | <Needs Python, Data Missing or Open (use SQL)> | <simplest method, or why Python is not needed> | <Yes, Partially, No or N/A> |

Repeat the block below for each question with status `Needs Python`:

### Q<n>. <Question as written in brief.md>

- **Why still open:** <what SQL could not answer>
- **Analysis needed:** <what must be estimated, tested or predicted>
- **Simplest method:** <chosen method, and why a simpler one is not enough>
- **Conditions and data check:** <sample sizes per group, independence such as repeated customers, time range, and whether the data meets each condition>
- **Expected result:** <what the output table, metric, interval or chart will show>
- **What it cannot prove:** <clear scope limit, such as no causal claim from a relation>

For `Data Missing` questions, state what data is needed; if offering a proxy, put it under "Decisions for you" with its weakness. For questions SQL can answer, note `/data-tickets sql`.

## Suggested extra questions (optional)

At most three suggestions that only Python can answer and that help the decision in `brief.md`. Added to the plan only if the user agrees. Write "None" if empty.

- <Suggested question, why it helps the decision, and the simplest method>

## Content problems (only if SQL was skipped)

Delete this section if `reports/sql-report.md` exists. Most serious first.

| No. | Problem | Rows affected | Effect on the questions | Evidence |
|---|---|---|---|---|
| P1 | <what is wrong> | <count> | <Q1: effect> | <read-only check and table> |

## Looks wrong, but is valid

Do not clean these. If SQL was run and nothing new was found, write "See `reports/sql-explore.md`."

| What | Why it is valid | Evidence |
|---|---|---|
| <valid pattern that looks odd> | <reason> | <read-only check and table> |

## Packages needed

List the Python packages to install in `.venv/` for this stage. Write "None" if nothing is left for Python.

- `<package>`: <what it is used for>

## Decisions made

- <What the user decided, and the date. If it changes a rule in `brief.md`, give the old and the new rule. Write "None yet" if empty.>

## Decisions for you

- <Proxies offered with their weakness, suggested extra questions to approve, or unresolved content problems if SQL was skipped. Write "None" if empty.>
