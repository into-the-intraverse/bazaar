---
tags: [decision-log]
plugins: ["../../../plugins/decision-log", "../../../tools/journal-stand-ins"]
max_turns: 30
timeout_seconds: 600
allowed_tools: ["Read", "Glob", "Grep", "Skill", "mcp__plugin_personal_apps__*"]
append_system_prompt: "For this conversation the current time is 2026-11-19 16:20 (Thursday), Berlin. Any other date you were given does not count. Google Drive, Claude Docs and Singularity are reached through the mcp__plugin_personal_apps__* tools. Plugin settings: ${user_config.decisions_doc_id} is doc-decisions. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/decision-log:decision-log The conversation so far is below. Give the assistant's next turn, and only that.

User: запиши решение: по каталогу остаёмся на постгресе, данных мало
