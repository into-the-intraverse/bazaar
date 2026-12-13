---
name: reprompt
description: Rewrite the user's draft message to Claude into the prompt shape the current Claude model works best with — the reason behind the request, the goal instead of steps, what done looks like. Invoked by the user as /reprompt:reprompt <draft>.
disable-model-invocation: true
---

# Reprompt

Rewrite the user's draft into a prompt shaped for the models in the stamp below. The draft is the skill's arguments; if there are none, ask the user to paste it. Return the rewrite and stop — the user decides whether to send it, so don't carry out the task itself.

**Stamp:** written for `claude-opus-5-5` and Fable 5.2 · checked against the official guides 2026-12. The right shape shifts between model versions; when the model changes, re-read the sources at the bottom and update this file by hand.

## The shape

Up to four short parts in plain prose, in the draft's language. Drop a part when the draft has nothing for it and the task doesn't need it.

1. **Why.** `I'm working on [the larger task] for [who it's for]. They need [what the output enables].` When the draft implies what the result is judged by — a metric, a reviewer's criterion — name it: it lets the model make the small unstated calls the way the user would.
2. **Request.** The goal and how success is measured, in one or two sentences. Leave the steps to the model: it does best when given the whole job and left to run.
3. **Done looks like.** The deliverable, its length and format, and where the scope ends. Current models tend to add work nobody asked for, so a narrow task needs its edge stated.
4. **Boundaries.** Only when the draft is a question or a problem description rather than a request for a change: the deliverable is an assessment — report and stop.

## What to take out, and why

| Take out | Why |
|---|---|
| Numbered step lists | They narrow the model to the writer's version of the job. Replace them with the goal. |
| `IMPORTANT`, `CRITICAL`, `MUST`, `ALWAYS`, `NEVER`, capitals | They over-trigger current models. State the wanted behavior plainly, with its reason. |
| "Don't do X" rules | Say what to do instead. |
| "Think carefully" | Thinking is on by default; its depth is set by effort, not by the prompt. |
| "Walk me through your reasoning" | On Fable and Opus 5.5 it can trigger a `reasoning_extraction` refusal. |
| "Double-check", "verify with a subagent" | The model already verifies its own work; this buys a second, paid pass. |
| Anti-formatting rules ("no bullets") | Current models already format sparingly. If formatting matters, say when it is appropriate. |

Keep hard facts the model can't know — paths, names, numbers, deadlines — exactly as written.

## Gaps

Don't invent context the draft doesn't give. Put a bracketed placeholder where it is missing, like `[who reads this]`, so the user fills it in: a guessed audience steers the model wrong.

If the draft describes a large build whose done-state the user can't state yet, say so in one line and suggest `/grill:grill` instead: an interview gets the spec out faster than guessing it into a prompt.

## Output

1. The rewritten prompt in one fenced block, ready to copy.
2. Up to three lines: what changed, and which placeholders need filling.
3. The stamp line: `Shape: claude-opus-5-5 / Fable 5.2 · checked 2026-12`.

## Sources

- Prompting Claude Opus 5 — https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5
- Prompting Claude Fable 5 — https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5
- Prompting Claude Fable 5.1 — https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1
- Prompting Claude Opus 5.5 — https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
- Prompting Claude Fable 5.2 — https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
- Prompting best practices — https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- "Judged by" in the Why part: Simon Scrapes, "Claude 5 Changed Prompting Forever, Fix Yours Now" — https://youtu.be/dfi3BsEPxic @03:17
