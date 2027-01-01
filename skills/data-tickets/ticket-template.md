# Ticket template

Use the fields below in this order. Delete the sections that do not fit the type.

Types:

- `Cleaning`: fixes one data problem.
- `Question`: answers one business question.
- `Build`: creates something else, such as a data model or a dashboard page.
- `Fix`: corrects a problem found by `/data-review`. Only this type has a severity.

---

```markdown
# <number>. <short title>

- **Status:** Open
- **Type:** <Cleaning, Question, Build or Fix>
- **Severity:** <High, Medium or Low. Fix tickets only>
- **Question:** <Q1, Q3, or "All">
- **Tables or files:** <what it reads and what it creates>
- **Depends on:** <ticket numbers, or "None">
- **Source:** <for example, P2 in reports/sql-explore.md, Chapter 3>

## What to do

<The change or the answer needed, in a few sentences. For a question, include the exact KPI rule.>

## Cleaning decision

<Cleaning tickets only.>

- **Affected rows:** <count, from the evidence>
- **Suggested fix:** <what to do with these rows>
- **Reason:** <why this is the best choice>
- **Alternatives:** <other choices, and how each would change the results>

## How to check

- [ ] <a test with the expected result>

## Result

<Empty. `/run-tickets` fills this in.>
```
