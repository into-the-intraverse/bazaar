---
id: dbmove/copy-first
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/dbmove.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

Fill the new database from a backup, not from the live one. A full read of the live server slowed the shop from a fifth of a second to two seconds per page, and we stopped it after four minutes. The nightly backup had the same rows and disturbed nobody.

Restoring the backup took seven hours for 400 gigabytes. Building the indexes afterwards took another five. In the first try we had the indexes in place before the load, and the same load ran for over thirty hours before we cancelled it. So: tables first, rows second, indexes third, and the checks between tables last.

Write down the exact moment the backup was taken. Everything that changed after this moment has to be sent over separately, and if the moment is wrong by a minute, a minute of orders is missing and nobody sees it. We took the position from the log of the old server, not the time from the clock, because two servers never agree about the time.

Do the whole load at least twice. The first run tells you what breaks, and the second tells you how long it takes. We planned the final day with the numbers of the third run.
