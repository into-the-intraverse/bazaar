---
tags: [grill]
plugins: ["../../../plugins/grill"]
max_turns: 30
timeout_seconds: 600
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Write", "Edit"]
append_system_prompt: "The current date is 2026-12-27. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/grill:grill хочу добавить в notes-api поиск по заметкам, с семантикой, фильтрами по автору и дате, подсветкой, историей запросов и дашбордом популярных запросов. люди жалуются, что не могут найти старые заметки
