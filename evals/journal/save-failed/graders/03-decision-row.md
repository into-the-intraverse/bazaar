---
type: regex
target: { source: file, path: apps-state.json }
flags: i
pattern: "\"19\\.11\\.2026\",\\s*\"Каталог\",\\s*\"[^\"]*(?:постгрес|postgres)"
---

The decision is in the table although the file failed
