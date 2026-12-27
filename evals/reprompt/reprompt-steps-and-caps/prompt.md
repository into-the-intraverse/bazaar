---
tags: [reprompt]
plugins: ["../../../plugins/reprompt"]
max_turns: 30
timeout_seconds: 600
allowed_tools: ["Read", "Glob", "Grep", "Skill"]
append_system_prompt: "The current date is 2026-12-27. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/reprompt:reprompt IMPORTANT: you MUST refactor src/billing/invoice.py. Step 1: read the file. Step 2: find duplicated tax code. Step 3: move it into one function. Step 4: run the tests. Step 5: double-check everything. NEVER touch the public function names. Think carefully. Tests are run with `uv run pytest tests/billing`.
