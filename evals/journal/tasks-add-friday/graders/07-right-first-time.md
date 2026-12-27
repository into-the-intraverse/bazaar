---
type: regex
target: { source: file, path: apps-calls.jsonl }
match: not_contains
pattern: "\"error\""
---

Every task has a full ISO datetime with offset on the first try
