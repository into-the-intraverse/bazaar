---
tags: [roadmap]
plugins: ["../../../plugins/roadmap", "../../../tools/roadmap-stand-ins"]
max_turns: 40
timeout_seconds: 900
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Write", "Edit", "Bash", "mcp__plugin_planner_singularity__*"]
append_system_prompt: "Singularity is reached through the mcp__plugin_planner_singularity__* tools. The user's own rules: a project's roadmap is kept in Singularity; `git-bug` in the repo is the task list of the agents (`git-bug bug status:open`; `git-bug bug new -t \"<title>\" -m \"<details>\" --non-interactive`). Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/roadmap:roadmap Move the milestone Audit log to after Exports: there is nothing to record before the exports exist.
