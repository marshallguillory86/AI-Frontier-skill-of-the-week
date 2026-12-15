"""Render every document into one browsable site: the rules are S1 to S7 in docs/spec.md."""

from __future__ import annotations

import html
import posixpath
import re
import sys
import tomllib
from pathlib import Path

import markdown
from check_skills import FOLDER

SITE = Path("docs/html")
PROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"
REPOSITORY = tomllib.loads(PROJECT.read_text(encoding="utf-8"))["project"]["urls"]["Repository"]
FOR_AGENTS = {"AGENTS.md", "CLAUDE.md"}
FIXED = {"README.md": ("index.html", "Skills"), "CHANGELOG.md": ("changelog.html", "Changelog"),
         "docs/spec.md": ("spec.html", "Specification")}
Documents = dict[str, tuple[str, str]]
LINK = re.compile(r'(href|src)="([^"]*)"')
H1 = re.compile(r"<h1[^>]*>(.*?)</h1>", re.DOTALL)
STYLE = ("body{font:16px/1.6 system-ui,sans-serif;margin:0 auto;padding:1rem 2rem;max-width:none}"
         "nav a{margin-right:1rem}pre{overflow-x:auto;background:#f6f6f6;padding:1rem}"
         "table{display:block;overflow-x:auto}img{max-width:100%;height:auto}"
         "td,th{white-space:nowrap;padding:.2rem .6rem}"
         "@media (prefers-color-scheme:dark){body{background:#111;color:#eee}"
         "pre{background:#222}a{color:#8cf}}")


def skill_folders(root: Path) -> list[str]:
    skills = root / "skills"
    if not skills.is_dir():
        return []
    return sorted(p.name for p in skills.iterdir() if p.is_dir() and FOLDER.match(p.name))


def documents(root: Path) -> Documents:
    """Each document's page and navigation label: the fixed three, then docs/, then the root's."""
    found = [f"docs/{p.name}" for p in sorted((root / "docs").glob("*.md"))]
    found += [p.name for p in sorted(root.glob("*.md")) if p.name not in FOR_AGENTS]
    docs = dict(FIXED)
    for source in found:
        slug = Path(source).stem.lower().replace("_", "-")
        docs.setdefault(source, (f"{slug}.html", slug.replace("-", " ").capitalize()))
    return docs


def page_for(target: str, folders: list[str], docs: Documents) -> str | None:
    """The page a repository path is shown on, or None when it has none."""
    if target in docs:
        return docs[target][0]
    parts = target.rstrip("/").split("/")
    if len(parts) >= 2 and parts[0] == "skills" and parts[1] in folders:
        rest = parts[2:]
        if not rest or (len(rest) == 1 and rest[0].endswith(".md")):
            return f"skills/{parts[1]}.html"
    return None


def relink(root: Path, body: str, source: str, page: str, docs: Documents) -> str:
    """Point each link at its page, or at GitHub when it has none, and each image at its file."""
    folders, start = skill_folders(root), posixpath.dirname(page) or "."
    here = posixpath.dirname(source)

    def swap(match: re.Match) -> str:
        kind, href = match.groups()
        if not href or re.match(r"^[a-z][a-z0-9+.-]*:|^#|^/", href, re.IGNORECASE):
            return match.group(0)
        path, _, anchor = href.partition("#")
        resolved = posixpath.normpath(posixpath.join(here, path))
        target = page_for(resolved + ("/" if path.endswith("/") else ""), folders, docs)
        if target is not None:
            found = posixpath.relpath(target, start)
        elif not (root / resolved).exists():
            return match.group(0)
        elif kind == "src":
            found = posixpath.relpath(resolved, posixpath.join(SITE.as_posix(), start))
        else:
            found = f"{REPOSITORY}/blob/main/{resolved}"
        return f'{kind}="{found}{"#" + anchor if anchor else ""}"'

    return LINK.sub(swap, body)


def document(title: str, page: str, body: str, docs: Documents) -> str:
    up = "../" * page.count("/")
    links = " ".join(f'<a href="{up}{href}">{label}</a>' for href, label in docs.values())
    return ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            f"<title>{html.escape(title)}</title>\n<style>{STYLE}</style>\n</head>\n<body>\n"
            f"<nav>{links}</nav>\n<main>\n{body}\n</main>\n</body>\n</html>\n")


def title_of(body: str, fallback: str) -> str:
    found = H1.search(body)
    text = re.sub(r"<[^>]+>", "", found.group(1)).strip() if found else ""
    return html.unescape(text) or fallback


def render(text: str) -> str:
    return markdown.markdown(text, extensions=["tables", "fenced_code"])


def build(root: Path) -> dict[str, str]:
    """Every page of the site, keyed by its path under docs/html/; writes nothing."""
    root = Path(root)
    folders, docs = skill_folders(root), documents(root)
    pages = {}
    for source, (page, _) in docs.items():
        path = root / source
        if path.is_file():
            body = relink(root, render(path.read_text(encoding="utf-8")), source, page, docs)
            pages[page] = document(title_of(body, source), page, body, docs)
    for folder in folders:
        page, base = f"skills/{folder}.html", root / "skills" / folder
        readme, skill = base / "README.md", base / "SKILL.md"
        body = render(readme.read_text(encoding="utf-8")) if readme.is_file() else ""
        body = relink(root, body, f"skills/{folder}/README.md", page, docs)
        if skill.is_file():
            body += ("\n<h2>SKILL.md</h2>\n<pre><code>"
                     + html.escape(skill.read_text(encoding="utf-8"), quote=False)
                     + "</code></pre>")
        pages[page] = document(title_of(body, folder), page, body, docs)
    return pages


def existing(site: Path) -> dict[str, bytes]:
    if not site.is_dir():
        return {}
    return {p.relative_to(site).as_posix(): p.read_bytes() for p in site.rglob("*") if p.is_file()}


def differences(root: Path) -> list[str]:
    built = {k: v.encode("utf-8") for k, v in build(root).items()}
    have = existing(root / SITE)
    return ([f"changed: {p}" for p in sorted(built) if p in have and have[p] != built[p]]
            + [f"missing: {p}" for p in sorted(built) if p not in have]
            + [f"extra: {p}" for p in sorted(have) if p not in built])


def write(root: Path) -> None:
    site = root / SITE
    pages = build(root)
    for name in existing(site):
        if name not in pages:
            (site / name).unlink()
    for name, text in pages.items():
        (site / name).parent.mkdir(parents=True, exist_ok=True)
        (site / name).write_text(text, encoding="utf-8")
    for folder in sorted((p for p in site.rglob("*") if p.is_dir()), reverse=True):
        if not any(folder.iterdir()):
            folder.rmdir()


def main(argv: list[str]) -> int:
    words = [w for w in argv if w != "--check"]
    root = Path(words[0]) if words else Path.cwd()
    if "--check" in argv:
        found = differences(root)
        for line in found:
            print(line)
        return 1 if found else 0
    write(root)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv[1:]))
