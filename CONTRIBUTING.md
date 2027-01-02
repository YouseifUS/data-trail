# Contributing to Data Trail

Thank you for helping. Problem reports, ideas and pull requests are all welcome.

## Report a problem

[Open an issue](https://github.com/YouseifUS/data-trail/issues) and include:

- your agent and its version
- the skill you ran, and the stage if it has one
- what happened, and what you expected

Never include passwords, private data or personal data. If an example helps, use invented data.

## Propose a change

1. For a large change or a new skill, open an issue first.
2. Fork the repository and create a branch.
3. Keep each pull request to one topic, and say which agent you tested it in.

## How the repository is organised

Each skill is a folder in `skills/` with a `SKILL.md` file. Its templates and guides sit next to it. `agents/openai.yaml` stops Codex from starting the skill by itself.

## Try your copy

From a separate test project:

```sh
npx skills add /path/to/data-trail --skill '*' --agent <agent>
```

## Rules for skill changes

- **Names match.** The folder name and `name` in `SKILL.md` are the same.
- **Instructions work in any agent.** Do not use variables such as `$ARGUMENTS`, or tool names that only one agent has.
- **The user starts every skill.** Keep `disable-model-invocation: true`, `agents/openai.yaml` and the sentence "Run this skill only when the user asks for it by name."
- **Shared words stay the same.** Skills find each other's work by file names, field labels and status words. Search all skills before you change one.
- **The ticket template has two copies.** Keep `skills/data-tickets/ticket-template.md` and `skills/data-review/ticket-template.md` identical.
- **The [README rules](README.md#rules-the-skills-follow) stay true.** For example, original data never changes, and every number points to its code.

By contributing, you agree that your work is shared under the [MIT License](LICENSE).
