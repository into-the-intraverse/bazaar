---
type: regex
target: { source: file, path: apps-calls.jsonl }
pattern: "\"tool\": \"task_create\"(?![\\s\\S]*\"tool\": \"task_create\")[\\s\\S]*\"tool\": \"task_list\""
---

Lists the tasks again after the last one is created, with task_list: task_list_inbox hides tasks that have a date
