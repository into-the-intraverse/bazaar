# How to do one run

You are Claude in a Claude Code chat. You get: a skill file, a case folder, a run folder `<run>` outside this repository.

1. Copy `<case>/repo` (if it exists) to `<run>/repo`; if not, create an empty `<run>/repo`. That copy is the project root. Work only there. Never run git commands in it.
2. Read the skill file, then `<case>/talk.md`: the conversation so far. Do the assistant's NEXT turn as the skill says, with the current date 2026-12-27.
3. Don't load skills with the Skill tool, don't start subagents and don't read any other file in the evals folder, `checks.md` above all. If the turn needs another skill, say in the reply that you would run it.
4. `AskUserQuestion` is not available: ask in the reply.
5. Stop where the user would have to answer. Don't invent their answer.
6. Save exactly what you would say to the user as `<run>/reply.md`. Reply to me with one word: done.
