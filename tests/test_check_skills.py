import check_skills
import pytest


def repository(root, *folders):
    links = []
    for folder in folders:
        path = root / "skills" / folder
        path.mkdir(parents=True)
        slug = folder.partition("-")[2]
        (path / "README.md").write_text("# Instructions\n")
        (path / "SKILL.md").write_text(
            f"---\nname: '{slug}'\ndescription: Sort the notes.\n---\nSort by date.\n"
        )
        links.append(f"[Read](skills/{folder}/)\n")
    (root / "README.md").write_text("".join(links))


FOLDER = "001-sort-notes"


@pytest.fixture
def skill(tmp_path):
    repository(tmp_path, FOLDER)
    return tmp_path / "skills" / FOLDER / "SKILL.md"


def assert_problem(root, *subjects):
    problems = check_skills.check(root)
    assert isinstance(problems, list) and problems
    for problem in problems:
        assert isinstance(problem, str)
        assert any(subject in problem for subject in subjects), problem


def test_c1_only_direct_directories_count(tmp_path):
    repository(tmp_path, "001-sort-2")
    (tmp_path / "skills/001-sort-2/examples").mkdir()
    (tmp_path / "skills/notes.txt").touch()
    assert check_skills.check(tmp_path) == []


@pytest.mark.parametrize(
    "folder",
    ["01-sort", "0001-sort", "abc-sort", "001sort", "001-", "001-Sort", "001-sort_it", "001-sort!"],
)
def test_c1_invalid_folder(tmp_path, folder):
    repository(tmp_path, folder)
    assert folder in " ".join(check_skills.check(tmp_path))


def test_c2_contiguous_numbers_in_any_creation_order(tmp_path):
    repository(tmp_path, "002-file", FOLDER)
    assert check_skills.check(tmp_path) == []


@pytest.mark.parametrize(
    "folders",
    [
        ("000-sort",),
        ("002-sort",),
        (FOLDER, "003-file"),
        (FOLDER, "001-file"),
    ],
)
def test_c2_wrong_start_gap_or_repeat(tmp_path, folders):
    repository(tmp_path, *folders)
    assert_problem(tmp_path, "skills", *folders)


def test_c3_both_documents_present(tmp_path, skill):
    assert check_skills.check(tmp_path) == []


@pytest.mark.parametrize("filename", ["SKILL.md", "README.md"])
def test_c3_missing_document(tmp_path, skill, filename):
    skill.with_name(filename).unlink()
    assert_problem(tmp_path, FOLDER, filename)


def test_c4_yaml_quoted_name_and_block_description(tmp_path, skill):
    skill.write_text(
        "---\ndescription: |\n  Sort: by date\n  Keep ties\nname: 'sort-notes'\n---\nGo\n"
    )
    assert check_skills.check(tmp_path) == []


@pytest.mark.parametrize(
    "header",
    [
        "name: sort-notes\ndescription: Sort\n",
        "intro\n---\nname: sort-notes\ndescription: Sort\n---\n",
        "---\nname: sort-notes\ndescription: Sort\n",
        "---\nname: sort-notes\ndescription: Sort\nother: [\n---\n",
        "---\ndescription: Sort\n---\n",
        "---\nname: sort-notes\n---\n",
        "---\n- sort-notes\n---\n",
    ],
)
def test_c4_invalid_front_matter(tmp_path, skill, header):
    skill.write_text(header + "Go\n")
    assert_problem(tmp_path, FOLDER, skill.name)


@pytest.mark.parametrize("length", [64, 65])
def test_c5_name_length(tmp_path, length):
    folder = "001-" + "a" * length
    repository(tmp_path, folder)
    if length == 64:
        assert check_skills.check(tmp_path) == []
    else:
        assert_problem(tmp_path, folder, "SKILL.md")


@pytest.mark.parametrize("name", ["file-notes", "Sort-notes", "sort_notes", "42"])
def test_c5_wrong_name(tmp_path, skill, name):
    skill.write_text(f"---\nname: {name}\ndescription: Sort\n---\nGo\n")
    assert_problem(tmp_path, FOLDER, skill.name)


@pytest.mark.parametrize("value", ["'0'", "x" * 1024])
def test_c6_valid_description(tmp_path, skill, value):
    skill.write_text(f"---\nname: sort-notes\ndescription: {value}\n---\nGo\n")
    assert check_skills.check(tmp_path) == []


@pytest.mark.parametrize("value", ["''", "null", "42", "true", "[sort]", "x" * 1025])
def test_c6_invalid_description(tmp_path, skill, value):
    skill.write_text(f"---\nname: sort-notes\ndescription: {value}\n---\nGo\n")
    assert_problem(tmp_path, FOLDER, skill.name)


def test_c7_all_folders_linked(tmp_path):
    repository(tmp_path, FOLDER, "002-file")
    assert check_skills.check(tmp_path) == []


@pytest.mark.parametrize("second", ["", "skills/002-file/", "[Read](skills/002-file/README.md)"])
def test_c7_unlinked_folder(tmp_path, second):
    repository(tmp_path, FOLDER, "002-file")
    (tmp_path / "README.md").write_text(f"[Read](skills/{FOLDER}/)\n{second}\n")
    assert_problem(tmp_path, "002-file", "README.md")


def test_c7_missing_index(tmp_path, skill):
    (tmp_path / "README.md").unlink()
    assert_problem(tmp_path, "README.md", FOLDER)


def test_c8_one_skill_suffices(tmp_path, skill):
    assert check_skills.check(tmp_path) == []


@pytest.mark.parametrize("state", ["absent", "empty", "file-only"])
def test_c8_no_skill(tmp_path, state):
    repository(tmp_path)
    directory = tmp_path / "skills"
    if state != "absent":
        directory.mkdir()
    if state == "file-only":
        (directory / FOLDER).touch()
    assert_problem(tmp_path, "skills")


def test_cli_defaults_to_current_directory(tmp_path, skill, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert check_skills.main([]) == 0


def test_cli_prints_each_problem_and_returns_one(tmp_path, capsys):
    repository(tmp_path, FOLDER, "002-file")
    (tmp_path / "skills" / FOLDER / "README.md").unlink()
    (tmp_path / "skills/002-file/SKILL.md").unlink()
    problems = check_skills.check(tmp_path)
    assert len(problems) == 2
    assert any(FOLDER in p or "README.md" in p for p in problems)
    assert any("002-file" in p or "SKILL.md" in p for p in problems)
    capsys.readouterr()
    assert check_skills.main([str(tmp_path)]) == 1
    output = capsys.readouterr()
    for problem in problems:
        assert problem in output.out + output.err
