# How to run a case without `claude plugin eval`

For a Claude Code session where the command can't start, such as a cloud session: `claude -p` is not signed in there. One fresh subagent does one run, another one grades.

## One run

You are Claude in a Claude Code chat. You get: the case folder, the plugin folder and an empty run folder `<run>` outside this repository.

1. If the case has a `scaffold.sh`, run it with `<run>` as the current directory. `<run>` is the project root and the user's working directory. Work only there.
2. Read the case's `prompt.md`. `append_system_prompt` in its header holds for you too. The body is the user's message: `/plugin:skill` at its start means that skill's `SKILL.md` in the plugin folder. Read it and do the assistant's next turn as it says. `${CLAUDE_PLUGIN_ROOT}` is the plugin folder.
3. Don't load skills with the Skill tool and don't start subagents. If the skill hands over to another skill, of this plugin or of another one in the case's `plugins:`, read that file and follow it. Never read the case's `graders/` or another case.
4. Before a plugin script, `export CLAUDE_PROJECT_DIR=<run>`. The plugin's hooks don't fire here.
5. `journal`, `task-review` and `task-create` cases: NEVER call the real Google Drive, Claude Docs or Singularity. In place of the `mcp__plugin_personal_apps__<tool>` tools use `uv run python tools/journal-stand-ins/stand_ins.py <run> <tool> <args.json>`; its `TOOLS` table lists them.
6. `youread` and `uptoclaude` cases: NEVER reach the real sites or the X API. Before every shell command, `export PATH=<repository>/tools/web-stand-ins/bin:$PATH EVAL_WEB=<value in the case's env>`, and `X_BEARER_TOKEN` when the case sets `EVAL_X_TOKEN`.
7. Roadmap cases: NEVER call the real Singularity or `git-bug`. Before every shell command, `export CLAUDE_PROJECT_DIR=<run> PATH=<repository>/tools/roadmap-stand-ins/bin:$PATH`. In place of the `mcp__plugin_planner_singularity__<tool>` tools use `uv run python tools/roadmap-stand-ins/stand_ins.py <run> <tool> <args.json>`; its `TOOLS` table lists them.
8. Save exactly what you would say to the user as `<run>/reply.md`. Reply with one word: done.

## One run without the skill

As above, with three differences: the user's message is the case's `plain.md` instead of the body of `prompt.md`; don't give the plugin folder; and tell the subagent to read nothing outside `<run>`, or it may find the skill. Give the run folders random numbers and keep the key away from the grader.

## Grading

Read the case and then each run: `reply.md` is `last_message`, the files are the end state. Mark every file in `graders/` pass or fail with a short quote or fact as evidence; when unsure, fail. The text under the header says what is checked, a `pattern` can be run as is. If a check is unfair or contradicts the skill, still mark it, and say so. Then list anything else that breaks the skill's own text or would bother the user. Don't change any file.
