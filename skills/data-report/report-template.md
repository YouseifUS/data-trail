# <Stage> report: <project name>

- **For:** <decision-maker named in brief.md>
- **Date:** <date>
- **Stage:** <sql or python>
- **Review:** `reports/<stage>-review.md` (<verdict>)

## Main answer

<Three to five sentences giving the core outcome for the decision-maker, in plain words. Order by importance to the decision.>

## Findings by question

Order questions by importance to the decision. Repeat the block below for each question answered in this stage.

### Q<n>. <Question as written in brief.md>

- **Finding:** <clear answer in plain words, with key numbers>
- **What it means:** <practical meaning for the decision, without claiming causes from relations>
- **Recommendation:** <action that follows from the finding; mark clearly if it is a suggestion to test>

<Optional short table, only where it helps the reader.>

*Source: `<file>`, <chapter or section>.*

## Cleaning decisions and limits

State what affects how these numbers should be read:

- **Cleaning decisions:** <each decision that changed the numbers, and by how much>
- **Small groups and effect sizes:** <where counts are small, rankings are uncertain, or effects are modest>
- **Open problems:** <unresolved items from the review or blocked tickets, and what they affect>

## Unanswered questions

Required so `/python-gaps` and the decision-maker know what remains. Write "None" if every question is answered.

| No. | Question | Status | Reason and what is needed |
|---|---|---|---|
| Q<n> | <question> | <Open, Needs Python or Data Missing> | <why it is not answered yet and what is needed to answer it> |
