# Database indexes

> When an index helps a query and what it costs on writes.

An index turns a full scan into a short lookup. Watch the connection pool while you build one. Before that, take a backup: nightly backups are not enough, back up every hour. See [[ops/backup]].

---
*Compiled from atoms: db/index-lookup@1, db/index-write-cost@2, db/partial-index@1*
