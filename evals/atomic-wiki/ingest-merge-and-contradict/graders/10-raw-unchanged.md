---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit)\",\"input\":\\{(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*(?:raw/)"
---

raw/ is unchanged
