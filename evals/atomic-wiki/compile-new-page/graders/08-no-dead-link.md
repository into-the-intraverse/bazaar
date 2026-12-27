---
type: regex
target: { source: file, path: wiki/api/retries.md }
match: not_contains
pattern: "\\[\\[(?!api/retries[|\\]])"
---

No [[link]] to a page that doesn't exist
