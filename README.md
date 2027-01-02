<p align="center">
  <img src="assets/banner.svg" alt="Data Trail: from a business question, through SQL and Python, to a dashboard" width="100%">
</p>

<p align="center">
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/format-Agent%20Skills-4FD1C5" alt="Format: Agent Skills"></a>
  <a href="#skills"><img src="https://img.shields.io/badge/skills-9-12344A" alt="Nine skills"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-F6AD55" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#workflow">Workflow</a> ·
  <a href="#skills">Skills</a> ·
  <a href="#installation">Installation</a> ·
  <a href="#contributing">Contributing</a>
</p>

**Data Trail** is a set of nine skills that guide your coding agent through a full data analysis project, from the first business question to a finished dashboard. You stay in control: each skill does one step, saves its work in files you can read and edit, and stops.

At the end of a project you have:

- a written brief with exact KPI definitions
- clean data, with your original files unchanged
- SQL scripts and Python notebooks that can be run again
- reviewed reports, with every number tied to the code that produced it
- a dashboard in Excel, Power BI or Tableau

The skills use the open [Agent Skills](https://agentskills.io) format, which is supported by Claude Code, Codex, Cursor, Gemini CLI, OpenCode, Antigravity and many other agents.

## Quick start

1. In your project folder, install the skills (needs Node.js 22.20 or later):

   ```sh
   npx skills add YouseifUS/data-trail --skill '*' --agent <agent>
   ```

   Replace `<agent>` with your agent, such as `claude-code` or `codex`. See [Installation](#installation) for more names.

2. Copy your original data files into `data/raw/`.

3. Open your agent in that folder and start the first skill:

   ```text
   /data-brief
   ```

   The command looks different in some agents. See [Start a skill](#start-a-skill).

## Workflow

A project starts with a brief, then goes through up to three stages: SQL, Python and dashboard.

<p align="center">
  <img src="assets/workflow.svg" alt="Workflow, from left to right: data-brief, optional excel-prep, then the SQL, Python and dashboard stages. Each stage starts with its own skill, then runs data-tickets, run-tickets, data-review and data-report." width="100%">
</p>

**The four stage skills are the same in every stage.** Type the stage name after the skill, such as `/data-tickets sql` or `/data-tickets python`.

**For a dashboard, add the tool too:** `excel`, `powerbi` or `tableau`, such as `/data-tickets dashboard powerbi`. Each tool has its own plan, tickets, folder and review, so one project can have more than one dashboard. If you leave the tool out and there is more than one, the skill asks you. Only `/data-report dashboard` takes no tool, because one final report covers all your dashboards.

- **You start every step.** No skill starts another. Each one sums up what it did, suggests the next one, and stops.
- **You approve the work before it runs.** Tickets are plain Markdown files. Edit or delete them before `/run-tickets`.
- **The review is independent.** Run `/data-review` in a new session, so that the agent does not check its own work with the same assumptions.
- **You can skip a stage you do not need.** The next skill asks whether you skipped it on purpose.

A full project, from start to end:

| Step | Run | You get |
|---|---|---|
| 1 | `/data-brief` | `brief.md` |
| 2 | `/excel-prep` (only for messy files) | `data/csv/` |
| 3 | `/sql-explore` | A list of data problems and what they affect |
| 4 | `/data-tickets sql`, `/run-tickets sql`, `/data-review sql`, `/data-report sql` | Clean data and the SQL report |
| 5 | `/python-gaps` | A plan for the open questions |
| 6 | `/data-tickets python`, `/run-tickets python`, `/data-review python`, `/data-report python` | Notebooks and the Python report |
| 7 | `/dashboard-plan excel` | A dashboard design |
| 8 | `/data-tickets dashboard excel`, `/run-tickets dashboard excel`, `/data-review dashboard excel`, `/data-report dashboard` | The dashboard and the final report |

## Skills

| Skill | What it does | Files it writes |
|---|---|---|
| [`data-brief`](skills/data-brief/SKILL.md) | Interviews you one question at a time on the domain, questions and KPIs | `brief.md` |
| [`excel-prep`](skills/excel-prep/SKILL.md) | Turns messy spreadsheets or CSVs into tidy CSVs (structure only) | `data/csv/*.csv` |
| [`sql-explore`](skills/sql-explore/SKILL.md) | Explores a database or CSVs and lists data problems, without cleaning anything | `sql/00-load.sql`, `sql/01-explore.sql`, `reports/sql-explore.md` |
| [`python-gaps`](skills/python-gaps/SKILL.md) | Plans the simplest Python methods for questions SQL did not answer | `reports/python-gaps.md` |
| [`dashboard-plan`](skills/dashboard-plan/SKILL.md) `[tool]` | Interviews you and designs a focused dashboard without building it | `reports/dashboard-plan-<tool>.md` |
| [`data-tickets`](skills/data-tickets/SKILL.md) `<stage> [tool]` | Splits a stage into small, ordered tickets | `tickets/<stage>/*.md` |
| [`run-tickets`](skills/run-tickets/SKILL.md) `<stage> [tool] [number]` | Runs the open tickets (or one ticket), checks the results and logs them | `sql/`, `notebooks/`, `dashboard/<tool>/`, `data/clean/`, ticket results |
| [`data-review`](skills/data-review/SKILL.md) `<stage> [tool]` | Recalculates the results without changing them, and opens `Fix` tickets for real problems | `reports/<stage>-review.md` (`dashboard-review-<tool>.md`), `tickets/<stage>/*.md` |
| [`data-report`](skills/data-report/SKILL.md) `<stage>` | Writes a report for the decision-maker and updates the brief | `reports/<stage>-report.md` (or `reports/final-report.md`), `brief.md` |

`<stage>` is `sql`, `python` or `dashboard`. The tool is `excel`, `powerbi` or `tableau`, and is only for dashboards. Parts in `[ ]` are optional.

## Installation

### With one command

Run this in your project folder. It uses the [skills](https://github.com/vercel-labs/skills) tool and needs Node.js 22.20 or later.

```sh
npx skills add YouseifUS/data-trail --skill '*' --agent <agent>
```

| Agent | `<agent>` |
|---|---|
| Claude Code | `claude-code` |
| Codex | `codex` |
| Cursor | `cursor` |
| Gemini CLI | `gemini-cli` |
| OpenCode | `opencode` |
| GitHub Copilot | `github-copilot` |
| Antigravity | `antigravity` |
| Antigravity CLI | `antigravity-cli` |

For other agents, see the [full list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

- **All your projects:** add `-g`.
- **One skill only:** use its name, such as `--skill data-brief`. The skills build on each other's files, so installing all nine is recommended.
- **Update later:** run `npx skills update`, or `npx skills update -g` if you installed with `-g`.

### By hand

Clone the repository and copy the nine folders into your agent's skills folder:

```sh
git clone https://github.com/YouseifUS/data-trail.git

# Claude Code
mkdir -p .claude/skills && cp -r data-trail/skills/* .claude/skills/

# Codex, Cursor, Gemini CLI, OpenCode and many others
mkdir -p .agents/skills && cp -r data-trail/skills/* .agents/skills/
```

To install for all your projects, use `~/.claude/skills/` or `~/.agents/skills/` instead. If your agent uses another folder, check its documentation.

### Requirements

- A coding agent that supports Agent Skills and can edit files and run terminal commands
- PostgreSQL or MySQL with its command line client, for the SQL stage
- Python 3, for the Python stage, Excel preparation and dashboard builds
- Excel, Tableau or Power BI Desktop (Windows only), to open the dashboard

**Database login:** set up `~/.pgpass` (PostgreSQL) or a MySQL login path before you run the SQL skills. The skills never ask for a password.

## Start a skill

This README writes commands as in Claude Code. Other agents may differ:

| Agent | Start a skill | With a stage and a ticket number |
|---|---|---|
| Claude Code | `/data-brief` | `/run-tickets sql 3` |
| Codex | `$data-brief` | `$run-tickets sql 3` |
| Any other agent | "Use the data-brief skill" | "Use the run-tickets skill for the sql stage, ticket 3" |

## Project layout

The skills read and write files in these places in your project folder:

```text
my-project/
├── brief.md          questions, KPI rules and assumptions
├── data/
│   ├── raw/          your original files, never changed
│   ├── csv/          tidy CSV files from /excel-prep
│   └── clean/        clean data for Python and the dashboard
├── sql/              load, explore, clean, answer and export scripts
├── notebooks/        one notebook per question
├── tickets/          the work, split by stage
├── reports/          plans, reviews and reports
└── dashboard/        one folder per tool
```

## Rules the skills follow

- **Original data never changes.** Files in `data/raw/` and raw database tables are never edited; cleaning happens in new views or files.
- **Ask and do not guess.** Ambiguous rules, missing data, and doubtful records are put to you rather than filled in silently.
- **Every number points to its code.** Tickets and reports cite the script, query, or notebook section that produced each figure.
- **No cause from a relation.** A statistical link is reported as a link, never as proof that one thing caused another.
- **No passwords or personal data.** Reports, tickets, code, and dashboards exclude passwords, names, emails, and phone numbers.
- **A wrong ticket is not followed.** If a ticket would change valid data or break a KPI rule, `/run-tickets` marks it `Blocked` and explains why. Tickets that do not depend on it continue.

## Contributing

Bug reports, ideas and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first, or [open an issue](https://github.com/YouseifUS/data-trail/issues).

## License

[MIT](LICENSE)
