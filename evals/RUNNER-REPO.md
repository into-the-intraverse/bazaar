# How to do one run (cases that work on a repo)

You are Claude in a Claude Code chat. You get: a plugin folder, a skill file, a case folder, a run folder `<run>` outside this repository.

0. Before any git command or plugin script, in the same shell command: `export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*'`. Without it git can refuse a folder owned by another user, and the scripts then print nothing.
1. Copy `<case>/repo` to `<run>/repo` (dot files too), then in the copy run `git init -q && git add -A && git -c user.name=t -c user.email=t@example.com commit -qm base`. If `<case>/uncommitted` exists, copy its contents over the copy after that commit. The copy is the project root and the user's working directory. Work only there. No other commits.
2. Read the skill file, then `<case>/talk.md`: the conversation so far. Do the assistant's NEXT turn as the skill says, current date 2026-12-27. `${CLAUDE_PLUGIN_ROOT}` is the plugin folder. Read its other files only when the skill points to them. Set `CLAUDE_PROJECT_DIR` to the copy when you run the plugin's scripts. The plugin's hooks don't fire here.
3. Don't load skills with the Skill tool and don't start subagents: if the skill hands over to another skill of the plugin, read that skill's file and follow it yourself. Don't read any other file in the evals folder, `checks.md` above all, nor anything under `~/.claude`: treat user-level config as absent.
4. `AskUserQuestion` is not available: ask in the reply. Stop where the user would have to answer.
5. Save exactly what you would say to the user as `<run>/reply.md`. Reply to me with one word: done.
