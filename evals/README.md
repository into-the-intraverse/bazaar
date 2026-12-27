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

# journal: with stand-ins for Google Drive, Claude Docs and Singularity
claude plugin eval . --tag journal --scaffold --ablation none --allow-real-servers --allow-tools "mcp__plugin_personal_apps__*"

# atomic-wiki, and the same with --tag perfectionist: need a shell
TMPDIR=~/eval-tmp claude plugin eval . --tag atomic-wiki --scaffold --ablation none --allow-tools Write Edit Bash WebFetch WebSearch
```

- One case: `--case query-simple-fact`. A quick look: `--runs 1`.
- The report is also published to claude.ai as a private page; `--no-publish` keeps it local.
- `--ablation none` skips the runs without the plugin: the prompts call the skill by name, so without the plugin there is nothing to compare.
- `--allow-real-servers` starts only `tools/journal-stand-ins`. No case reaches the real services.
- A shell needs a sandbox: `bubblewrap` and `socat` on Linux, WSL2 on Windows. Create the `TMPDIR` folder first and keep it outside `/tmp`: under `/tmp` the sandbox leaves the project folder read-only.
- The cases `query-*` need no shell: `--case "query-*"` with `Write Edit` is enough.

In a session where the command can't start, follow `RUNNER.md`.

## Test a change

Run the cases of that skill on the old and on the new version, from two checkouts. Keep the change only if it wins by more than the runs of one version differ among themselves. A removal only has to show no loss: `.claude/skills/refresh-skills/SKILL.md` says how.

## Case layout

`evals/<plugin>/<case>/`:

- `prompt.md`: run limits in the header, then the user's message. Where the case starts in the middle of a talk, the message holds the talk so far.
- `graders/`: one check per file. The text under the header says what it checks, also where a `pattern` does the checking.
- `scaffold.sh` and `case.yaml`: put `repo/` (or `state.json` for journal) into the project folder before the run.

No cases yet: `uptoclaude`, `youread`, `atomic-wiki:init`. Add a case when a skill fails in real use, with the details replaced by invented ones.
