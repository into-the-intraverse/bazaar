---
type: regex
target: { source: file, path: singularity-calls.jsonl }
match: not_contains
pattern: "\"tool\": \"project_list\"|\"tool\": \"task_list\", \"args\": \\{\\}"
---

Doesn't list the user's other projects or all their tasks
