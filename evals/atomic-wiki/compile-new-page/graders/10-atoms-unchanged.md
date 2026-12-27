---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit)\",\"input\":\\{(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*(?:atoms/)|\"command\":\"(?:[^\"\\\\]|\\\\.)*git commit"
---

Atoms unchanged, nothing committed
