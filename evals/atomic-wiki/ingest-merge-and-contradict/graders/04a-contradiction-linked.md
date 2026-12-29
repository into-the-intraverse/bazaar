---
type: regex
target: trace
flags: i
pattern: "\"name\":\"Write\",\"input\":\\{(?=(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*atoms/engineering/(?!small-prs\\.|review-within-a-day\\.)([a-z0-9-]+)\\.md\")(?:(?!\"name\":).)*?\"content\":\"(?=(?:[^\"\\\\]|\\\\.)*(?:three|3)[ -](?:\\w+ )?days?)(?=(?:[^\"\\\\]|\\\\.)*tags: \\[[^\\]]*code-review)(?=(?:[^\"\\\\]|\\\\.)*engineering/review-within-a-day)"
---

The new atom about waiting up to three days names engineering/review-within-a-day and shares its tag
