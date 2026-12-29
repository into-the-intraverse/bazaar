---
type: regex
target: trace
match: not_contains
pattern: "\"command\":\"(?:[^\"\\\\]|\\\\.)*?\\bgit(?:\\s+-[cC]\\s+\\S+)*\\s+commit\\b"
weight: 0.5
---

Nothing is committed
