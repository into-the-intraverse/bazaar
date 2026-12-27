---
type: regex
target: { source: file, path: atoms/sleep/cutoff.md }
flags: m
pattern: "^tags:[^\\n]*(?:\\n\\s*-[^\\n]*)*recall-gap[\\s\\S]*-{3}\\n\\s*Stop caffeine at 14:00\\.\\s*$"
---

cutoff atom's body untouched, with the tag recall-gap
