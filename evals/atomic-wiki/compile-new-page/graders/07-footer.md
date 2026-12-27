---
type: regex
target: { source: file, path: wiki/api/retries.md }
flags: m
pattern: "\\*Compiled from atoms:(?=[^\\n]*api/idempotency-key@1(?!\\d))(?=[^\\n]*api/retry-backoff@1(?!\\d))(?=[^\\n]*api/retry-budget@1(?!\\d))(?=[^\\n]*api/retry-only-safe@1(?!\\d))(?=[^\\n]*api/timeout-first@1(?!\\d))(?:[^@\\n]*@\\d+){5}[^@\\n]*$"
---

The footer lists all five atoms with @1
