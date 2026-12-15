"""Refuse a malformed skill: the rules are C1 to C8 in docs/spec.md."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

FOLDER = re.compile(r"^(\d{3})-([a-z0-9-]+)$")
NAME = re.compile(r"^[a-z0-9-]{1,64}$")
DESCRIPTION_LIMIT = 1024


def front_matter(text: str) -> tuple[dict | None, str | None]:
    """The SKILL.md header as a mapping, or None and why it cannot be read."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "does not begin with front matter between two --- lines"
    try:
        end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        return None, "has front matter that is never closed by a --- line"
    try:
        header = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError:
        return None, "has front matter that is not valid YAML"
    if not isinstance(header, dict):
        return None, "has front matter that is not a mapping of keys to values"
    return header, None


def skill_problems(folder: Path, slug: str) -> list[str]:
    """What is wrong with one skill folder (C3 to C6)."""
    where = f"skills/{folder.name}"
    problems = [f"{where}/{name} is missing" for name in ("SKILL.md", "README.md")
                if not (folder / name).is_file()]
    skill = folder / "SKILL.md"
    if not skill.is_file():
        return problems
    header, why = front_matter(skill.read_text(encoding="utf-8"))
    if header is None:
        return [*problems, f"{where}/SKILL.md {why}"]
    name, description = header.get("name"), header.get("description")
    if not isinstance(name, str) or not NAME.match(name):
        problems.append(f"{where}/SKILL.md needs a name of at most 64 lowercase letters, "
                        "digits and hyphens")
    elif name != slug:
        problems.append(f"{where}/SKILL.md is named {name!r}, not its folder's {slug!r}")
    if not isinstance(description, str) or not description.strip():
        problems.append(f"{where}/SKILL.md needs a description that is non-empty text")
    elif len(description) > DESCRIPTION_LIMIT:
        problems.append(f"{where}/SKILL.md has a description over {DESCRIPTION_LIMIT} characters")
    return problems


def check(root: Path) -> list[str]:
    """Every problem in the repository at ROOT, one plain sentence each."""
    root = Path(root)
    skills = root / "skills"
    if not skills.is_dir():
        return ["skills/ is missing"]
    folders = sorted(p for p in skills.iterdir() if p.is_dir())
    if not folders:
        return ["skills/ holds no skill"]
    problems, numbered = [], []
    for folder in folders:
        match = FOLDER.match(folder.name)
        if not match:
            problems.append(f"skills/{folder.name} is not named NNN-slug "
                            "(three digits, a hyphen, lowercase letters, digits and hyphens)")
            continue
        numbered.append((int(match.group(1)), folder.name))
        problems += skill_problems(folder, match.group(2))
    numbers = sorted(n for n, _ in numbered)
    if numbered and numbers != list(range(1, len(numbers) + 1)):
        names = ", ".join(f"skills/{name}" for _, name in sorted(numbered))
        problems.append(f"skills/ must be numbered from 001 with no gap or repeat: {names}")
    index = root / "README.md"
    if not index.is_file():
        return [*problems, "README.md is missing, so no skill is linked: "
                + ", ".join(f"skills/{name}" for _, name in numbered)]
    text = index.read_text(encoding="utf-8")
    problems += [f"README.md does not link skills/{name}/" for _, name in numbered
                 if f"](skills/{name}/)" not in text]
    return problems


def main(argv: list[str]) -> int:
    problems = check(Path(argv[0]) if argv else Path.cwd())
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv[1:]))
