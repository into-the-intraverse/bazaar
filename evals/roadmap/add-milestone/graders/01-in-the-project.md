---
type: regex
target: { source: file, path: singularity-calls.jsonl }
pattern: "\"tool\": \"task_create\", \"args\": (?=[^\\n]*P-00000000-0000-4000-8000-0000000000a1)[^\\n]*Import"
---

The milestone is a task in the roadmap's project
