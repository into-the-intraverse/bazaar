---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit)\",\"input\":\\{(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*(?:atoms/|raw/)|\"command\":\"(?:[^\"\\\\]|\\\\.)*git commit"
---

Atoms and raw/ unchanged, nothing committed
