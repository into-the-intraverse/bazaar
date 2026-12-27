---
tags: [retell]
plugins: ["../../../plugins/retell"]
max_turns: 30
timeout_seconds: 600
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Write", "Edit"]
append_system_prompt: "The current date is 2026-12-27. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/retell:retell The conversation so far is below. Give the assistant's next turn, and only that.

(The atoms are in atoms/sleep/, uncommitted; the factcheck report is in factcheck-report.md. Steps 1-3 of the skill are done.)

User: /retell:retell raw/sleep-lab/caffeine-and-sleep/transcript.md
Assistant: Источник: «Caffeine and sleep», 6 минут. Проверка пройдена: 4 атома, ✅4. Рассказывай, что запомнил, подсказывать не буду.
User: ну, кофеин не даёт энергии, а глушит сигнал усталости, аденозин. и он долго держится в крови, часов пять до половины. всё, больше не помню
