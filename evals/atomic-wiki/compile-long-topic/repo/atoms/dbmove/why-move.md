---
id: dbmove/why-move
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/dbmove.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

Move a database only when the old one blocks something you can name. Ours was a single server that ran out of disk every spring, and each time somebody deleted old exports by hand at night. We wrote down three things the new database had to give us: disk that grows without a visit to the server room, a copy in a second building, and an upgrade that does not need a free Sunday. Everything else was a wish and stayed off the list.

The list mattered later more than at the start. Halfway through, two people wanted to change the table layout as well, because "we are touching it anyway". The list said no: a new layout solved none of the three problems, and it would have made every comparison between the old and the new side harder. The layout change was done four months after the move, on its own, and took a week.

If you cannot name what the old database blocks, stay. A move costs weeks in which nothing new reaches the users, and "the new one is more modern" does not pay for that. We also set a date to give up: if the copy did not keep up with the live writes by the end of March, we would buy a larger disk and stop.
