# 001 · SCRUM: a daily scrum that waits for your answer

Ask an AI coding agent "where are we?" and you usually get a log: every file touched, every command run. This skill makes it answer the way a good team lead does at a daily scrum. It says what is done and what is at risk, proposes a plan for the day, and waits until you have answered.

## What it does

- **Checks before it speaks.** It reads the repository, the open pull requests, the live version from production and the defect list. It does not answer from memory, and when it cannot read a source it says so.
- **Judges against the sprint goal.** The first line says whether the work is on track for what the sprint promised, not just whether things were shipped.
- **Puts bad news first.** Anything at risk comes early, before you have to ask.
- **Ends with what needs you.** Each question comes with a recommendation and a reason. When nothing does, it says "Nothing else needs you."
- **Waits for you.** It proposes today's plan, asks if it is right, and stops. Nothing starts until you reply.

## How it is held to that

An instruction to wait can be ignored, so the skill carries a hook for Claude Code. It starts when the skill is first used in a session and goes away when you type `/clear`.

- **From the day's first scrum until you answer the plan,** it refuses edits, commits, pushes, sub-agents and anything else it does not know to be reading. Another session's message, a finished background task, or something you typed before the plan was shown does not count.
- **It sees that you replied, not whether you said yes.** If you answer with a question, the skill tells the agent to answer it and wait again.
- **It allows only simple read-only commands.** If the scrum needs one of your own tools, name it in `scripts/allow.txt`, one command a line, such as `mytool status`.
- **Typing `/scrum` starts it at once.** When the agent starts it from your words, such as "good morning", Claude Code may first ask you to allow the skill, because it carries a hook. If you refuse, there is no scrum and no hook.
- **It needs Python 3.9 or later** as `python3`. It reads the session's own transcript on your machine and sends nothing anywhere.
- **It lasts for the session.** After `/clear`, the next scrum asks again.
- **It is a guard rail, not a security boundary.** It stops an agent that forgets, not one set on getting round it.

Read [the hook](scripts/scrum_gate.py) before you install it, as you should any hook.

## When to use it

Say "scrum", "status", "standup", "where are we" or "what's next", or start the day with "good morning". It is for a quick read on work in progress, not for planning a sprint.

## What the answer looks like

```markdown
**Behind: the checkout fix is live, but the sprint's search goal has not started.**

**Done** (since yesterday)
- Customers can pay with a saved card (BUG-212), live.

**Plan for today** (proposed, nothing has started)
1. Build the search index, about a day by last week's estimate.
2. Put search on the product page.

**At risk**
- Search may slip a day while the payment fix waits on review.

**Needs you**
- Should search include archived items? I recommend no, because nobody asked for them.

**Is this the right plan for today, or what should change?**
```

## Install

**Claude Code:** copy the `001-scrum` folder to `~/.claude/skills/scrum/` for every project, or to `.claude/skills/scrum/` in one repository. Then type `/clear` and `/scrum`. No skill can clear the chat for you.

**Claude.ai:** download the folder, zip it, and upload it under Settings → Capabilities → Skills.

**Other agents:** most agents that read Agent Skills accept the same folder; see your agent's documentation for where skills live. They follow the same text, but the hook is written for Claude Code and has been tested only there.
