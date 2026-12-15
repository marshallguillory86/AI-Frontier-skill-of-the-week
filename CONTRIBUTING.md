# Contributing

Corrections, bug reports and skill ideas are welcome.

## Report a problem or suggest a skill

Open an [issue](https://github.com/marshallguillory86/AI-Frontier-skill-of-the-week/issues/new/choose). For a problem, say which agent you used and what it answered. For an idea, describe the job that keeps repeating. Leave out customer names and other private details.

## Change something

Set up once per clone:

```bash
make gate                      # also installs the tools into .venv
.venv/bin/pre-commit install
```

Before you open a pull request:

1. Write the failing test first when you change a tool in `tools/`.
2. Run `make site` after changing any document, and commit `docs/html/` with it.
3. Run `make gate`. It runs lint, the tests with a 92% coverage floor, the skill check and the site check.

There is no hosted check, so say in the pull request that the gate passed.

## A skill that fits

- It does one job that kept repeating in real work.
- It works on its own once its folder is copied.
- It is your own work, and you agree to share it under the [MIT licence](LICENSE).

The exact rules for a skill's files are in the [specification](docs/spec.md).
