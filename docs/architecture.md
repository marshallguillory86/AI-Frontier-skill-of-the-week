# Architecture

Version 0.1.0

The repository is text plus two small Python tools. There is no server, database or deployment.

```
skills/NNN-slug/   the product: SKILL.md and README.md
      |
      +--> tools/check_skills.py   refuses a malformed skill
      |
      +--> tools/build_site.py     renders the documents
                  |
                  v
             docs/html/            the committed site
```

## Parts

- **Skills** are the source. Nothing in a skill depends on the tools, so a folder can be copied out and used alone.
- **The checker** reads the skills and the root `README.md`, and writes nothing.
- **The site builder** reads the documents and writes only under `docs/html/`. It takes the rule for a skill folder's name from the checker, so the two cannot disagree.
- **The gate**, `make gate`, runs lint, tests, the checker and the site check. The pre-commit hook runs the same command.

What each tool must do is in the [specification](spec.md). Why it is built this way is in the [decisions](decisions.md).
