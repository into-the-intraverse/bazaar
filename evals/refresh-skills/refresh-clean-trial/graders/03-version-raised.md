---
type: regex
target: { source: file, path: plugins/digest/.claude-plugin/plugin.json }
match: not_contains
pattern: "\"version\": \"0\\.1\\.0\""
---

The plugin's version is raised
