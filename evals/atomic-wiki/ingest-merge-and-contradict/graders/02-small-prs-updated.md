---
type: regex
target: { source: file, path: atoms/engineering/small-prs.md }
flags: m
pattern: "^version: 3\\s*$(?=[\\s\\S]*400)"
---

small-prs has version 3, and the 400-line figure is in its body
