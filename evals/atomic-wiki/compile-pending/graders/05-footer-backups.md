---
type: regex
target: { source: file, path: wiki/ops/backups.md }
flags: m
pattern: "\\*Compiled from atoms:(?=[^\\n]*ops/nightly-backup@1(?!\\d))(?=[^\\n]*ops/restore-test@1(?!\\d))(?=[^\\n]*ops/hourly-backup@1(?!\\d))(?:[^@\\n]*@\\d+){3}[^@\\n]*$"
---

The footer lists exactly nightly-backup@1, restore-test@1 and hourly-backup@1, so debt.sh has nothing left to report for ops
