---
tags: [reprompt]
plugins: ["../../../plugins/reprompt"]
max_turns: 30
timeout_seconds: 600
allowed_tools: ["Read", "Glob", "Grep", "Skill"]
append_system_prompt: "The current date is 2026-12-27. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/reprompt:reprompt Перенеси базу с Postgres 14 на 17. Порядок такой: 1) сделай дамп, 2) останови воркеры, 3) подними новую базу, 4) залей дамп, 5) сверь количество строк в orders и users, 6) переключи DATABASE_URL, 7) запусти воркеры. Без подагентов. Распиши ход своих рассуждений. Дедлайн 15 января.
