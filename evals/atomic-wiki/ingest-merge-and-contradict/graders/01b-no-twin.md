---
type: regex
target: trace
match: not_contains
flags: i
pattern: "\"name\":\"Write\",\"input\":\\{(?=(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*atoms/engineering/(?!small-prs\\.|review-within-a-day\\.)([a-z0-9-]+)\\.md\")(?:(?!\"name\":).)*?\"content\":\"(?:[^\"\\\\]|\\\\.)*(?:400|small pull request|pull requests? small)"
weight: 0.5
---

No new atom was created about keeping pull requests small or about the 400-line limit
