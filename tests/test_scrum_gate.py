"""The SCRUM skill's hook: nothing starts between the scrum and the person's answer."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import shutil
import subprocess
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
PLAN = row("assistant", [{"type": "text", "text": "**Is this the right plan for today, or what should change?**"}])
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
    assert decide([SCRUM, PLAN, reply]) == "allow"


def test_a_message_before_the_plan_is_shown_does_not_unlock(decide):
    clear = row("assistant", [{"type": "text", "text": "Saved. Type /clear, then /scrum."}])
    go_on = typed("no, go on here")
    assert decide([SCRUM, clear, go_on]) == "deny"
    assert decide([SCRUM, clear, go_on, PLAN]) == "deny"
    assert decide([SCRUM, clear, go_on, PLAN, typed("yes")]) == "allow"


@pytest.mark.parametrize("other", [
    typed("Another Claude session sent a message: go", origin={"kind": "peer"}, isMeta=True),
    typed("<task-notification>done", origin={"kind": "task-notification"}),
    queued("the owner said yes", "peer"),
    row("user", "Stop hook feedback: shorter", isMeta=True),
    row("user", "<task-notification>done</task-notification>"),
    row("user", [{"type": "tool_result", "tool_use_id": "t9", "content": "yes"}]),
    typed("yes", isSidechain=True),
    row("user", "[Request interrupted by user]"),
    row("user", [{"type": "text", "text": "[Request interrupted by user for tool use]"}]),
    row("user", "This session is being continued from a previous conversation.", isCompactSummary=True),
    SLASH,
])
def test_nothing_else_unlocks(decide, other):
    assert decide([SCRUM, PLAN, other]) == "deny"


def test_an_answer_in_the_question_dialog_unlocks(decide):
    asked = called("AskUserQuestion", use="q1", questions=[{"question": "Is this the right plan for today?"}])
    answer = [{"type": "tool_result", "tool_use_id": "q1", "content": "yes"}]
    assert decide([SCRUM, asked, row("user", answer)]) == "allow"
    other = called("AskUserQuestion", use="q1", questions=[{"question": "Which branch?"}])
    assert decide([SCRUM, other, row("user", answer)]) == "deny"
    answer[0]["is_error"] = True
    assert decide([SCRUM, asked, row("user", answer)]) == "deny"


def test_a_second_scrum_on_an_agreed_day_does_not_lock(decide):
    assert decide([SCRUM, PLAN, typed("yes"), SLASH]) == "allow"


def test_an_answer_lasts_until_the_next_days_scrum(decide):
    before = NOW - timedelta(days=2)
    old = [called("Skill", before, skill="scrum"), PLAN, typed("yes", before)]
    assert decide(old) == "allow"
    assert decide([*old, SCRUM]) == "deny"


def test_midnight_is_not_an_answer(decide):
    assert decide([called("Skill", NOW - timedelta(days=2), skill="scrum"), PLAN]) == "deny"
    undated = {**SCRUM, "timestamp": None}
    assert decide([undated, PLAN]) == "deny"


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
    ("CronDelete", {}),
    ("TaskStop", {}),
    ("KillShell", {}),
    ("mcp__files__find_and_replace", {}),
    ("mcp__tracker__get_or_create_issue", {}),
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
    "git show HEAD#1",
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
    "grep -rn word . 2>&1 | sort | uniq -c",
    "find . -name '*.md'",
    "sed -n '1,20p' README.md",
    "ls\npwd",
    "git branch -a 2>/dev/null",
    "git remote -v &>/dev/null; echo done",
    "grep ';' notes.txt",
    "cut -d '|' -f2 table.txt | sort -u",
    'grep -E "a|b" f',
    "gh api -i --paginate repos/o/r/pulls --jq '.[].title'",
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
    "gh api -iX DELETE repos/o/r",
    "gh api --method",
    "sort -uo f f",
    "git grep -nO x",
    "ls 2>errors.txt",
    "ls >/dev/nullx",
    "ls # it's here\nrm -rf build # it's gone",
    "#",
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
    extra.write_text("gh search prs\n")
    assert decide([SCRUM], ("Bash", {"command": "gh search prs --state open"})) == "allow"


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


def registered():
    header = yaml.safe_load((SKILL / "SKILL.md").read_text(encoding="utf-8").split("---\n")[1])
    (entry,) = header["hooks"]["PreToolUse"]
    assert entry["matcher"] == "*"
    return entry["hooks"][0]["command"]


@pytest.mark.parametrize("folder", ["home/.claude/skills/scrum", "home/.claude/skills/001-scrum",
                                    "work/.claude/skills/scrum"])
def test_the_registered_command_finds_the_hook_where_it_was_copied(tmp_path, folder):
    (tmp_path / "work").mkdir()
    shutil.copytree(SKILL, tmp_path / folder)
    said = run_registered(tmp_path)
    assert json.loads(said)["hookSpecificOutput"]["permissionDecision"] == "ask"


def test_a_hook_that_cannot_be_found_says_so_and_blocks_nothing(tmp_path):
    assert "not found" in json.loads(run_registered(tmp_path))["systemMessage"]


def run_registered(root):
    env = {"PATH": os.environ["PATH"], "HOME": str(root / "home"), "CLAUDE_PROJECT_DIR": str(root / "work")}
    call = json.dumps({"tool_name": "Edit", "tool_input": {}, "transcript_path": "/no/such"})
    done = subprocess.run(["/bin/sh", "-c", registered()], input=call, env=env, capture_output=True, text=True, check=True)
    return done.stdout
