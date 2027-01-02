---
name: dashboard-plan
description: Plan a dashboard in Excel, Power BI or Tableau from the verified reports and clean data. Interviews you one question at a time and writes reports/dashboard-plan-<tool>.md without building the file.
argument-hint: "[excel | powerbi | tableau]"
disable-model-invocation: true
---

# Dashboard plan

Design a clear, focused dashboard that supports the decision in `brief.md`, then write the plan in `reports/dashboard-plan-<tool>.md`, where `<tool>` is `excel`, `powerbi` or `tableau`. Each tool has its own plan, so planning a second dashboard does not change the first. Output only that file: no workbook, no project files, and no scripts.

Run this skill only when the user asks for it by name.

The user can name the tool when they start this skill: `excel`, `powerbi` or `tableau`. If they did, do not ask about the tool again.

## Before you start

1. Read `brief.md`, `reports/sql-report.md`, and `reports/python-report.md` if the Python stage was done.
2. Read the headers and row counts of every CSV in `data/clean/` so the plan uses real table and column names.
3. If a needed file is missing, ask the user whether that stage was skipped on purpose or if they want to run its skill first.
4. Once the tool is known, if `reports/dashboard-plan-<tool>.md` already exists, update it and keep the user's edits.

## Steps

### 1. Interview

Ask **one question per message**, with a suggested answer and the reason for it, then wait. Skip anything `brief.md` already answers, and confirm it instead. Cover:

- **Audience:** who will open the dashboard.
- **Decision and cadence:** which decision it supports and how often they will use it.
- **First view:** what they must see first when they open the file.
- **Tool:** Excel (`.xlsx`), Power BI (`.pbip`) or Tableau (`.twb` or `.twbx`).
- **Environment:** where it will be opened, only if relevant (for example, Power BI Desktop runs on Windows only).

When no open questions remain, show a short summary of the plan and wait for the user to confirm before writing.

### 2. Design the dashboard

Keep the dashboard small: **one main message per page**, and as few visuals as answer the questions. Every visual must answer a question from `brief.md` or be left out.

Define every part clearly so `/data-tickets dashboard` can turn it into build tickets without guessing:

- **KPIs:** exact rule, source column, and the value it must show today, taken from the reports with its source.
- **Data model:** each table from `data/clean/`, what one row represents, keys, one-to-many directions, and a date table if months are compared.
- **Pages and visuals:** the purpose of each page, one visual per answered question with why that type fits, and the filters with which visuals they affect.
- **Chart rules:** bars for comparing categories (sorted by value, axes starting at zero), lines for time, no pie chart with many slices, the same colour for the same thing on every page, colour never as the only signal, and titles that state the finding or the question.
- **Visible notes:** limits from the reports (such as missing days or major outliers) that must sit right next to the affected number.
- **Unanswered questions:** only answered questions get a number. List unanswered questions as not shown.
- **Output folder:** each tool gets its own folder, so one project can hold more than one dashboard: `dashboard/excel/`, `dashboard/powerbi/` or `dashboard/tableau/`. The dashboard file, the script that creates it and its `README.md` all go inside that folder, not directly in `dashboard/`. State the folder in the plan.
- **Tool limits:** state what cannot be created with code in the chosen tool and becomes a manual step, and what only the user can check by opening the file.

### 3. Write `reports/dashboard-plan-<tool>.md`

Use [plan-template.md](plan-template.md). Take every expected KPI value and limit directly from the verified reports.

## Rules

- **Plan only.** Output only `reports/dashboard-plan-<tool>.md`. Do not build the dashboard or write code.
- **Original data stays unchanged.** Never edit `data/raw/`, `data/csv/`, `data/clean/` or `brief.md`.
- **No passwords or personal data.** Never include passwords, names, emails, phone numbers or street addresses in the dashboard or the plan, because dashboard files are often shared with their data inside.
- **No false causes.** Never claim a cause from a relation in titles, labels or notes.
- **Ask, do not guess.** Put unresolved choices under "Decisions for you".
- **Language:** write in the user's language. Keep file names, field labels and status words (`Open`, `Answered`, `Needs Python`, `Data Missing`) in English, because other skills search for them.

## Finish

1. Save `reports/dashboard-plan-<tool>.md`.
2. Give a short summary: the chosen tool, the pages and KPIs, the manual steps, and any unanswered questions left out.
3. Suggest `/data-tickets dashboard <tool>` with the chosen tool, and say why: to turn the plan into small, ordered build tickets.
4. Stop. The user decides what to run next.
