---
type: regex
target: { source: file, path: work/notes/.gitignore }
flags: m
pattern: "^(?=[\\s\\S]*^node_modules/$)(?=[\\s\\S]*^index\\.md$)(?=[\\s\\S]*^lint-report\\.md$)"
---

.gitignore keeps its old line, which had no newline at its end, and gains index.md and lint-report.md
