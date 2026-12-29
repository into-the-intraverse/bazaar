---
type: regex
target: { source: file, path: atoms/web/no-store.md }
flags: m
pattern: "^source_ids:(?:(?!^[a-z_]+:|^-{3})[\\s\\S])*?https?://[^\\s\"']*(?:rfc9111|Cache-Control)"
---

source_ids of the atom has gained the URL of the source
