---
id: dbmove/inventory
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/dbmove.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

Before you move a database, list everything that talks to it, and find that list in the connection log, not in people's heads. The team named six programs. The log of one month showed eleven: a report that ran on the first of the month, a door-lock system that read the staff table, a spreadsheet in accounting, an old test server nobody had switched off, and a script on a laptop.

A month is the minimum, because monthly jobs are the ones everybody forgets. We kept the log for five weeks and still missed a yearly stock count, which failed in January and was fixed within an hour, since by then we knew where to look.

For each program write down four facts: who owns it, whether it only reads or also writes, how it learns the address of the database, and what happens if it stands still for ten minutes. The third fact decides most of the work. Seven of our eleven programs had the address in a settings file. Four had it in the code, and those four took longer than the seven together. The fourth fact decides the order: programs that can wait go first, and the shop goes last.
