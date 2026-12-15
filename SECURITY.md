# Security policy

Only the latest version on `main` receives fixes.

## Report a vulnerability

Do not open a public issue. Use GitHub's [private report form](https://github.com/marshallguillory86/AI-Frontier-skill-of-the-week/security/advisories/new), and include:

- what is wrong, and which skill or tool it is in
- how to reproduce it
- what someone could do with it

## Before you install any skill

A skill is a set of instructions your agent will follow with the permissions you give it. Read its `SKILL.md` first, here and anywhere else. The skills in this repository are plain text: they contain no scripts and download nothing.

The tools in `tools/` run only when you work on this repository. They read its files, write only under `docs/html/` and use no network.
