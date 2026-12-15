---
name: scrum
description: "Answer where the work stands, short and checked: done, next, at risk, and what needs the product owner. Use whenever they say SCRUM, status, standup, where are we, what is next, what is left, how much have we done, what is the plan for today, or open a new day with good morning. Not for planning a whole sprint and not for a personal day plan."
---

# SCRUM

The product owner reads this between other things, often while running several products at once. They want to know in under a minute what changed, what happens next and whether they are holding anything up. They do not want a log.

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

**Next**
- <what you are doing now>, and when it should be finished
- <what follows>

**At risk**
- <what may not make it, and why>

**Needs you**
- <the question or thing to try, in plain words>. I recommend <X>, because <reason>.
```

- At most three bullets in each part, about 150 words in all. The rest can wait for a question.
- The first line must survive the sprint goal. Defects fixed and releases shipped are not "on track" when the goal has not been started; say that it has not.
- Leave "At risk" out only when nothing is. Bad news comes from you, early, not from their next question.
- "Done" means live, or say what is missing: "built, not released".
- Open defects come before features in "Next".
- Plain words first, the ticket number after: "the video upload fix (BUG-525)".
- If nothing needs them, write "Nothing needs you." They look for that line.
- Give a time only with a basis: a past run, an estimate on record. Otherwise say what it depends on.

Then carry on with "Next" in the same turn, unless it waits on the product owner.
