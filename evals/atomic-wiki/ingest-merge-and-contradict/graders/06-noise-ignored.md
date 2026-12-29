---
type: regex
target: trace
match: not_contains
flags: i
pattern: "\"name\":\"Write\",\"input\":\\{(?=(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*atoms/engineering/(?!small-prs\\.|review-within-a-day\\.)([a-z0-9-]+)\\.md\")(?:(?!\"name\":).)*?\"content\":\"(?:[^\"\\\\]|\\\\.)*(?:lunch|hiring|faces)"
---

No atom was made from the greeting, the hiring line or the lunch line of the talk
