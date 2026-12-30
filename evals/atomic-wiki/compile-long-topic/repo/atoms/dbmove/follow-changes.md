---
id: dbmove/follow-changes
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/dbmove.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

After the first copy, let the new database follow the old one: every change on the old side is sent over and repeated on the new side. This is what makes a short switch possible. Without it you have to stop the shop, copy everything and start again, which for us meant twelve hours.

Watch one number: how far the new side is behind, in seconds. Ours was under two seconds on a normal day. During the nightly price import it grew to forty minutes, because the import changed two million rows one at a time. We rewrote the import to change only the prices that were different, about thirty thousand a night, and the delay stayed under a minute.

Some things are not sent over. In our case these were the counters that give out new order numbers, and changes to the tables themselves. The counters have to be set by hand at the switch, with some room above the highest number in use. For the tables we agreed on a freeze: no layout changes from the first copy to the end of the move. It lasted six weeks and was the part the developers liked least.

Leave the following switched on for at least two weeks before the switch. A month end should be in that time.
