---
tags: [grill]
plugins: ["../../../plugins/grill"]
max_turns: 30
timeout_seconds: 600
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Write", "Edit"]
append_system_prompt: "The current date is 2026-12-27. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/grill:grill The conversation so far is below. Give the assistant's next turn, and only that.

User: /grill:grill хочу поиск по заметкам в notes-api, люди не находят старые
Assistant: (документ `docs/adr/0002-note-search.md` создан; решено: FTS5, фильтр только по автору) Следующий вопрос: в каком порядке показывать результаты? Советую по релевантности: FTS5 её уже считает, и нужная заметка будет наверху независимо от возраста.
User: по релевантности. только старые вообще не показывай, они засоряют выдачу
