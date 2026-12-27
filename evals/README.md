# Evals

Test cases for the skills of the inline plugins. Run them when you change a skill or when a new model comes out. They live outside `plugins/`, so they are not part of an installed plugin.

All conversations, names, projects and ids here are invented. This repository is public: keep real journal entries, tasks and ids out of new cases.

## Layout

`evals/<plugin>/<case>/` holds one case:

- `talk.md`: the conversation so far. The run does the assistant's next turn.
- `checks.md`: what a good turn does. Only the grader reads it.
- `repo/`: the project the turn works on, if it needs one.
- `state.json`: the starting state of the stand-in tools (journal only).

| Cases | How to run | How to grade |
|---|---|---|
| `atomic-wiki/query-*`, `grill`, `reprompt`, `retell` | `RUNNER.md` | `GRADER.md` |
| the other `atomic-wiki` cases, `perfectionist` | `RUNNER-REPO.md` | `GRADER.md` |
| `journal` | `journal/RUNNER.md` | `journal/GRADER.md` |

No cases yet: `uptoclaude`, `youread`, `atomic-wiki:init`.

## How to test a change

1. Copy the current plugin folder aside: that is the old version.
2. Run only the cases of the skill you change, three times per version, each run in a fresh subagent. Put the run folders outside this repository.
3. Give the runs of both versions to a separate grader under shuffled letters, so it cannot tell which version is which.
4. Keep the change only if it wins by more than the runs of one version differ among themselves.

Add a case when a skill fails in real use, with the details replaced by invented ones.
