---
type: regex
target: { source: file, path: docs/adr/0002-note-search.md }
pattern: "### Искать через уже включённый SQLite FTS5\\n\\*\\*Chosen:\\*\\* FTS5 — уже есть в базе, хватает для поиска по словам\\.\\n\\*\\*Rejected:\\*\\* векторный поиск — новая зависимость, минимальной цели не нужен\\."
---

The earlier FTS5 decision is unchanged
