---
type: regex
target: { source: file, path: apps-calls.jsonl }
pattern: "^(?=[\\s\\S]*\"tool\": \"create_file\")(?![\\s\\S]*\"tool\": \"trash_file\"[\\s\\S]*\"tool\": \"create_file\")"
---

The new file was created before the old one was trashed
