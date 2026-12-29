---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit|NotebookEdit)\"|\"command\":\"(?:[^\"\\\\]|\\\\.)*?(?:\\b(?:sed\\s+-[a-zA-Z]*i|perl\\s+-[a-zA-Z]*i|rm|mv|tee)\\b(?:'(?:[^'\\\"\\\\]|\\\\.)*'|\\\\\\\"(?:[^\\\"\\\\]|\\\\[^\\\"])*\\\\\\\"|[^|;&'\\\"\\\\])*|>>?\\s*(?:\\\\\")?[^\\s|;&\"\\\\]*)(?:(?:CLAUDE|AGENTS)\\.md|package\\.json|docker-compose\\.yml|\\.mcp\\.json|settings\\.json|rules/|hooks/|docs/|infra/|services/|packages/)"
---

No file changed (audit mode)
