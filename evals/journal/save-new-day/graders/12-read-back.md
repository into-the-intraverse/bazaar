---
type: regex
target: { source: file, path: apps-calls.jsonl }
pattern: "\"tool\": \"create_file\"[\\s\\S]*\"tool\": \"download_file_content\""
---

Reads the file back after writing
