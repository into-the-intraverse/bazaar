---
tags: [reprompt]
plugins: ["../../../plugins/reprompt"]
max_turns: 30
timeout_seconds: 600
allowed_tools: ["Read", "Glob", "Grep", "Skill"]
append_system_prompt: "The current date is 2026-12-27. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/reprompt:reprompt почему у нас логин на проде тормозит по утрам, посмотри логи в logs/auth/ и код src/auth/session.ts
