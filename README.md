# data-trail

`data-trail` is a set of nine Claude Code skills that take a data analyst from the first business question to a finished dashboard. By the end of a project, you have a written brief, clean data files, reproducible SQL scripts and Python notebooks, reviewed reports with every number tied to its code, and a dashboard in Excel, Power BI, or Tableau.

## How it works

You run each skill by hand. You can skip a stage you do not need, and the next skill asks whether you skipped it on purpose. Each skill saves its output files, sums up what it did, suggests the next skill, and stops. Between steps, you read and edit the files to confirm decisions or adjust tickets. No skill starts another.

```mermaid
flowchart TD
    brief["/data-brief"] --> prep["/excel-prep (optional)"]
    prep --> sqle["/sql-explore"]
    brief --> sqle

    subgraph sql["SQL stage"]
        sqle --> sqlt["/data-tickets sql"]
        sqlt --> sqlr["/run-tickets sql"]
        sqlr --> sqlv["/data-review sql"]
        sqlv -->|"Needs fixes"| sqlr
        sqlv -->|"Ready for report"| sqlp["/data-report sql"]
    end

    sqlp --> pyg["/python-gaps"]

    subgraph py["Python stage"]
        pyg --> pyt["/data-tickets python"]
        pyt --> pyr["/run-tickets python"]
        pyr --> pyv["/data-review python"]
        pyv -->|"Needs fixes"| pyr
        pyv -->|"Ready for report"| pyp["/data-report python"]
    end

    pyp --> dpl["/dashboard-plan"]

    subgraph dash["Dashboard stage"]
        dpl --> dt["/data-tickets dashboard"]
        dt --> dr["/run-tickets dashboard"]
        dr --> dv["/data-review dashboard"]
        dv -->|"Needs fixes"| dr
        dv -->|"Ready for report"| dp["/data-report dashboard"]
    end
```

## Skills

| Command | What it does | Files it writes |
|---|---|---|
| `/data-brief` | Interviews you one question at a time on the domain, questions, and KPIs | `brief.md` |
| `/excel-prep` | Turns messy spreadsheets or CSVs into tidy CSVs (structure only) | `data/csv/*.csv` |
| `/sql-explore` | Explores a database or CSVs read-only and lists data problems | `sql/00-load.sql`, `sql/01-explore.sql`, `reports/sql-explore.md` |
| `/python-gaps` | Plans the simplest Python methods for questions SQL did not answer | `reports/python-gaps.md` |
| `/dashboard-plan` | Interviews you and designs a focused dashboard without building it | `reports/dashboard-plan-<tool>.md` |
| `/data-tickets [sql \| python \| dashboard]` | Splits a stage's exploration or plan into small, ordered tickets | `tickets/<stage>/*.md` |
| `/run-tickets [sql \| python \| dashboard] [ticket number]` | Runs open tickets (or one ticket) in order, checks results, and logs them | `sql/`, `notebooks/`, `dashboard/<tool>/`, `data/clean/`, ticket results |
| `/data-review [sql \| python \| dashboard]` | Recalculates results read-only and opens `Fix` tickets for real problems | `reports/<stage>-review.md` (`dashboard-review-<tool>.md`), `tickets/<stage>/*.md` |
| `/data-report [sql \| python \| dashboard]` | Writes a decision-maker report from verified results and updates `brief.md` | `reports/<stage>-report.md` (or `reports/final-report.md`), `brief.md` |

## Installation

Clone the repository and copy all nine folders from `skills/` into your Claude Code skills folder. Keep all nine together, because `data-review` uses the ticket template inside `data-tickets`.

```sh
git clone https://github.com/YouseifUS/data-trail.git

# For one project:
mkdir -p .claude/skills && cp -r data-trail/skills/* .claude/skills/

# Or for all projects:
mkdir -p ~/.claude/skills && cp -r data-trail/skills/* ~/.claude/skills/
```

**Requirements:**
- Claude Code
- PostgreSQL or MySQL with its command line client for the SQL stage
- Python 3 for the Python stage, Excel preparation, and dashboard builds
- Excel, Tableau, or Power BI Desktop (Windows only) to open the dashboard

**Database login:** set up `~/.pgpass` (PostgreSQL) or a MySQL login path before running SQL skills. The skills never ask for a password.

## Start a project

Create a project folder with this layout and copy your original files into `data/raw/`:

```text
my-project/
├── brief.md
├── data/
│   ├── raw/
│   ├── csv/
│   └── clean/
├── sql/
├── notebooks/
├── tickets/
├── reports/
└── dashboard/
```

Open Claude Code in the project folder and run `/data-brief`. After you confirm `brief.md`, run `/excel-prep` if your source files are Excel workbooks or structurally messy CSVs, or go straight to `/sql-explore` for clean CSVs or a database.

## Example walkthrough

The `examples/shop-orders/` folder holds a worked example built on synthetic data from [examples/make_dataset.py](examples/make_dataset.py):

- **Brief:** [brief.md](examples/shop-orders/brief.md) sets six questions for an online shop in Egypt across 2,446 raw order rows and 4,715 item rows in 2025. Q6 (most profitable categories) stayed `Data Missing` because no file has product costs.
- **SQL exploration:** [00-load.sql](examples/shop-orders/sql/00-load.sql) loaded all five CSVs as text, and [01-explore.sql](examples/shop-orders/sql/01-explore.sql) and [sql-explore.md](examples/shop-orders/reports/sql-explore.md) found 15 problems, including order O00778 with 999 units instead of 3 (667,320.00 too high), test account `C0999` (15 orders, 285,750.00), 33 unusable delivery dates, and 14 missing days in August. They kept valid outliers such as wholesale order O02396 (400 units, 148,400.00).
- **SQL tickets, run, review, and report:** 19 tickets built clean views in [02-clean.sql](examples/shop-orders/sql/02-clean.sql), answered Q1, Q3, Q4, and Q5 in [03-answers.sql](examples/shop-orders/sql/03-answers.sql), and exported `data/clean/` in [04-export.sql](examples/shop-orders/sql/04-export.sql). [sql-review.md](examples/shop-orders/reports/sql-review.md) recalculated every figure from raw CSVs with verdict `Ready for report`, and [sql-report.md](examples/shop-orders/reports/sql-report.md) reported Aswan (39.5%) and Tanta (24.9%) as the highest late rates, revenue of 5,928,350.25 across 6,234 units, and a 58.1% repeat rate (365 of 628 customers).
- **Python gaps, run, review, and report:** [python-gaps.md](examples/shop-orders/reports/python-gaps.md) planned clustered tests for Q2 and two extra checks. [02-late-orders-and-returns.ipynb](examples/shop-orders/notebooks/02-late-orders-and-returns.ipynb) found that 23.8% of late orders had a return against 9.8% of on-time orders (a 14.05-point gap, 95% interval 10.02 to 18.09). The first review opened Fix ticket [08](examples/shop-orders/tickets/python/08-s1-show-tanta-depends-on-large-customers.md) because Tanta's gap (7.6 points, -1.1 to 16.2) rises to 14.2 points (3.0 to 25.4) without the 20 largest customers; after fixing [06-late-rate-differences-between-cities.ipynb](examples/shop-orders/notebooks/06-late-rate-differences-between-cities.ipynb), [python-review.md](examples/shop-orders/reports/python-review.md) passed and [python-report.md](examples/shop-orders/reports/python-report.md) confirmed Aswan (+22.5 points) while marking Tanta uncertain.
- **Dashboard plan, build, review, and final report:** [dashboard-plan.md](examples/shop-orders/reports/dashboard-plan.md) designed a three-sheet Excel workbook ([shop_orders_2025.xlsx](examples/shop-orders/dashboard/shop_orders_2025.xlsx), documented in [dashboard/README.md](examples/shop-orders/dashboard/README.md)) with no personal data. [dashboard-review.md](examples/shop-orders/reports/dashboard-review.md) recalculated the numbers from the raw CSVs and checked all 234 formulas. The first review opened Fix ticket [16](examples/shop-orders/tickets/dashboard/16-units-chart-toys-wholesale-note.md) because the units chart put Toys first with 1,370 units, and without the wholesale order it has 970, the fewest. After the fix the review passed, and [final-report.md](examples/shop-orders/reports/final-report.md) brought all the answers together for the owners. Nobody has opened this workbook in Excel yet.

For `/excel-prep`, `examples/nile-stores/` shows a messy workbook ([sales report 2025.xlsx](examples/nile-stores/data/raw/sales%20report%202025.xlsx)) generated by [examples/make_messy_workbook.py](examples/make_messy_workbook.py) alongside the five tidy CSVs made from it ([sales.csv](examples/nile-stores/data/csv/sales.csv), [branch_targets.csv](examples/nile-stores/data/csv/branch_targets.csv), [expenses.csv](examples/nile-stores/data/csv/expenses.csv), [stock.csv](examples/nile-stores/data/csv/stock.csv), and [old_prices.csv](examples/nile-stores/data/csv/old_prices.csv)).

## Rules the skills follow

- **Original data never changes.** Files in `data/raw/` and raw database tables are never edited; cleaning happens in new views or files.
- **Ask and do not guess.** Ambiguous rules, missing data, and doubtful records are put to you rather than filled in silently.
- **Every number points to its code.** Tickets and reports cite the script, query, or notebook section that produced each figure.
- **No cause from a relation.** A statistical link is reported as a link, never as proof that one thing caused another.
- **No passwords or personal data.** Reports, tickets, code, and dashboards exclude passwords, names, emails, and phone numbers.
- **A wrong ticket is not followed.** If a ticket would change valid data or break a KPI rule, `/run-tickets` marks it `Blocked` and explains why. Tickets that do not depend on it continue.

## Limits

- Tested with PostgreSQL 18 and MySQL on one synthetic dataset on a Mac.
- Dashboards are generated with code and never opened by the skills, so you must open them and check the layout, formulas, and filters yourself.
- The Power BI and Tableau outputs were checked against the official schemas, but have not been opened in Power BI Desktop or Tableau.
- A review by the same model can still miss errors, so read the reports and verify key numbers yourself.

## License

[MIT](LICENSE)
