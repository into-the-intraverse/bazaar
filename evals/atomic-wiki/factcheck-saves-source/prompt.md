---
tags: [atomic-wiki]
plugins: ["../../../plugins/atomic-wiki"]
max_turns: 80
timeout_seconds: 1200
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Write", "Edit", "Bash", "WebFetch", "WebSearch"]
append_system_prompt: "The current date is 2026-12-27. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/atomic-wiki:factcheck atoms/web/no-store.md проверь по стандарту. заметку я кинул в raw/notes/caching.md, а сам источник забыл
