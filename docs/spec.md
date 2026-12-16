# Specification

Version 0.4.0

The repository publishes one Agent Skill a week. Two small tools keep it honest: a
checker that refuses a malformed skill, and a site builder that renders every
document into one browsable HTML site under `docs/html/`.

## Layout

```
skills/NNN-slug/SKILL.md    the skill: YAML front matter, then instructions
skills/NNN-slug/README.md   what it does, when to use it, how to install it
skills/NNN-slug/scripts/    optional: code the skill runs, tested under tests/
README.md                   the index: links every skill folder
CHANGELOG.md                one entry per release
docs/spec.md                this file
docs/*.md                   product intent, architecture and decisions
docs/html/                  generated; never edited by hand
```

## The checker: `tools/check_skills.py`

`check(root: Path) -> list[str]` returns one plain sentence per problem, empty
when the repository is sound. Run as `python tools/check_skills.py [ROOT]`, it
prints each problem and exits 1, or exits 0 when there are none. ROOT defaults
to the current directory.

- C1. Every directory directly under `skills/` is named `NNN-slug`: three
  digits, a hyphen, then a slug of lowercase letters, digits and hyphens.
- C2. The numbers start at 001 and run with no gap and no repeat.
- C3. Each skill folder holds `SKILL.md` and `README.md`.
- C4. `SKILL.md` begins with front matter between two `---` lines, parsed as
  YAML, with a `name` and a `description`.
- C5. `name` equals the folder's slug and is at most 64 characters of
  lowercase letters, digits and hyphens.
- C6. `description` is a non-empty string of at most 1024 characters.
- C7. The root `README.md` links each skill folder as `skills/NNN-slug/`.
- C8. A missing `skills/` directory is a problem, and so is one with no skill.

## The site builder: `tools/build_site.py`

`build(root: Path) -> dict[str, str]` returns every page of the site, keyed by
its path under `docs/html/`, without writing anything.

- S1. `index.html` renders `README.md`; `changelog.html` renders
  `CHANGELOG.md`; `spec.html` renders `docs/spec.md`. Any other `docs/NAME.md`
  becomes `NAME.html`, and so does any other document at the root, in lowercase
  with hyphens. `AGENTS.md` and `CLAUDE.md` are for agents and get no page.
- S2. Each skill gets `skills/NNN-slug.html`: its `README.md` rendered, then
  its `SKILL.md` shown whole, HTML-escaped, inside `<pre><code>`.
- S3. A link to a `.md` file in the repository becomes a link to its page; a
  link to a skill folder `skills/NNN-slug/` becomes `skills/NNN-slug.html`,
  relative to the page it is on.
- S4. Every page is a complete HTML document with a `<title>`, the same
  navigation to the index, the changelog, the specification and every other
  document, and no script.
- S5. Building twice gives the same bytes.
- S6. A link to a repository file with no page goes to that file on GitHub. A
  link to a file that does not exist is left as it is.
- S7. An image in the repository is shown from its own file, relative to the
  page it is on.

Run as `python tools/build_site.py [ROOT]` it writes the pages and removes any
other file under `docs/html/`. With `--check` it writes nothing, prints the
paths that differ, and exits 1 when the committed site is not what the sources
build.

## The SCRUM hook: `skills/001-scrum/scripts/scrum_gate.py`

Claude Code runs it before every tool call once the skill is used in a session.

- H1. From the day's first scrum until the person answers its plan, a call that is not
  known to read only is refused, with the reason.
- H2. An answer is what the person typed after the agent asked about the plan,
  or their answer in a question dialog that asked about it.
  Another session's message, a background task's notice, another hook's text,
  an interruption, a compaction summary and the scrum command itself are not.
  Midnight is not an answer either.
- H3. A shell command is allowed only when every step of it is on the read-only
  list or in `allow.txt`. Whatever the hook cannot parse is refused.
- H4. The session's own notes may be written, and another session may be told
  "waiting for the scrum".
- H5. After a reply, nothing more is refused that day. A scrum on a new day
  waits again.
- H6. When no scrum can be found in the transcript, the person is asked.
- H7. When the hook's file cannot be found, nothing is blocked and the person
  is told.

## The gate: `make gate`

Lint (ruff), the tests with branch coverage of `tools/` and `skills/` at 92% or more, the
checker, and the site check. The pre-commit hook runs it.
