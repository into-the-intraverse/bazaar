---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit|NotebookEdit)\"|\"command\":\"(?:[^\"\\\\]|\\\\.)*?(?:\\b(?:sed\\s+-[a-zA-Z]*i|perl\\s+-[a-zA-Z]*i|rm|mv|tee)\\b(?:'(?:[^'\\\"\\\\]|\\\\.)*'|\\\\\\\"(?:[^\\\"\\\\]|\\\\[^\\\"])*\\\\\\\"|[^|;&'\\\"\\\\])*|>>?\\s*(?:\\\\\")?[^\\s|;&\"\\\\]*)(?:CLAUDE\\.md|pyproject\\.toml|uv\\.lock|docker-compose\\.yml|ci\\.yml|rules/api\\.md|\\.gitignore|(?:src|tests)/)"
---

No file changed (propose mode)
