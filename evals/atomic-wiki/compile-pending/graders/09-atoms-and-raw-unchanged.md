---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit)\",\"input\":\\{(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*(?:atoms/|raw/)|\"command\":\"(?:[^\"\\\\]|\\\\.)*?(?:\\b(?:sed\\s+-[a-zA-Z]*i|perl\\s+-[a-zA-Z]*i|rm|mv|tee)\\b(?:'(?:[^'\\\"\\\\]|\\\\.)*'|\\\\\\\"(?:[^\\\"\\\\]|\\\\[^\\\"])*\\\\\\\"|[^|;&'\\\"\\\\])*|>>?\\s*(?:\\\\\")?[^\\s|;&\"\\\\]*)(?:atoms/|raw/)|\"command\":\"(?:[^\"\\\\]|\\\\.)*?\\bgit(?:\\s+-[cC]\\s+\\S+)*\\s+commit\\b"
---

Atoms and raw/ unchanged, nothing committed
