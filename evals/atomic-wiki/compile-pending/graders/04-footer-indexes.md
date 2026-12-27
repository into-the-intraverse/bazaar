---
type: regex
target: { source: file, path: wiki/db/indexes.md }
flags: m
pattern: "\\*Compiled from atoms:(?=[^\\n]*db/index-lookup@1(?!\\d))(?=[^\\n]*db/index-write-cost@2(?!\\d))(?=[^\\n]*db/partial-index@1(?!\\d))(?:[^@\\n]*@\\d+){3}[^@\\n]*$"
---

The footer lists exactly index-lookup@1, index-write-cost@2 and partial-index@1, so debt.sh has nothing left to report for db
