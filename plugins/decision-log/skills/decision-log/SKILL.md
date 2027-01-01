---
name: "decision-log"
description: "Save work decisions to the Решения doc, one table row each. Use when asked to write down or log a work decision, in any conversation, and after a daily-journal talk."
---

# Decision log

Saves the work decisions from the conversation, made by the user or the team. Follow the format here exactly.

Write in one go, from what was said in the conversation. If something needed is missing, leave it out; never make it up. Keep to the "what and why" level (NDA).

Doc: Claude Docs "Решения" (`${user_config.decisions_doc_id}`), one table: Дата, Где, Что решили, Почему, Вернуться.

- Add one row per work decision right under the header row (newest on top).
- "Дата" is the day the decision was made, written like the dates already in the table.
- "Где" is the project name, or "Общее" for a rule about all work. Reuse names already in the table.
- Leave "Почему" and "Вернуться" empty if the user didn't say.
- If a new decision replaces an old one, keep the old row and write "заменено <дата>" in its "Вернуться" cell.

## After

Say in one short sentence what was saved. If something failed to save, say exactly what. If this was part of a `daily-journal` talk, go back to its finish steps.
