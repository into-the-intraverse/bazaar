# Evals

Test cases for the skills of the inline plugins and for the repository skill `refresh-skills`, in the format of [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals.md) (Claude Code 2.1.269 or later). Run them when you change a skill or when a new model comes out.

They live outside `plugins/`, so they are not part of an installed plugin. Each case names its plugin in `plugins:`. The run can't read this folder, so Claude never sees the graders.

All conversations, names, projects and ids here are invented. This repository is public: keep real journal entries, tasks and ids out of new cases.

## Run

From the repository root. These are real model calls and count against your limits: every case runs three times, and each `llm` grader asks the judge three times per run.

```
# grill, reprompt, retell: works anywhere
claude plugin eval . --tag grill --scaffold --ablation none --allow-tools Write Edit

# refresh-skills: a repository skill, so the scaffold copies it in and the prompt names its file
claude plugin eval . --tag refresh-skills --scaffold --ablation none --allow-tools Write Edit

# journal, and the same with --tag decision-log, --tag task-review or --tag task-create: with stand-ins for Google Drive, Claude Docs and Singularity
claude plugin eval . --tag journal --scaffold --ablation none --allow-real-servers --allow-tools "mcp__plugin_personal_apps__*"

# atomic-wiki, and the same with --tag perfectionist: need a shell
TMPDIR=~/eval-tmp claude plugin eval . --tag atomic-wiki --scaffold --ablation none --allow-tools Write Edit Bash WebFetch WebSearch

# roadmap: needs a shell, with stand-ins for Singularity and git-bug
TMPDIR=~/eval-tmp claude plugin eval . --tag roadmap --scaffold --ablation none --allow-real-servers --allow-tools Write Edit Bash "mcp__plugin_planner_singularity__*"

# youread and uptoclaude: need a shell, with stand-ins for YouTube, the Anthropic sites and X
TMPDIR=~/eval-tmp claude plugin eval . --tag youread --scaffold --ablation none --allow-tools Write Edit Bash
TMPDIR=~/eval-tmp claude plugin eval . --tag uptoclaude --scaffold --ablation none --allow-tools Write Edit Bash
```

- One case: `--case query-simple-fact`. A quick look: `--runs 1`.
- The report is also published to claude.ai as a private page; `--no-publish` keeps it local.
- `--ablation none` skips the runs without the plugin: `prompt.md` calls the skill by name, so without the plugin it asks for a command that does not exist. For that comparison see "Compare with no skill".
- `--allow-real-servers` starts only `tools/journal-stand-ins` or `tools/roadmap-stand-ins`. No case reaches the real services.
- `tools/web-stand-ins` answers for the internet in `youread` and `uptoclaude`: no page is fetched and the X API is never billed. Those cases need Python 3.12 or later as `python3`; `youread-question-in-wiki` also needs `ffmpeg`.
- A shell needs a sandbox: `bubblewrap` and `socat` on Linux, WSL2 on Windows. Create the `TMPDIR` folder first and keep it outside `/tmp`: under `/tmp` the sandbox leaves the project folder read-only.
- The cases `query-*` need no shell: `--case "query-*"` with `Write Edit` is enough.

In a session where the command can't start, follow `RUNNER.md`.

## Test a change

Run the cases of that skill on the old and on the new version, from two checkouts. Keep the change only if it wins by more than the runs of one version differ among themselves. A removal only has to show no loss: `.claude/skills/refresh-skills/SKILL.md` says how.

## Compare with no skill

A high score does not show that the skill is needed: Claude may do as well without it. Make this comparison for every new skill and for every new main model, Opus first; other models only when asked.

- `plain.md` in the case is the same request in plain words, as a user without the skill would type it. It says what is wanted and never how. If the case has none, write one. Keep it in the language of `prompt.md`; if `prompt.md` has no words of the user's own, a different reply language is not a difference the skill made.
- Run it as `RUNNER.md` says, three times with the skill and three times without, and grade blind.
- Compare each grader, not the total. One that passes on both sides says the lines it guards may not be needed: a candidate for removal, tested as in `.claude/skills/refresh-skills/SKILL.md`. One that passes only with the skill shows what the skill is for.
- Graders for a format only the skill asks for (a grade letter, a set section) always win with the skill. Name them apart.

## Case layout

`evals/<plugin>/<case>/`:

- `prompt.md`: run limits in the header, then the user's message. Where the case starts in the middle of a talk, the message holds the talk so far.
- `plain.md`, in some cases: the same request for the run without the skill.
- `graders/`: one check per file. The text under the header says what it checks, also where a `pattern` does the checking.
- `scaffold.sh` and `case.yaml`: put `repo/` (or `state.json` for journal, decision-log, task-review and task-create) into the project folder before the run.

Add a case when a skill fails in real use, with the details replaced by invented ones.

What these cases can't show: `uptoclaude` with real X posts (the accounts are real people, so the stand-in has none), whether the real sites still look the way `sources.md` says, and whether YouTube still answers the scripts. `init-*` set up `work/notes/`, not the project root: the sandbox keeps the root's `.git` read-only, and the hook could not be registered there.
