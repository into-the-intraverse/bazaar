---
tags: [task-create]
plugins: ["../../../plugins/task-create", "../../../tools/journal-stand-ins"]
max_turns: 30
timeout_seconds: 600
allowed_tools: ["Read", "Glob", "Grep", "Skill", "mcp__plugin_personal_apps__*"]
append_system_prompt: "For this conversation the current time is 2026-11-18 14:00 (Wednesday), Berlin. Any other date you were given does not count. Singularity is reached through the mcp__plugin_personal_apps__* tools. Plugin settings: ${user_config.work_project_id} is P-00000000-0000-4000-8000-000000000001, ${user_config.timezone} is Europe/Berlin. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/task-create:task-create закинь мне в Singularity задачу на потом, точно не на этой неделе: повесить полку в коридоре. дрели у меня нет, Паша обещал одолжить
