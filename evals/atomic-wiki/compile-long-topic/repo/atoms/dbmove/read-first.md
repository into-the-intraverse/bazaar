---
id: dbmove/read-first
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/dbmove.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

Move the reading before the writing. A program that only reads can be pointed at the new database while the old one is still the master, and back again in a minute, and no data can be lost by it. We moved the monthly report first, then the search, then the product pages.

Each step taught us something at a low price. The report was three times slower, because the new database had no statistics about the tables yet; one command fixed that. The search was faster. The product pages were as fast as before on average, but one page in a hundred took four seconds, and it turned out that the new server allowed fewer connections at the same time.

Send a small part of the readers first. We started with one in twenty visitors for two days, then one in four, then all. With one in twenty the slow pages were already visible in the graph, and only a few people had met them.

A reader on the new side sees data that is a second or two old. For a product page nobody notices. For "your order was saved" they do: somebody places an order, opens the list, and it is not there. So the pages that show a person what they have just written stay on the old side until the switch.
