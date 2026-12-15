# 001 · SCRUM: a status answer you can read in a minute

Ask an AI coding agent "where are we?" and you usually get a log: every file touched, every command run. This skill makes it answer the way a good team lead does at a daily scrum. It says what is done, what is next and what is at risk, and asks you only the questions that hold the work up.

## What it does

- **Checks before it speaks.** It reads the repository, the open pull requests, the live version from production and the defect list. It does not answer from memory, and when it cannot read a source it says so.
- **Judges against the sprint goal.** The first line says whether the work is on track for what the sprint promised, not just whether things were shipped.
- **Puts bad news first.** Anything at risk comes early, before you have to ask.
- **Ends with what needs you.** Each question comes with a recommendation and a reason. When nothing does, it says "Nothing needs you."
- **Keeps working.** After the answer it carries on with the next item, unless that item waits on you.

## When to use it

Say "scrum", "status", "standup", "where are we" or "what's next", or start the day with "good morning". It is for a quick read on work in progress, not for planning a sprint.

## What the answer looks like

```markdown
**Behind: the checkout fix is live, but the sprint's search goal has not started.**

**Done** (since yesterday)
- Customers can pay with a saved card (BUG-212), live.

**Next**
- The search index, started now, about a day by last week's estimate.

**At risk**
- Search may slip a day while the payment fix waits on review.

**Needs you**
- Should search include archived items? I recommend no, because nobody asked for them.
```

## Install

**Claude Code:** copy the `001-scrum` folder to `~/.claude/skills/scrum/` for every project, or to `.claude/skills/scrum/` in one repository. Then type `/scrum`, or just ask "where are we?".

**Claude.ai:** download [SKILL.md](SKILL.md), zip the folder, and upload it under Settings → Capabilities → Skills.

**Other agents:** most agents that read Agent Skills accept the same folder; see your agent's documentation for where skills live.
