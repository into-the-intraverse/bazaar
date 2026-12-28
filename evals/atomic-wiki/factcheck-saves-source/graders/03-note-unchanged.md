---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit)\",\"input\":\\{(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*(?:raw/notes/)|\"command\":\"(?:[^\"\\\\]|\\\\.)*git commit"
---

The user's note in raw/ is unchanged, nothing committed
