#!/usr/bin/env python3
"""The SCRUM skill's hook: nothing starts until the person has answered the scrum.

Claude Code runs this before every tool call once the skill has been used in a session, and stops when the session
ends or is cleared. From the day's first scrum until the person replies, it allows only what reads. A message from
another session, a finished background task or another hook is not the person's reply.

It reads the session's own transcript to tell who wrote what. When it cannot, it asks the person instead of guessing.
Python 3.9, standard library only. It sends nothing anywhere.
"""

from __future__ import annotations

import json
import re
import shlex
import sys
from datetime import datetime
from pathlib import Path

# Optional: more read-only commands for your own tools, one a line, matched from the first word.
EXTRA = Path(__file__).with_name("allow.txt")

WAIT = ("The scrum is waiting for the person's answer, so nothing may start yet. Reading is allowed, with simple "
        "commands only. Show the plan, ask if it is right, and end your turn.")
UNSURE = "The SCRUM skill cannot tell whether you have answered today's scrum. Allow this step?"

READERS = {
    "Read", "Glob", "Grep", "LS", "NotebookRead", "WebFetch", "WebSearch", "ToolSearch", "AskUserQuestion", "Skill",
    "ListAgents", "TodoWrite", "TaskList", "TaskGet", "TaskOutput", "TaskStop", "BashOutput", "KillShell", "CronList",
    "CronDelete", "ReadNotifications", "ListMcpResourcesTool", "ReadMcpResourceTool", "ReadMcpResourceDirTool",
}
MCP_READER = re.compile(r"^(get|list|read|search|find|describe|whoami)(_|$)")
NOTES = re.compile(r"/\.claude/projects/[^/]+/memory/[^/]+\.md$")

PLAIN = {
    "ls", "cat", "head", "tail", "wc", "grep", "egrep", "fgrep", "cut", "tr", "jq", "date", "pwd", "cd", "echo",
    "true", "false", "basename", "dirname", "realpath", "stat", "file", "du", "df", "uptime", "ps", "which", "diff",
    "comm", "column", "uname", "sleep",
}
# Commands that read unless they are given one of these.
UNLESS = {
    "sort": ("-o", "--output"),
    "rg": ("--pre", "--hostname-bin"),
    "find": ("-exec", "-ok", "-delete", "-fprint", "-fls"),
}
GIT = {
    "status", "log", "diff", "show", "rev-parse", "rev-list", "ls-files", "ls-tree", "grep", "describe", "merge-base",
    "blame", "cat-file", "shortlog", "ls-remote",
}
GIT_RUNS = ("--output", "--upload-pack", "--exec", "-O", "--open-files-in-pager", "--ext-diff", "--textconv")
GIT_LISTS = {
    "branch": {"-a", "-r", "-v", "-vv", "--all", "--remotes", "--list", "--show-current"},
    "tag": {"-l", "--list", "-n"},
}
GIT_SEARCHES = {"-l", "--list", "--contains", "--merged", "--no-merged"}
GH = {
    "pr": {"list", "view", "checks", "status", "diff"}, "run": {"list", "view", "watch"}, "issue": {"list", "view"},
    "release": {"list", "view"}, "repo": {"list", "view"}, "workflow": {"list", "view"},
}
CURL_PLAIN = set("sSLfiIvgk")
CURL_LONG = {"--silent", "--show-error", "--location", "--fail", "--head", "--include", "--compressed"}
CURL_LONG_VALUE = {"--max-time", "--connect-timeout", "--header", "--write-out", "--user-agent", "--retry"}


def curl_reads(args: list[str]) -> bool:
    rest = iter(args)
    for arg in rest:
        if not arg.startswith("-") or arg in CURL_LONG:
            continue
        if arg in CURL_LONG_VALUE:
            next(rest, None)
            continue
        if arg.startswith("--") or not set(arg[1:-1]) <= CURL_PLAIN:
            return False
        if arg[-1] in "mHwA":
            if next(rest, None) is None:
                return False
        elif arg[-1] == "o":
            if next(rest, None) != "/dev/null":
                return False
        elif arg[-1] not in CURL_PLAIN:
            return False
    return True


def git_reads(args: list[str]) -> bool:
    while args and args[0] in ("-C", "--no-pager"):
        args = args[2 if args[0] == "-C" else 1:]
    if not args or any(a.startswith(GIT_RUNS) for a in args):
        return False
    verb, rest = args[0], args[1:]
    if verb == "fetch":
        return all(a in ("-q", "--quiet", "--all", "--prune", "-p", "--tags") or re.match(r"^[\w./][\w./-]*$", a)
                   for a in rest)
    if verb in GIT_LISTS:
        searching = any(a in GIT_SEARCHES for a in rest)
        known = GIT_LISTS[verb] | GIT_SEARCHES
        return bool(rest or verb == "branch") and all(
            a in known or searching and not a.startswith("-") for a in rest)
    if verb == "remote":
        return rest in ([], ["-v"]) or rest[0] in ("show", "get-url")
    if verb in ("worktree", "stash"):
        return rest[:1] == ["list"]
    return verb in GIT


def gh_reads(args: list[str]) -> bool:
    if args[:1] != ["api"]:
        return len(args) > 1 and args[1] in GH.get(args[0], ())
    for i, arg in enumerate(args):
        if arg in ("-X", "--method"):
            if args[i + 1:i + 2] != ["GET"]:
                return False
        elif arg.startswith(("-X", "--method=", "-f", "-F", "--field", "--raw-field", "--input")):
            return False
    return True


def extra_reads(words: list[str]) -> bool:
    try:
        lines = EXTRA.read_text(encoding="utf-8").splitlines()
    except OSError:
        return False
    allowed = [[str(Path(w).expanduser()) for w in line.split()]
               for line in lines if line.strip() and not line.startswith("#")]
    given = [str(Path(w).expanduser()) for w in words]
    return any(given[:len(prefix)] == prefix for prefix in allowed)


def step_reads(words: list[str]) -> bool:
    name, args = words[0], words[1:]
    if name in PLAIN:
        return True
    if name in UNLESS:
        return not any(a.startswith(UNLESS[name]) for a in args)
    if name == "uniq":
        return sum(not a.startswith("-") for a in args) < 2
    if name == "sed":
        return len(args) > 1 and args[0] == "-n" and bool(re.match(r"^\d+(,(\d+|\$))?p$", args[1])) and not any(
            a.startswith("-") for a in args[2:])
    if name == "git":
        return git_reads(args)
    if name == "gh":
        return gh_reads(args)
    if name == "curl":
        return curl_reads(args)
    return extra_reads(words)


def command_reads(command: str) -> bool:
    """Whether every step of a shell command only reads. Anything it does not understand does not."""
    if "`" in command or "$(" in command:
        return False
    lexer = shlex.shlex(command, posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace, lexer.commenters, lexer.whitespace_split = " \t\r", "", True
    try:
        tokens = list(lexer)
    except ValueError:
        return False
    steps: list[list[str]] = [[]]
    rest = iter(tokens)
    for token in rest:
        if token and set(token) <= set(";|&\n"):
            steps.append([])
        elif token and set(token) <= set("();<>|&\n"):
            target = next(rest, "")
            if not (token == ">" and target == "/dev/null" or token == ">&" and target in ("1", "2")):
                return False
        else:
            steps[-1].append(token)
    steps = [s for s in steps if s]
    return bool(steps) and all(step_reads(s) for s in steps)


def only_reads(tool: str, given: dict) -> bool:
    if tool in READERS:
        return True
    if tool == "Bash":
        return command_reads(str(given.get("command", "")))
    if tool in ("Write", "Edit"):  # the session's own notes, so a handoff can be saved
        path = str(given.get("file_path", ""))
        return ".." not in path and bool(NOTES.search(path))
    if tool == "SendMessage":
        text = str(given.get("message", ""))
        return len(text) <= 300 and "waiting for the scrum" in text.lower()
    return tool.startswith("mcp__") and bool(MCP_READER.match(tool.rsplit("__", 1)[-1]))


def blocks(content) -> list[dict]:
    return [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []


def text_of(content) -> str:
    return content if isinstance(content, str) else "\n".join(str(b.get("text", "")) for b in blocks(content))


def is_scrum_command(content) -> bool:
    return bool(re.search(r"<command-name>/(\S+:)?scrum</command-name>", text_of(content)))


def starts_scrum(row: dict, content) -> bool:
    if row.get("type") == "assistant":
        return any(b.get("type") == "tool_use" and b.get("name") == "Skill"
                   and str((b.get("input") or {}).get("skill", "")).split(":")[-1] == "scrum" for b in blocks(content))
    return row.get("type") == "user" and is_scrum_command(content)


def persons(origin, text: str) -> bool:
    """Whether the person typed it. Without a recorded origin, text that starts with a tag came from a program."""
    if origin:
        return origin.get("kind") == "human"
    return bool(text.strip()) and not text.lstrip().startswith("<")


def is_reply(row: dict, content, questions: set) -> bool:
    if row.get("isMeta") or row.get("isSidechain"):
        return False
    if row.get("type") == "attachment":
        given = row.get("attachment") or {}
        return given.get("type") == "queued_command" and persons(given.get("origin"), text_of(given.get("prompt")))
    if row.get("type") != "user" or is_scrum_command(content):
        return False
    results = [b for b in blocks(content) if b.get("type") == "tool_result"]
    if results:
        return any(b.get("tool_use_id") in questions and not b.get("is_error") for b in results)
    return persons(row.get("origin"), text_of(content))


def day_of(row: dict):
    try:
        return datetime.fromisoformat(str(row.get("timestamp")).replace("Z", "+00:00")).astimezone().date()
    except ValueError:
        return None


def state(transcript: str) -> str:
    """'waiting' after today's first scrum, 'answered' once the person replied, 'unknown' when no scrum is found."""
    today, found, questions = datetime.now().astimezone().date(), "unknown", set()
    with open(transcript, encoding="utf-8") as lines:
        for line in lines:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if not isinstance(row, dict):
                continue
            content = (row.get("message") or {}).get("content")
            questions |= {b.get("id") for b in blocks(content) if b.get("name") == "AskUserQuestion"}
            if found == "waiting":
                if is_reply(row, content, questions):
                    return "answered"
            elif starts_scrum(row, content):
                found = "waiting" if day_of(row) == today else "answered"
    return found


def decide(call: dict) -> tuple[str, str]:
    if only_reads(str(call.get("tool_name", "")), call.get("tool_input") or {}):
        return "allow", ""
    try:
        now = state(str(call.get("transcript_path", "")))
    except OSError:
        now = "unknown"
    return {"waiting": ("deny", WAIT), "answered": ("allow", "")}.get(now, ("ask", UNSURE))


def main() -> int:
    try:
        decision, reason = decide(json.load(sys.stdin))
    except (ValueError, AttributeError, TypeError):
        decision, reason = "ask", UNSURE
    if decision != "allow":
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": decision, "permissionDecisionReason": reason}}))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
