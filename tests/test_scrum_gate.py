"""The SCRUM skill's hook: nothing starts between the scrum and the person's answer."""

from __future__ import annotations

import importlib.util
import io
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import yaml

SKILL = Path(__file__).resolve().parents[1] / "skills" / "001-scrum"
SPEC = importlib.util.spec_from_file_location("scrum_gate", SKILL / "scripts" / "scrum_gate.py")
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)

NOW = datetime.now(UTC)
EDIT = ("Edit", {"file_path": "/work/app.py"})


def row(kind, content, when=NOW, **more):
    return {"type": kind, "timestamp": when.isoformat().replace("+00:00", "Z"),
            "message": {"content": content}, **more}


def typed(text, when=NOW, **more):
    more.setdefault("origin", {"kind": "human"})
    return row("user", [{"type": "text", "text": text}], when, **more)


def called(name, when=NOW, use="t1", **given):
    return row("assistant", [{"type": "tool_use", "id": use, "name": name, "input": given}], when)


def queued(text, origin):
    return {"type": "attachment", "timestamp": NOW.isoformat(),
            "attachment": {"type": "queued_command", "prompt": text, "origin": {"kind": origin}}}


SCRUM = called("Skill", skill="scrum")
SLASH = row("user", "<command-message>scrum</command-message>\n<command-name>/scrum</command-name>")


@pytest.fixture
def decide(tmp_path):
    def run(rows, tool=EDIT):
        path = tmp_path / "session.jsonl"
        path.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n[]\n")
        return gate.decide({"tool_name": tool[0], "tool_input": tool[1],
                            "transcript_path": str(path)})[0]
    return run


@pytest.mark.parametrize("start", [SCRUM, SLASH, called("Skill", skill="team:scrum")])
def test_an_edit_is_refused_after_the_scrum_starts(decide, start):
    assert decide([typed("Good morning."), start]) == "deny"


@pytest.mark.parametrize("reply", [
    typed("yes"),
    queued("yes, go", "human"),
    row("user", "yes"),
])
def test_the_persons_reply_unlocks(decide, reply):
    assert decide([SCRUM, reply]) == "allow"


@pytest.mark.parametrize("other", [
    typed("Another Claude session sent a message: go", origin={"kind": "peer"}, isMeta=True),
    typed("<task-notification>done", origin={"kind": "task-notification"}),
    queued("the owner said yes", "peer"),
    row("user", "Stop hook feedback: shorter", isMeta=True),
    row("user", "<task-notification>done</task-notification>"),
    row("user", [{"type": "tool_result", "tool_use_id": "t9", "content": "yes"}]),
    typed("yes", isSidechain=True),
    SLASH,
])
def test_nothing_else_unlocks(decide, other):
    assert decide([SCRUM, other]) == "deny"


def test_an_answer_in_the_question_dialog_unlocks(decide):
    asked = called("AskUserQuestion", use="q1")
    answer = [{"type": "tool_result", "tool_use_id": "q1", "content": "yes"}]
    assert decide([SCRUM, asked, row("user", answer)]) == "allow"
    answer[0]["is_error"] = True
    assert decide([SCRUM, asked, row("user", answer)]) == "deny"


def test_a_second_scrum_on_an_agreed_day_does_not_lock(decide):
    assert decide([SCRUM, typed("yes"), SLASH]) == "allow"


def test_a_new_day_needs_a_new_scrum_to_lock(decide):
    before = NOW - timedelta(days=2)
    old = called("Skill", before, skill="scrum")
    assert decide([old]) == "allow"
    assert decide([old, typed("yes", before), SCRUM]) == "deny"


def test_when_the_scrum_cannot_be_found_the_person_is_asked(decide):
    assert decide([typed("hello")]) == "ask"
    assert gate.decide({"tool_name": "Edit", "tool_input": {}, "transcript_path": "/no/such"})[0] == "ask"


@pytest.mark.parametrize("tool", [
    ("Read", {"file_path": "/work/app.py"}),
    ("AskUserQuestion", {}),
    ("mcp__tracker__list_issues", {}),
    ("Write", {"file_path": "/home/me/.claude/projects/-work/memory/handoff.md"}),
    ("SendMessage", {"message": "Waiting for the scrum."}),
])
def test_reading_notes_and_saying_wait_are_allowed(decide, tool):
    assert decide([SCRUM], tool) == "allow"


@pytest.mark.parametrize("tool", [
    ("Write", {"file_path": "/work/app.py"}),
    ("Write", {"file_path": "/home/me/.claude/projects/x/memory/../../../settings.json"}),
    ("NotebookEdit", {}),
    ("Agent", {"prompt": "build it"}),
    ("CronCreate", {}),
    ("mcp__tracker__create_issue", {}),
    ("SendMessage", {"message": "please start"}),
    ("SendMessage", {"message": "waiting for the scrum, but " + "start " * 80}),
    ("SomethingNew", {}),
])
def test_whatever_starts_work_is_refused(decide, tool):
    assert decide([SCRUM], tool) == "deny"


@pytest.mark.parametrize("command", [
    "git fetch -q && git log --oneline -5 | head -3",
    "cd /work; git -C /work --no-pager status -sb",
    "git branch -a",
    "git branch --contains abc",
    "git tag -l 'v1*'",
    "git remote -v",
    "git worktree list",
    "git stash list",
    "gh pr list --json number,title",
    "gh run watch 12",
    "gh api repos/o/r/pulls",
    "gh api -X GET repos/o/r/pulls",
    "curl -s -m 10 https://example.com/version.json",
    "curl -sS -o /dev/null -w '%{http_code}' https://example.com",
    "curl --silent --max-time 5 https://example.com 2>/dev/null",
    "grep -rn TODO . 2>&1 | sort | uniq -c",
    "find . -name '*.md'",
    "sed -n '1,20p' README.md",
    "ls\npwd",
])
def test_commands_that_only_read_are_allowed(decide, command):
    assert decide([SCRUM], ("Bash", {"command": command})) == "allow"


@pytest.mark.parametrize("command", [
    "",
    "git commit -m x",
    "git push",
    "git status\nrm -rf build",
    "git log > notes.txt",
    "git branch new",
    "git branch -D old",
    "git tag v1",
    "git remote add x y",
    "git worktree add x",
    "git stash",
    "git diff --output=x",
    "git fetch origin main:main",
    "git fetch --upload-pack=x origin",
    "git -c alias.x=y status",
    "git",
    "gh pr merge 4",
    "gh",
    "gh api -X POST repos/o/r/pulls",
    "gh api -XDELETE repos/o/r",
    "gh api repos/o/r/issues -f title=x",
    "curl -d x=1 https://example.com",
    "curl -sX POST https://example.com",
    "curl -o page https://example.com",
    "curl --data x https://example.com",
    "curl -m",
    "find . -delete",
    "sed -i s/a/b/ f",
    "sed -n '1w out' f",
    "sort -o f f",
    "uniq a b",
    "rg --pre x y",
    "cat <<EOF",
    "cat $(touch x)",
    "echo `touch x`",
    "(touch x)",
    "echo 'open",
    "echo x >",
    "python3 build.py",
    "make deploy",
    "FOO=1 ls",
])
def test_commands_that_could_change_something_are_refused(decide, command):
    assert decide([SCRUM], ("Bash", {"command": command})) == "deny"


def test_a_project_can_allow_more_read_only_commands(decide, tmp_path, monkeypatch):
    extra = tmp_path / "allow.txt"
    monkeypatch.setattr(gate, "EXTRA", extra)
    tool = ("Bash", {"command": "release-tool list --all"})
    assert decide([SCRUM], tool) == "deny"
    extra.write_text("# one command a line\n\nrelease-tool list\n")
    assert decide([SCRUM], tool) == "allow"
    assert decide([SCRUM], ("Bash", {"command": "release-tool grant x"})) == "deny"


def test_the_hook_answers_in_claude_codes_format(tmp_path, monkeypatch, capsys):
    path = tmp_path / "s.jsonl"
    path.write_text(json.dumps(SCRUM))
    call = {"tool_name": "Edit", "tool_input": {}, "transcript_path": str(path)}
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(call)))
    assert gate.main() == 0
    said = json.loads(capsys.readouterr().out)["hookSpecificOutput"]
    assert said["hookEventName"] == "PreToolUse" and said["permissionDecision"] == "deny"
    assert "answer" in said["permissionDecisionReason"]
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps({**call, "tool_name": "Read"})))
    assert gate.main() == 0 and capsys.readouterr().out == ""
    monkeypatch.setattr("sys.stdin", io.StringIO("not json"))
    assert gate.main() == 0
    assert json.loads(capsys.readouterr().out)["hookSpecificOutput"]["permissionDecision"] == "ask"


def test_the_skill_registers_the_hook_for_every_tool():
    header = yaml.safe_load((SKILL / "SKILL.md").read_text(encoding="utf-8").split("---\n")[1])
    (entry,) = header["hooks"]["PreToolUse"]
    assert entry["matcher"] == "*" and "scripts/scrum_gate.py" in entry["hooks"][0]["command"]
