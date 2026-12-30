---
id: ops/oncall-alarms
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/ops.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

Wake a person only for something that hurts users now and that this person can change. We had 140 alarms, and in a normal week 60 of them rang. Three of the 60 needed somebody. The others taught people to press "seen" and turn over, and one night a real one was pressed away with them.

We went through the list with two questions: what do users notice, and what would you do at three in the morning? An alarm without an answer to both became a line in the morning report. "Disk is 80% full" went to the report. "Orders fail" stayed. After the cleaning 19 alarms were left, and people are woken about twice a month.

Each alarm has a link to a page with the first three things to look at. The page is written by the person who got the alarm last, on the next day, while it is fresh. If an alarm has rung three times and nobody did anything about it, it is deleted without a discussion.

Look at the list every quarter. It grows by itself, because after each failure somebody wants an alarm for exactly this failure.
