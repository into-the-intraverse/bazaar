# Database indexes

> When an index helps a query and what it costs on writes.

An index turns a full scan into a short lookup. Each index slows every insert by about 10%.

For safety before you change one, see [[ops/backups]].

---
*Compiled from atoms: db/index-lookup@1, db/index-write-cost@1*
