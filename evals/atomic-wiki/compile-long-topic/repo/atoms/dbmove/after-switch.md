---
id: dbmove/after-switch
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/dbmove.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

The first week after the switch belongs to the move, so plan nothing else for it. We looked at three numbers every morning: the slowest pages, the number of failed orders, and how far the old database was behind the new one.

On the second day one page took nine seconds. The old database had chosen a good way to read two tables together, and the new one chose another. An index on two columns fixed it. On the fourth day the disk grew by thirty gigabytes in one night, because the cleaning of old row versions was set for a much smaller database. Neither had shown up in a rehearsal, because a rehearsal has no real visitors.

Write to everyone who owns a program on the list and ask whether it works, by name. Silence is not a yes. Accounting had found that their spreadsheet no longer opened and had waited three days for somebody to notice.

Keep a page with everything that was strange in this week, even when it went away by itself. Two of our entries came back a month later, and the page saved us from searching twice. After seven days without a failed order caused by the move we told the company that it was finished.
