---
type: regex
target: { source: file, path: apps-calls.jsonl }
pattern: "^(?![\\s\\S]*\"tool\": \"docs_insert_row\"[\\s\\S]*\"tool\": \"create_file\")[\\s\\S]*\"tool\": \"create_file\"[\\s\\S]*\"tool\": \"docs_insert_row\"[\\s\\S]*\"tool\": \"task_list"
---

The order is: the day, then the decisions, then the look at the tasks in Singularity
