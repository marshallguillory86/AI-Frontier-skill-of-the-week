import re
from html import unescape
from html.parser import HTMLParser
from urllib.parse import urljoin

import build_site
import pytest

FOLDERS = ("001-sort", "002-file")
DOCUMENTS = [
    ("README.md", "index.html", "Weekly notes"),
    ("CHANGELOG.md", "changelog.html", "Release history"),
    ("docs/spec.md", "spec.html", "Publishing rules"),
]


@pytest.fixture
def site(tmp_path):
    (tmp_path / "docs").mkdir()
    for source, _, heading in DOCUMENTS:
        (tmp_path / source).write_text(f"# {heading}\n")
    for folder in FOLDERS:
        path = tmp_path / "skills" / folder
        path.mkdir(parents=True)
        slug = folder[4:]
        (path / "README.md").write_text(f"# How to {slug}\n")
        (path / "SKILL.md").write_text(
            f"---\nname: {slug}\ndescription: Handle notes\n---\n"
            "Keep <tag> & <script>sample</script> intact.\n"
        )
        with (tmp_path / "README.md").open("a") as index:
            index.write(f"\n[Open {slug}](skills/{folder}/)\n")
    return tmp_path / "docs/html"


def snapshot(directory):
    return {
        path.relative_to(directory).as_posix(): path.read_bytes()
        for path in directory.rglob("*")
        if path.is_file()
    }


def test_s1_build_returns_all_pages_without_writing(tmp_path, site):
    before = snapshot(tmp_path)
    pages = build_site.build(tmp_path)
    assert isinstance(pages, dict)
    assert set(pages) == {page for _, page, _ in DOCUMENTS} | {
        f"skills/{folder}.html" for folder in FOLDERS
    }
    assert all(isinstance(value, str) for value in pages.values())
    assert not site.exists()
    assert snapshot(tmp_path) == before


def heading_end(html, heading):
    match = re.search(rf"<h1\b[^>]*>\s*{re.escape(heading)}\s*</h1>", html, re.IGNORECASE)
    assert match, heading
    return match.end()


@pytest.mark.parametrize("source,page,heading", DOCUMENTS)
def test_s1_renders_each_source_and_reflects_edits(tmp_path, site, source, page, heading):
    heading_end(build_site.build(tmp_path)[page], heading)
    (tmp_path / source).write_text("# Revised text\n")
    html = build_site.build(tmp_path)[page]
    heading_end(html, "Revised text")
    assert heading not in html


def test_s1_every_document_under_docs_gets_a_page_and_a_navigation_link(tmp_path, site):
    (tmp_path / "docs/product-intent.md").write_text("# Why we publish\n\n[Rules](spec.md)\n")
    (tmp_path / "docs/html").mkdir()
    (tmp_path / "docs/html/stray.md").write_text("# Generated\n")
    pages = build_site.build(tmp_path)
    heading_end(pages["product-intent.html"], "Why we publish")
    assert "stray.html" not in pages
    assert 'href="spec.html">Rules' in pages["product-intent.html"]
    assert 'href="product-intent.html">Product intent' in pages["index.html"]
    assert 'href="../product-intent.html">Product intent' in pages["skills/001-sort.html"]


@pytest.mark.parametrize("folder", FOLDERS)
def test_s2_rendered_readme_then_whole_escaped_source(tmp_path, site, folder):
    html = build_site.build(tmp_path)[f"skills/{folder}.html"]
    end = heading_end(html, f"How to {folder[4:]}")
    block = re.search(
        r"<pre\b[^>]*>\s*<code\b[^>]*>(.*?)</code>\s*</pre>", html[end:], re.DOTALL | re.IGNORECASE
    )
    assert block
    raw = block.group(1)
    assert "<" not in raw
    assert "&amp;" in raw
    assert unescape(raw) == (tmp_path / "skills" / folder / "SKILL.md").read_text()


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links = []
        self.tags = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag == "a" and "href" in dict(attrs):
            self.links.append(dict(attrs)["href"])


@pytest.mark.parametrize(
    "source,page,target,expected",
    [
        ("README.md", "index.html", "docs/spec.md", "spec.html"),
        ("docs/spec.md", "spec.html", "../CHANGELOG.md", "changelog.html"),
        ("skills/001-sort/README.md", "skills/001-sort.html", "../../README.md", "../index.html"),
        (
            "skills/001-sort/README.md",
            "skills/001-sort.html",
            "../002-file/README.md",
            "002-file.html",
        ),
        (
            "skills/001-sort/README.md",
            "skills/001-sort.html",
            "../../skills/002-file/",
            "002-file.html",
        ),
        ("CHANGELOG.md", "changelog.html", "skills/001-sort/", "skills/001-sort.html"),
    ],
)
def test_s3_rewrites_the_content_link_relative_to_output(
    tmp_path, site, source, page, target, expected
):
    before = Links(build_site.build(tmp_path)[page]).links
    with (tmp_path / source).open("a") as document:
        document.write(f"\n[More]({target})\n")
    after = Links(build_site.build(tmp_path)[page]).links
    assert target not in after
    assert after.count(expected) == before.count(expected) + 1


def test_s1_root_documents_get_pages_but_agent_files_do_not(tmp_path, site):
    (tmp_path / "CODE_OF_CONDUCT.md").write_text("# Be kind\n")
    (tmp_path / "AGENTS.md").write_text("# For agents\n")
    (tmp_path / "CLAUDE.md").write_text("# For one agent\n")
    pages = build_site.build(tmp_path)
    heading_end(pages["code-of-conduct.html"], "Be kind")
    assert 'href="code-of-conduct.html">Code of conduct' in pages["index.html"]
    assert "agents.html" not in pages
    assert "claude.html" not in pages


def test_s6_a_file_with_no_page_is_linked_on_github(tmp_path, site):
    (tmp_path / "LICENSE").write_text("Terms")
    with (tmp_path / "README.md").open("a") as document:
        document.write("\n[Terms](LICENSE) [Nowhere](gone.txt)\n")
    html = build_site.build(tmp_path)["index.html"]
    assert f'href="{build_site.REPOSITORY}/blob/main/LICENSE"' in html
    assert 'href="gone.txt"' in html


@pytest.mark.parametrize(
    "source,page,target,expected",
    [
        ("README.md", "index.html", "docs/cover.png", "../cover.png"),
        (
            "skills/001-sort/README.md",
            "skills/001-sort.html",
            "../../docs/cover.png",
            "../../cover.png",
        ),
        ("README.md", "index.html", "https://example.com/a.svg", "https://example.com/a.svg"),
    ],
)
def test_s7_an_image_is_found_from_its_page(tmp_path, site, source, page, target, expected):
    (tmp_path / "docs/cover.png").touch()
    with (tmp_path / source).open("a") as document:
        document.write(f"\n![Cover]({target})\n")
    assert f'src="{expected}"' in build_site.build(tmp_path)[page]


@pytest.mark.parametrize(
    "page",
    ["index.html", "changelog.html", "spec.html", "skills/001-sort.html", "skills/002-file.html"],
)
def test_s4_complete_script_free_page_with_shared_navigation(tmp_path, site, page):
    html = build_site.build(tmp_path)[page]
    parsed = Links(html)
    for tag in ("html", "head", "body"):
        assert tag in parsed.tags
        assert f"</{tag}>" in html.lower()
    assert re.search(r"<title\b[^>]*>\s*[^\s<].*?</title>", html, re.IGNORECASE | re.DOTALL)
    assert "script" not in parsed.tags
    targets = {urljoin("/site/" + page, href) for href in parsed.links}
    assert {"/site/" + name for _, name, _ in DOCUMENTS} <= targets


def test_s5_repeat_build_is_byte_identical_even_with_generated_files(tmp_path, site):
    first = {key: value.encode() for key, value in build_site.build(tmp_path).items()}
    assert first
    assert {key: value.encode() for key, value in build_site.build(tmp_path).items()} == first
    site.mkdir()
    (site / "obsolete.html").write_text("Old content")
    before = snapshot(site)
    second = {key: value.encode() for key, value in build_site.build(tmp_path).items()}
    assert second == first
    assert snapshot(site) == before


def test_cli_default_root_writes_pages_and_removes_only_stale_outputs(tmp_path, site, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sources = snapshot(tmp_path)
    expected = {key: value.encode() for key, value in build_site.build(tmp_path).items()}
    (site / "old").mkdir(parents=True)
    (site / "old/extra.txt").touch()
    (site / "extra.html").touch()
    (site / "index.html").write_text("Out of date")
    assert build_site.main([]) == 0
    assert snapshot(site) == expected
    for name, data in sources.items():
        assert (tmp_path / name).read_bytes() == data


def test_cli_check_clean_site_returns_zero(tmp_path, site, monkeypatch):
    assert build_site.main([str(tmp_path)]) == 0
    assert (site / "index.html").is_file()
    before = snapshot(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert build_site.main(["--check"]) == 0
    assert snapshot(tmp_path) == before


def test_cli_check_absent_site_reports_missing_pages_without_creating_it(tmp_path, site, capsys):
    assert build_site.main(["--check", str(tmp_path)]) == 1
    output = capsys.readouterr()
    for path in [
        "index.html",
        "changelog.html",
        "spec.html",
        "skills/001-sort.html",
        "skills/002-file.html",
    ]:
        assert path in output.out + output.err
    assert not site.exists()


@pytest.mark.parametrize(
    "changes",
    [
        ("changed",),
        ("missing",),
        ("extra",),
        ("changed", "missing", "extra"),
    ],
)
def test_cli_check_lists_differences_without_repair(tmp_path, site, capsys, changes):
    assert build_site.main([str(tmp_path)]) == 0
    if "changed" in changes:
        (site / "index.html").write_text("Stale")
    if "missing" in changes:
        (site / "skills/001-sort.html").unlink()
    if "extra" in changes:
        (site / "skills/unused.txt").touch()
    before = snapshot(tmp_path)
    capsys.readouterr()
    assert build_site.main([str(tmp_path), "--check"]) == 1
    output = capsys.readouterr()
    report = output.out + output.err
    for kind, path in [
        ("changed", "index.html"),
        ("missing", "skills/001-sort.html"),
        ("extra", "skills/unused.txt"),
    ]:
        assert (path in report) == (kind in changes)
    assert "changelog.html" not in report
    assert snapshot(tmp_path) == before
