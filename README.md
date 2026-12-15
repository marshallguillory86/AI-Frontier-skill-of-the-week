# AI Frontier: Skill of the Week

**One skill a week that makes an AI coding agent easier to work with.**

Each skill comes out of daily work: running several products at once with AI coding agents, and finding out which habits keep the work honest. A skill is a short set of instructions an agent loads when it needs them. It changes how the agent works, not what model it runs on.

## The skills

| # | Skill | Use it when | What you get |
| --- | --- | --- | --- |
| 001 | [SCRUM](skills/001-scrum/) | You want to know where the work stands | An answer you can read in a minute: done, next, at risk, and what needs you |

## Use one in Claude Code

1. Open the skill's folder and read its page. It shows what the answer looks like.
2. Copy the folder to `~/.claude/skills/`, and rename it without the number. For example, `001-scrum` becomes `scrum`. To use it in one project only, copy it to that project's `.claude/skills/` instead.
3. Type its name, such as `/scrum`, or ask in your own words: "where are we?"

For Claude.ai and other agents, see the install steps on each skill's page.

## What every skill here has

- **A real job.** It came from work that kept repeating, not from a list of ideas.
- **A page in plain words:** what it does, when to use it and how to install it.
- **Checks.** A malformed skill, a missing page or a gap in the numbering is refused before it is committed.

## How it is built

The [specification](docs/spec.md) says what the tools must do. The reasons are in the [product intent](docs/product-intent.md), the [architecture](docs/architecture.md) and the [decisions](docs/decisions.md). Every release is in the [changelog](CHANGELOG.md), and every document is also rendered as a page under `docs/html/`.

Built by [Marshall Guillory](https://github.com/marshallguillory86).
