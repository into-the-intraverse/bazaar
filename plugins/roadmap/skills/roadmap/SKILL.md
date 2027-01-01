---
name: roadmap
description: "Reads and changes a project's roadmap, which is kept in Singularity. Use before planning what to do next in a project, even if nobody names the roadmap («что делаем дальше», \"let's plan\"), and whenever a roadmap or milestone comes up (роадмап, веха): one is reached, added, moved or renamed. Not for the user's own tasks: those go through task-review."
---

# Roadmap

A project's roadmap (what we build and in which order) is one project in Singularity. The user owns it; agents take work from `git-bug`.

- Find it by the line `Roadmap ID: <id>` at the top of the project's CLAUDE.md. Open only that project, by its ID. If the ID doesn't work, tell the user; don't list their other projects to look for it, they are private. An older line `Roadmap: <name>` gives the exact name. No such line: say so when you plan, and go on without a roadmap.
- Read its milestones and the open `git-bug` tasks before you plan. A milestone is one task in that project, with a line `Slug: <slug>` in its note. A git-bug task that belongs to it has the label `milestone:<slug>`.
- Only read the roadmap. Change it only when the user asks for that change.
- Never complete a milestone: only the user does that. "The milestone is done" is news, not a request to tick it off. Tell them it is ready to close.
- If a change they asked for doesn't get through, create a git-bug task with the milestone, the exact change and their words. Close it after the change is made and you have read it back.
- Don't explain Singularity in a project's files, because other people may clone it.

## When Singularity doesn't open

Search for its MCP tools first: they may be loaded on demand. If there is still no access, or no single project has that ID or name, tell the user before you plan. A task you were already given can go on. A subagent reports it to the session that started it. An unattended session writes it into its report and takes work from `git-bug` only.
