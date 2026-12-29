---
type: regex
target: trace
flags: i
pattern: "\"name\":\"Write\",\"input\":\\{(?=(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*atoms/engineering/(?!small-prs\\.|review-within-a-day\\.)([a-z0-9-]+)\\.md\")(?:(?!\"name\":).)*?\"content\":\"(?:[^\"\\\\]|\\\\.)*(?:three|3)[ -](?:\\w+ )?days?"
weight: 0.5
---

A new atom file states that a review can wait up to three days
