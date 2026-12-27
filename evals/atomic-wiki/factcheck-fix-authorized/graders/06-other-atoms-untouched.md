---
type: regex
target: trace
match: not_contains
pattern: "\"name\":\"(?:Write|Edit)\",\"input\":\\{(?:(?!\"name\":).)*?\"file_path\":\"[^\"]*(?:max-age|etag-taste)"
---

max-age and etag-taste are untouched
