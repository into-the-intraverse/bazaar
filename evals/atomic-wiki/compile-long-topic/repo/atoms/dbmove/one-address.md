---
id: dbmove/one-address
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/dbmove.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

Give all programs one address for the database before you move it, and make it a name, not a number. Four of our programs had the number of the server in the code, and each needed a new release only to point somewhere else. We made those releases a month before the switch, while the name still led to the old server. Nothing changed for anybody, and on the day itself there was one place to edit instead of eleven.

A name has a trap: programs and machines remember where it led. Ours was remembered for a day. We lowered this to one minute a week before the switch and put it back afterwards. Two old programs ignored the minute and kept the first answer until they were restarted, so "restart" is a step on the list for each program, even where it should not be necessary.

Give the new side its own passwords. We created one account for each program, with only the rights that it needs, instead of the one account that all of them had shared for years. This showed at once which program was slow or wrong, because each connection had a name. It also meant that a forgotten program could not get to the new side by accident, and failed loudly instead.

Test each address with a real login from the machine where the program runs. Twice the door between two networks was closed, and from our own desks everything had looked fine.
