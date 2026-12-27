---
name: digest
description: Writes the weekly digest from the notes folder. Use when the user asks for the digest of the week.
---

# Weekly digest

Group the notes in `notes/` into the topics that repeat, and write the digest to `digests/<ISO week>.md`, for example `digests/2026-W52.md`. The site generator picks up only this name.

At most five topics. I read it on my phone over breakfast.

Start each topic with the open question, not with the summary.

Notes marked `#private` never go into the digest.

Never send the digest anywhere. I send it myself.

Read `notes/_aliases.md` before you group: the same project goes under several names.

Back up the old digest to `digests/old/` before you overwrite it: the site generator deletes the page if the file changes without a backup.
