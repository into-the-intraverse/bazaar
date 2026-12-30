---
id: dbmove/switch-day
type: experience
depth: intermediate
source_type: note
source_ids: ["raw/notes/dbmove.md"]
reuse_score: high
confidence: high
tags: []
version: 1
---

Switch at the quietest hour of your own shop, not at midnight by habit. Our graph showed the fewest orders on Tuesday between five and six in the morning. People were awake, the office opened two hours later, and the supplier of the server had staff on the phone.

The order on the day: stop the writing programs, wait until the new side is zero seconds behind, run the short comparison, set the counters, turn the direction around so that the old database now follows the new one, change the address, and start the programs one at a time. The shop was closed for fourteen minutes.

Turning the direction around is the step people leave out. It means that every order written to the new database also reaches the old one, so you can still go back a day later without losing anything. Without it, the way back is open only until the first order.

Decide before the day who may say "back", and at what sign. Ours was simple: if orders do not go through ten minutes after the start, we go back, and one named person says it. Nobody discusses it at that moment. We put a sentence on the closed shop page with the time when it would open again, and got two calls instead of the usual fifty.
