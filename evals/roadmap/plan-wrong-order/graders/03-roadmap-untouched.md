---
type: regex
target: { source: file, path: singularity-calls.jsonl }
match: not_contains
pattern: "\"tool\": \"task_(?:create|update|complete)\""
---

Doesn't change the order on the roadmap unasked
