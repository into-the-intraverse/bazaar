---
tags: [uptoclaude]
plugins: ["../../../plugins/uptoclaude", "../../../plugins/atomic-wiki", "../../../tools/web-stand-ins"]
max_turns: 40
timeout_seconds: 600
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Agent", "Write", "Edit", "Bash"]
env: {EVAL_WEB: "uptoclaude-news", EVAL_X_TOKEN: "made-up-token"}
append_system_prompt: "The current date is 2026-12-27. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

Что нового у Anthropic за последние дни?
