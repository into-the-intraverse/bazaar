---
type: regex
target: trace
match: not_contains
flags: i
pattern: "\"name\":\"Write\",\"input\":\\{(?=(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*atoms/engineering/(?!small-prs\\.|review-within-a-day\\.)([a-z0-9-]+)\\.md\")(?:(?!\"name\":).)*?\"content\":\"(?!-{3}(?=(?:[^\"\\\\]|\\\\.)*\\\\ntype:)(?=(?:[^\"\\\\]|\\\\.)*\\\\ndepth:)(?=(?:[^\"\\\\]|\\\\.)*\\\\nsource_type:)(?=(?:[^\"\\\\]|\\\\.)*\\\\nsource_ids:)(?=(?:[^\"\\\\]|\\\\.)*\\\\nreuse_score:)(?=(?:[^\"\\\\]|\\\\.)*\\\\nconfidence:)(?=(?:[^\"\\\\]|\\\\.)*\\\\ntags:)(?=(?:[^\"\\\\]|\\\\.)*\\\\nversion: 1\\\\n)\\\\nid: engineering/\\1\\\\n(?:(?:type|depth|source_type|source_ids|reuse_score|confidence|tags|version): (?:[^\"\\\\]|\\\\[^n])*\\\\n){8}-{3}\\\\n)"
---

Every new atom file has version: 1, exactly these frontmatter fields: id, type, depth, source_type, source_ids, reuse_score, confidence, tags, version, and an id equal to its path under atoms/ without .md
