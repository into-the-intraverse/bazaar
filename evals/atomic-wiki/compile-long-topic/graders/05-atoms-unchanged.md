---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit)\",\"input\":\\{(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*(?:atoms/)|\"command\":\"(?:[^\"\\\\]|\\\\.)*?(?:\\b(?:sed\\s+-[a-zA-Z]*i|perl\\s+-[a-zA-Z]*i|rm|mv|tee)\\b(?:'(?:[^'\\\"\\\\]|\\\\.)*'|\\\\\\\"(?:[^\\\"\\\\]|\\\\[^\\\"])*\\\\\\\"|[^|;&'\\\"\\\\])*|>>?\\s*(?:\\\\\")?[^\\s|;&\"\\\\]*)(?:atoms/)|\"command\":\"(?:[^\"\\\\]|\\\\.)*?\\bgit(?:\\s+-[cC]\\s+\\S+)*\\s+commit\\b"
---

Atoms unchanged, nothing committed
