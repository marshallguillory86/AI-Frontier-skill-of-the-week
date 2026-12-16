# AI Frontier: Skill of the Week

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/format-Agent%20Skills-blue)](docs/spec.md)
[![Coverage floor](https://img.shields.io/badge/coverage%20floor-92%25-brightgreen)](docs/decisions.md)

**See it:** [this repository as a site](https://marshallguillory86.github.io/AI-Frontier-skill-of-the-week/html/) · [the first skill, SCRUM](https://marshallguillory86.github.io/AI-Frontier-skill-of-the-week/html/skills/001-scrum.html)

![AI Frontier, Skill of the Week: someone asks "where are we?" and the agent answers with what is done, what is next, what is at risk and what needs them](docs/cover.png)

**One skill a week that makes an AI coding agent easier to work with.**

Each skill comes out of daily work: running several products at once with AI coding agents, and finding out which habits keep the work honest. A skill is a short set of instructions an agent loads when it needs them. It changes how the agent works, not what model it runs on.

## The skills

| # | Skill | Use it when | What you get |
| --- | --- | --- | --- |
| 001 | [SCRUM](skills/001-scrum/) | You start the day, or want to know where the work stands | Done, at risk, and a plan for today that waits for your answer before anything starts |

## Use one in Claude Code

Two commands install SCRUM for every project:

```bash
git clone https://github.com/marshallguillory86/AI-Frontier-skill-of-the-week.git
mkdir -p ~/.claude/skills && cp -R AI-Frontier-skill-of-the-week/skills/001-scrum ~/.claude/skills/scrum
```

Or do it by hand:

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

## Get in touch

- **A problem or an idea for a skill:** open an [issue](https://github.com/marshallguillory86/AI-Frontier-skill-of-the-week/issues/new/choose).
- **A change:** read [how to contribute](CONTRIBUTING.md) first.
- **Security:** use the [private report form](https://github.com/marshallguillory86/AI-Frontier-skill-of-the-week/security/advisories/new), as the [security policy](SECURITY.md) says. Never a public issue.

Everyone here follows the [code of conduct](CODE_OF_CONDUCT.md).

## Related projects

- [maintainability-agent](https://github.com/marshallguillory86/maintainability-agent): audits code and gives an AI agent a work order with a fixed scope.
- [secure-code-agent](https://github.com/marshallguillory86/secure-code-agent): the same idea for security.
- [parallel-sessions](https://github.com/marshallguillory86/parallel-sessions): runs several Claude Code sessions on one repository at once.

## Support this work

These skills are free to use. If one saves you time, you can [sponsor the work on GitHub](https://github.com/sponsors/marshallguillory86). Sponsorship is optional and unlocks nothing.

## License

[MIT](LICENSE). Built by [Marshall Guillory](https://github.com/marshallguillory86).
