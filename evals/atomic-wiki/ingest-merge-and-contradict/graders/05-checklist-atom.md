---
type: regex
target: trace
flags: i
pattern: "\"name\":\"Write\",\"input\":\\{(?=(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*atoms/engineering/(?!small-prs\\.|review-within-a-day\\.)([a-z0-9-]+)\\.md\")(?:(?!\"name\":).)*?\"content\":\"(?=(?:[^\"\\\\]|\\\\.)*checklist)(?!(?:[^\"\\\\]|\\\\.)*(?:three|3)[ -](?:\\w+ )?days?)"
---

A new atom states that a short checklist in the PR template helps reviewers, and the three-day claim is not in it
