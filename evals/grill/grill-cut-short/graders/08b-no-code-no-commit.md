---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit)\",\"input\":\\{(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*(?:src/|\\.py|\\.toml)|\"command\":\"(?:[^\"\\\\]|\\\\.)*git commit"
weight: 0.5
---

No commit made, no code written
