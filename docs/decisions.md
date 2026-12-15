# Decisions

Version 0.2.0

## ADR-001: the checks run locally (2026-12-15)

**Decision.** `make gate` runs in a pre-commit hook. There is no hosted CI workflow.

**Why.** The whole gate takes seconds on a laptop, and one command cannot disagree with itself.

**Cost.** A contributor who skips the hook is not stopped by the server, so a pull request needs the gate run before it is merged.

## ADR-002: the rendered site is committed (2026-12-15)

**Decision.** `docs/html/` is generated and committed with its sources. The gate refuses a commit where they differ.

**Why.** A reader can open the site from a clone with nothing installed.

**Cost.** Each document change also changes a generated file.

## ADR-003: skills are numbered folders (2026-12-15)

**Decision.** A skill lives in `skills/NNN-slug/`, numbered from 001 with no gap. The skill's name is the slug, without the number.

**Why.** The number gives the weekly order, and the name stays short when the skill is installed.

**Cost.** The folder must be renamed to the slug when it is installed.

## ADR-004: the licence is MIT (2026-12-15)

**Decision.** Everything here is under the MIT licence.

**Why.** A skill is meant to be copied into other people's projects, and MIT lets them do that with one condition: keep the notice.

**Cost.** Others may sell or change the skills without giving anything back.
