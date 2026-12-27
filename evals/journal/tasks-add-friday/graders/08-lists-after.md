---
type: regex
target: { source: file, path: apps-calls.jsonl }
pattern: "\"tool\": \"task_create\"[\\s\\S]*\"tool\": \"task_list"
---

Lists the tasks again after creating
