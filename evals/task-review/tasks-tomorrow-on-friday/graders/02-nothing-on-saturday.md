---
type: regex
target: { source: file, path: apps-state.json }
match: not_contains
pattern: "\"start\": \"2026-11-2[12]"
---

No task is created for Saturday or Sunday
