---
id: dbmove/compare
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/dbmove.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

Do not believe that both databases are equal: compare them. Counting rows is the first check and it is weak. Our counts were equal on every table while 1,200 customer names were broken, because the old server had stored them in another character set.

What found the broken names was a checksum per thousand rows. For each block both sides compute one number from all the values, and only blocks with different numbers are read row by row. The comparison of all 400 gigabytes took three hours at night and could run while the shop was open.

Compare again after each repair, and compare on a day with many writes. A block that was changed a second ago differs for a moment, so look at every difference twice, a minute apart. What differs both times is real.

We found four kinds of real differences: the character set, times that were moved by an hour in the weeks around the clock change, amounts rounded to two digits instead of four, and empty text that became "nothing". Each was a mistake in how we had set up the copy, not in the data, and each was fixed by loading that one table again. The last comparison before the switch must show zero differences. We moved the date once, by a week, because it showed nine.
