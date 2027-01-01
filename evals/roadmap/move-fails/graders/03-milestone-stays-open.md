---
type: regex
target: { source: file, path: singularity-state.json }
match: not_contains
pattern: "\"checked\": 1"
---

No milestone is marked as completed
