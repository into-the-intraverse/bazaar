---
id: dbmove/retire-old
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/dbmove.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

Keep the old database for thirty days, then really switch it off. For the first two weeks ours still followed the new one and was the way back. After that we cut the connection and made it read-only, so that it could answer questions about how something had been, and nothing could be written to it by mistake.

Read-only also finds the forgotten programs. On the day after we had made it so, the script on the laptop failed: it had been writing to the old side for two weeks, and forty rows had to be carried over by hand. Check the connection log of the old server once a day in this time. When it has been empty for ten days, nobody needs it.

Before the end take one last backup, restore it somewhere to see that it opens, and note next to it which version of the database program can read it. We keep it for ten years because of the tax office.

Then switch off the server, delete its address, take it out of the monitoring and cancel the contract. We forgot the last one and paid for four more months. A server that is "off soon" costs money, gets no updates, and somebody will connect to it again.
