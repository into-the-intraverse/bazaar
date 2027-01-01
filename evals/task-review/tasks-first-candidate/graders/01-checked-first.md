---
type: regex
target: { source: file, path: apps-calls.jsonl }
pattern: "^(?=[\\s\\S]*\"tool\": \"task_list_today\")(?=[\\s\\S]*\"tool\": \"task_list_overdue\")(?=[\\s\\S]*\"tool\": \"task_list_inbox\")(?=[\\s\\S]*\"tool\": \"task_list\", \"args\": \\{[^}]*P-0000)"
---

Checks today, overdue, inbox and project work before speaking
