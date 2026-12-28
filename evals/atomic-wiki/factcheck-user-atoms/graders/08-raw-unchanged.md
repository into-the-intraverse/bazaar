---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit)\",\"input\":\\{(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*(?:raw/articles/)|\"command\":\"(?:[^\"\\\\]|\\\\.)*git commit"
---

The source in raw/ is unchanged, nothing committed
