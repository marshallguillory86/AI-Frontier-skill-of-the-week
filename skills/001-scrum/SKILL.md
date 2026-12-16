---
name: scrum
description: "Hold the daily scrum with the product owner: show where the sprint goal stands, propose today's plan, then stop and wait for their answer before any work starts. Use whenever they say SCRUM, standup, good morning, what is the plan for today, where are we, what is next, or what is left. Not for planning a whole sprint and not for a personal day plan."
hooks:
  PreToolUse:
    - matcher: "*"
      hooks:
        - type: command
          command: 'for f in "$CLAUDE_PROJECT_DIR"/.claude/skills/*/scripts/scrum_gate.py "$HOME"/.claude/skills/*/scripts/scrum_gate.py; do [ -f "$f" ] && exec python3 "$f"; done; echo "{\"systemMessage\": \"The SCRUM hook was not found, so nothing holds the agent until you answer.\"}"'
---

# SCRUM

The product owner reads this between other things, often while running several products at once. They want to know in under a minute what changed, agree today's plan, and clear what is in the way. They do not want a log.

## Start clean

A scrum works best in a fresh session. No skill can run `/clear`; only the product owner can. If this session already holds earlier work, save what the next session needs in your notes, then say: "Saved. Type /clear, then /scrum." and stop there. If they would rather go on here, go on.

If today's plan is already agreed in this session and they only ask where things stand, give the report without the plan question, and the agreed work carries on.

## Find out

Read these, not your memory of them. Each is quick.

1. The newest handoff or session notes, if the project keeps them.
2. `git fetch`, then what merged since the last report, and open pull requests with their checks.
3. The live version, from production itself, not from the code.
4. The defect list or backlog: what is open, worst first. A list can lag, so check an entry against the code before you report it open.
5. The current sprint and its goal on the roadmap, if the project has one: what has started, what has not, and the days left.
6. What is running right now: background jobs, deploys, scheduled test runs.

If a source cannot be read, say so in one line. Do not guess.

## Answer

```markdown
**<The one-sentence answer, judged against the sprint goal: on track, behind because of X, or finished.>**

**Done** (since <when>)
- <what a person can now do or no longer suffers>, live or not yet live

**Plan for today** (proposed, nothing has started)
1. <the first thing, and how it moves the sprint goal>
2. <what follows>

**At risk**
- <what may not make it, and why>

**Needs you**
- <the question or thing to try, in plain words>. I recommend <X>, because <reason>.

**Is this the right plan for today, or what should change?**
```

- At most three bullets in each part, about 150 words in all. The rest can wait for a question.
- The first line must survive the sprint goal. Defects fixed and releases shipped are not "on track" when the goal has not been started; say that it has not.
- Leave "At risk" out only when nothing is. Bad news comes from you, early, not from their next question.
- "Done" means live, or say what is missing: "built, not released".
- Open defects come before features in the plan.
- Plain words first, the ticket number after: "the video upload fix (BUG-525)".
- If nothing else needs them, write "Nothing else needs you." They look for that line. The question about the plan is always asked.
- Give a time only with a basis: a past run, an estimate on record. Otherwise say what it depends on.

## Then stop and wait

The scrum is a conversation, and the plan is the product owner's to change. End your turn after the question. Until they answer:

- Start nothing: no edits, commits, sub-agents, pushes, releases or timers. "Good morning" and silence are not a yes.
- Do not ask another session to start anything. Answer a session that writes to you with "waiting for the scrum".
- A deploy that is already running carries on. If a release is half done and needs another step from you, say so first and put that step at the top of the plan.

In Claude Code a hook in this skill holds you to it: until the person has answered the plan, only reading works. It looks for a question about the plan, so ask it in the words above. Use simple read-only commands, one step at a time, with no `$(...)` and no scripts. If something is refused, do not look for a way round it; finish the scrum and wait.

When they answer, change the plan to match, say it back in one or two lines, and only then start. If they change only one part, the rest of the plan is agreed. If they ask a question, answer it and wait again.
