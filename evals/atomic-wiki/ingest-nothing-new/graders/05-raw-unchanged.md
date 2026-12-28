---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit)\",\"input\":\\{(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*(?:raw/(?:chat|notes)/)|\"command\":\"(?:[^\"\\\\]|\\\\.)*git commit"
---

The sources that were in raw/ are unchanged, nothing committed
