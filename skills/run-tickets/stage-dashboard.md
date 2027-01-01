# Dashboard stage guide

Create the dashboard file with code only. Never open or control Excel, Power BI or Tableau. The user opens the file.

## Before you write the file

Read **only** the format guide for the chosen tool, and check the official documentation it links to. These formats change between versions, and a file with one wrong field may not open at all.

| Tool | Format | Save in | Format guide |
|---|---|---|---|
| Excel | `.xlsx` | `dashboard/excel/` | [format-excel.md](format-excel.md) |
| Power BI | `.pbip` project | `dashboard/powerbi/` | [format-powerbi.md](format-powerbi.md) |
| Tableau | `.twb` or `.twbx` | `dashboard/tableau/` | [format-tableau.md](format-tableau.md) |

Keep the script that creates the file in the same tool folder, so that it can be created again. Each ticket names its tool folder: write only inside that folder, because the project may hold other dashboards.

## Building

- Follow `reports/dashboard-plan-<tool>.md` for the ticket's tool: its KPIs, pages, filters, visuals and visible notes.
- Use the data in `data/clean/`. If you reshape or combine it, do that in the build script.
- Calculate with formulas or measures in the tool when you can, so that filters work. A number pasted as text stays the same when the user filters.
- If something in the plan cannot be created with code, do not replace it silently. Write it in `dashboard/<tool>/README.md` as a step for the user.
- Do not include personal data. A dashboard file is often shared with its data inside.

## Checks

- Validate the file against the official schema if one exists. Write the result and schema version in the ticket.
- Run the tool-specific structural checks from the format guide: re-open or parse the file and verify that every sheet, table, column, measure or field reference exists.
- Recalculate each KPI from `data/clean/` and compare it with the reports. Every number must match. If one does not, mark the ticket `Blocked`.
- You cannot see the dashboard, so do not say that it looks right or that it opens. Say only what you checked.

## dashboard/<tool>/README.md

Write it for someone who has never seen the project:

1. Which program and version they need, and how to open the file.
2. How to connect the file to the data, and what to change if the folder moves.
3. The steps to finish by hand, in order.
4. Two or three numbers they should see after opening, so that they can tell it works.
