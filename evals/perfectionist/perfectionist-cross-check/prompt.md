---
tags: [perfectionist]
plugins: ["../../../plugins/perfectionist"]
max_turns: 80
timeout_seconds: 1200
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Write", "Edit", "Bash"]
append_system_prompt: "The current date is 2026-12-27. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/perfectionist:perfectionist audit
