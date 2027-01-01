# Dashboard plan: <project name>

- **Tool and format:** <Excel (.xlsx), Power BI (.pbip) or Tableau (.twb / .twbx)>
- **Output folder:** <`dashboard/excel/`, `dashboard/powerbi/` or `dashboard/tableau/`; the file, its script and its `README.md` all go here>
- **Audience and cadence:** <who uses it, for which decision, and how often>
- **Opened on:** <operating system and program, if relevant>
- **Sources read:** `brief.md`, `reports/sql-report.md`, `reports/python-report.md` (or "None"), `data/clean/`
- **Planned on:** <date>

## In short

<Two or three sentences: the decision this dashboard supports, what the user must see first, and the main message of each page.>

## KPIs

Only answered questions get a number. Every expected value comes from the verified reports.

| KPI | Question | Exact rule | Source columns | Expected value today | Report source |
|---|---|---|---|---|---|
| <name> | Q<n> | <formula and exclusions> | `<table>.<col>` | <exact number> | <file and section> |

## Data model

### Tables

| Table | Source file | One row is | Rows | Key |
|---|---|---|---|---|
| <name> | `data/clean/<file>.csv` | <grain> | <count> | `<key>` |
| Date (if needed) | generated in tool or script | one calendar day | <count> | `date` |

### Relationships

List each link with its one-to-many direction (one side to many side) and join key. Add a date table if months or periods are compared.

- `<one_table>.<key>` (one) to `<many_table>.<key>` (many)

## Pages and visuals

One main message per page, and as few visuals as answer the questions. Repeat the block below for each page.

### Page <n>: <page title>

- **Purpose:** <the single main message of this page>
- **Filters:** <filter field, default value, and which visuals it affects>

| Question | Visual type | Why this type | Title | Fields | Visible note |
|---|---|---|---|---|---|
| Q<n> | <bar, line, KPI card, table> | <reason> | <finding or question> | <axis, value, series> | <limit to show next to it, or "None"> |

## Chart and colour rules

- **Sorting and axes:** sort category bars by value; start bar axes at zero; use lines for time; avoid pie charts with many slices.
- **Consistent colours:** <fixed colour mapping for categories, statuses or metrics across every page>
- **Not colour alone:** <labels, icons, patterns or direct text used alongside colour>

## Visible notes and limits

Limits from the reports that must be visible next to their numbers in the dashboard.

- **<Affected visual or KPI>:** <short plain-language note, such as missing dates or a confirmed outlier>

## Unanswered questions (not shown)

Write "None" if every question in `brief.md` is answered.

| No. | Question | Status | Reason not shown |
|---|---|---|---|
| Q<n> | <question from brief.md> | <Open, Needs Python or Data Missing> | <why no number is shown> |

## Manual steps and user checks

- **Cannot be created with code in <tool>:** <steps the user must finish by hand, in order, or "None">
- **Only the user can check by opening the file:** <layout, readability, filter updates, formatting and matching the key numbers>

## Decisions made

- <What the user confirmed or decided, and the date. Write "None yet" if empty.>

## Decisions for you

- <Any open design choice before building. Write "None" if empty.>
