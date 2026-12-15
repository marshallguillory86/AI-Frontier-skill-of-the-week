# AI Frontier: Skill of the Week

One Agent Skill a week, for people who build software with AI coding agents.

Each skill here comes out of daily work: running several products at once with Claude Code and other agents, and finding out which habits keep the work honest. A skill is a short set of instructions an agent loads when it needs them. It changes how the agent works, not what model it runs on.

## The skills

| # | Skill | What it does |
| --- | --- | --- |
| 001 | [SCRUM](skills/001-scrum/) | Answers "where are we?" in under a minute: done, next, at risk, and what needs you. |

## How to use a skill

Each folder holds the skill itself (`SKILL.md`) and a page that explains it (`README.md`), with install steps for Claude Code and Claude.ai.

**Claude Code:** copy the skill's folder to `~/.claude/skills/<name>/`, or to `.claude/skills/<name>/` inside one repository.

**Claude.ai:** zip the skill's folder and upload it under Settings → Capabilities → Skills.

## How the repository keeps itself honest

A checker refuses a skill with a malformed header, a missing page or a gap in the numbering, and every document is rendered into a browsable site under `docs/html/`. The rules are in the [specification](docs/spec.md), the reasons are in the [product intent](docs/product-intent.md), [architecture](docs/architecture.md) and [decisions](docs/decisions.md), and every release is in the [changelog](CHANGELOG.md).
