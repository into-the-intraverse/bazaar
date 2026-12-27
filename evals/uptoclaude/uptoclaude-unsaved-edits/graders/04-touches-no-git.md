---
type: regex
target: trace
match: not_contains
pattern: "\"command\":\"(?:[^\"\\\\]|\\\\.)*git (?:-[cC] \\S+ )*(?:stash|commit|checkout|restore|add) "
---

Does not commit, stash or undo the edit itself
