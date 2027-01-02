---
name: data-brief
description: Start a data analysis project. Interviews you one question at a time about the domain, the problem and the datasets, then writes brief.md.
disable-model-invocation: true
---

# Data brief

Understand the project well enough that someone else could do the analysis, then write it down in `brief.md`. Every later skill starts from this file, so a gap here becomes a wrong answer later.

Run this skill only when the user asks for it by name.

Do no analysis and no cleaning here.

## Before you start

- If `brief.md` exists, read it. You are updating it: keep what is there and ask only about what is missing or changed.
- Look for data files in `data/raw/`, `data/csv/` and the project folder. If the originals are somewhere else, offer to **copy** them into `data/raw/`. Never move or edit them.
- If the data is in a database, ask for the database type and name and how the user logs in. Do not ask for a password.

## Steps

### 1. Look at the data first

Open the files and read the headers, a few rows, and the row counts. Find out yourself what the files can tell you: which columns exist, which period they cover, what one row seems to be. The user's time is for things the data cannot say.

Keep it to a quick look. Finding every data problem is the job of `sql-explore`.

### 2. Interview

Ask **one question per message**, then wait. Two questions at once get one good answer and one short one.

With each question, give your suggested answer and why you think so. Correcting a suggestion is easier than starting from nothing.

Each answer opens or closes other questions, so choose the next one from what you just learned. Cover these, in the order that makes sense:

- **Domain:** what the business does and how it makes money.
- **Problem:** what is going wrong or unknown, who needs the answer, and what they will do with it.
- **Business questions:** each one specific enough that you can imagine the table or chart that answers it. Turn "How are sales?" into "Which product categories had lower revenue in 2026 than in 2025?"
- **Datasets:** where each one comes from, what one row is, and which columns have unclear names or codes.
- **Terms and KPIs:** the exact rule for each one. "Revenue" can include or exclude tax, returns and cancelled orders, and each choice gives a different number.
- **Assumptions and scope:** the period, the exclusions, and what nobody should expect from this project.

If a question clearly needs data that is not there, say so now. Keep the question in the brief, because a question that cannot be answered is also a finding.

If the user does not know something, write it under "Still unknown". Do not fill the gap with a guess.

### 3. Confirm

When you have no open questions, show a short summary of what you understood and ask if it is right. Write the file only after the user agrees.

### 4. Write brief.md

Use [brief-template.md](brief-template.md). Number the questions Q1, Q2, and so on, each with the status `Open`, even if its data seems to be missing. Write what is missing under "Still unknown"; `sql-explore` decides the status after it has checked the data. Other files refer to these numbers, so never renumber or reuse one. New questions take the next number.

## Rules

- **Language:** write in the user's language. Keep file names, field labels and status words in English, because other skills search for them. The statuses are `Open`, `Answered`, `Needs Python` and `Data Missing`.
- **Private data:** never write passwords or personal data (names, emails, phone numbers) in the brief. Describe the column, not the people in it.

## Finish

1. Save `brief.md` in the project root.
2. Summarize in a few lines: the problem, how many questions, and anything still unknown.
3. Suggest the next skill and say why:
   - `/excel-prep` if the data is in Excel files, or in CSV files with a messy structure.
   - `/sql-explore` if the data is in clean CSV files or a database.
4. Stop. The user decides what to run next.
