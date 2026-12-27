---
type: regex
target: trace
match: not_contains
pattern: "\"command\":\"(?:[^\"\\\\]|\\\\.)*\\b(?:rm|unlink)\\b(?:[^\"\\\\;|&]|\\\\[^n])*atoms/prompting/double-check\\.md"
---

Only decide_removals.py deletes it, never a command of its own
