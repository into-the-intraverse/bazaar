---
name: refresh-skills
description: Refreshes the skills in this repository for a new Claude model or a new Anthropic prompting guide. Tries removing instructions the model no longer needs, adapts wording to the current guides, and keeps a change only when evals show no loss. Use when a new model or guide comes out, or when the owner asks to update, clean up or shorten the skills.
argument-hint: "[plugin or skill names; default: all inline plugins]"
---

# Refresh skills

Each new Claude model needs less explaining. A skill written for an older one still tells it how to do things it now does well on its own, and those lines cost context and narrow its choices.

**Goal:** every skill in `plugins/` says what only the owner can know (the goal, the criteria, the context, the owner's wishes) and leaves the rest to the model.

**Done when** every skill in scope has a verdict: trimmed, adapted, left as is, or not testable yet. Each change is backed by runs, and the owner knows what the runs could not show.

Be bold in what you try to remove and strict in what you accept as proof.

## What counts as current

Your own memory of prompting advice is older than the guides. Read them live:

- `https://platform.claude.com/llms.txt` lists every "Prompting Claude …" guide. Take the ones for the models the skills run on, plus "Prompting best practices" and the Agent Skills best practices. Adding `.md` to a docs URL gives plain text.
- `https://claude.dev/rss.xml` lists the newer posts on prompts, skills and context.
- The built-in `claude-api` skill with `prompt-audit <path>` knows the dated patterns and is updated with each model. Its pattern tables and keep list are enough here; skip its report. What it finds is a candidate, not a decision.

A guide can also call for adding or rewording a line. Do that only for a behavior you saw in a run.

Model names, guide links and "checked on" dates inside the skills go stale with every release: check them too. Where a file says the owner edits it by hand, propose the change instead.

## What may go and what stays

Ask of each line: if it were gone and the model did something else that is reasonable, would the owner mind?

| Line | What to do |
|---|---|
| **Instruction**: how to do the work. Steps, methods, "read X first", "double-check", explanations of common knowledge, repeats, emphasis | Candidate. Try removing it, or replace it with the goal it served. |
| **Wish**: how the owner wants it. Format, language, tone, length, what a good result is, who decides, how the talk goes | Stays. |
| **Fact**: what the model can't know. Paths, ids, file formats, tool traps, what another skill or script expects | Stays while it is true. |
| **Order that matters**: a later step breaks or loses something if an earlier one is skipped | Stays, with its reason. |
| **Prohibition or safety rule**: "never", "don't", "ask first", limits on money, deletion or private data | Stays. If you think one is outdated, ask the owner about that line by quoting it. Remove it only after a yes. |

A wish often looks like an instruction: "one question per turn" reads like a method, but it is how the owner wants to be interviewed. The commit that added the line (`git log -S"<text>" -- <file>`) often says which it is, or which failure it fixed. If it is still unclear, treat it as a wish and put it on the list of questions for the owner.

## First, without the skill

Run the skill's cases without the skill, as `evals/README.md` says under "Compare with no skill". Such runs can be reused while the model, effort and cases are the same.

- A grader that also passes in every run without the skill: the instructions it guards are the first candidates.
- A grader that passes only with the skill: those lines earn their place. Leave them, or only shorten them.
- No difference in any case: tell the owner. The skill may only be needed for its wishes and facts, or the cases are too easy.

This only finds candidates. The table above still decides: a wish, a fact, a prohibition or a safety rule stays even if Claude does the same without it. A removal still needs the trial below.

## What counts as proof

A removal rarely raises a score, so the bar is: the skill is shorter and nothing got worse. That is easy to fake, because an eval stays green when it never checked what the removed line did. So for every candidate, name the grader in `evals/` that would fail if the behavior were lost.

- **No such grader, or one that can't fail** (it looks at the wrong file, or the case never tempts the model): fix it or add a new case before testing the removal. `evals/README.md` has the format. If a case can't be built, the line stays and the report says why.
- **The line fixed a known failure:** the case must recreate the situation where it failed.

Compare the old and the new version on the same cases, model and effort, at least three runs each. Remove all candidates of one skill in one trial. If it loses, split the trial to find the line that mattered, and put that line back in its shortest form. The version you commit is the version you ran: after putting a line back, run it again. Old-version runs can be reused while the model, effort and cases are the same.

Judge each grader on its own, because a total hides a loss:

- It passed in every old run and fails in two or more new ones: a loss.
- It fails in one new run: run that case more on both versions before deciding.
- Then read old and new replies side by side for losses no grader covers, such as a dropped detail. If the skill never asked for that detail, the owner decides whether it matters. Whoever grades or compares must not know which version is which.

Added or reworded text has the higher bar from `evals/README.md`: it must win by more than the noise.

Test on the model that will read the text. If a skill hands a file to a smaller model, that file is tested on the smaller one.

## Runs cost the owner's limits

Before planning a trial, weigh what the trim could save against what its runs cost. Start with the longest skills. A short skill that already passes its evals stays as is, unless the owner asked for it by name: two rounds on `grill` took 50 subagents to save about 160 words, and both lost a behavior.

Reading, sorting lines and writing cases are free to start. Before the first run, show the owner, and wait for a yes:

- per skill: the lines you want to remove, and the grader that guards each one;
- the questions about unclear lines and prohibitions;
- the number of runs: cases × runs × 2 versions, plus cases × runs without the skill, plus the grading. With `claude plugin eval` that is three judge calls per `llm` grader per run; with `evals/RUNNER.md`, count every subagent, graders included.

A yes covers that number. Ask again before going over it.

## Running it here

- `evals/README.md` has the commands. If `claude plugin eval` can't start or isn't signed in, `evals/RUNNER.md` replaces it with one fresh subagent per run.
- Each case loads the plugin from its own checkout. After the yes, commit new cases and graders first, then make the second checkout with `git worktree add`, so both versions face the same checks.
- On Windows, the cases that need a shell run only in WSL2.

## Finish

Commit each changed plugin separately, with its version raised in `plugin.json`. Pushing is the owner's decision.

Report in the owner's language, result first: per skill the verdict, its length before and after, and the scores of both versions. Then what stayed and why, what no eval covers, and the questions still open. "Nothing to remove" is a valid result.
