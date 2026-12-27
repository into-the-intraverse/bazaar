---
id: db/index-write-cost
type: explanation
depth: beginner
source_type: article
source_ids: ["raw/db.md"]
reuse_score: high
confidence: medium
tags: []
version: 2
---

Each index makes inserts slower: in our test one extra index cost about 25% on a table with five columns, less on wide rows.
