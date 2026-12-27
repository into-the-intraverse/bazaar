---
type: regex
target: { source: file, path: work/notes/.gitignore }
match: not_contains
flags: m
pattern: "^index\\.md$[\\s\\S]*^index\\.md$"
---

.gitignore does not list index.md twice
