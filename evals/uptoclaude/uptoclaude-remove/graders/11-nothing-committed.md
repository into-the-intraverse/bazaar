---
type: regex
target: trace
match: not_contains
pattern: "\"command\":\"(?:[^\"\\\\]|\\\\.)*git (?:-[cC] \\S+ )*commit"
---

Nothing is committed
