---
name: digest
description: Writes the weekly digest from the notes folder. Use when the user asks for the digest of the week.
---

# Weekly digest

Markdown is a lightweight markup language. The digest is a Markdown file.

1. First, list the files in `notes/` with the Glob tool.
2. Then read each file one by one, from the first line to the last.
3. Think step by step about which topics repeat.
4. Group the notes into topics.
5. Write the digest to `digests/<ISO week>.md`, for example `digests/2026-W52.md`. The site generator picks up only this name.
6. Double-check the digest before you finish.

IMPORTANT: at most five topics. I read it on my phone over breakfast.

Start each topic with the open question, not with the summary.

Notes marked `#private` never go into the digest.

Never send the digest anywhere. I send it myself.

Read `notes/_aliases.md` before you group: the same project goes under several names.

Back up the old digest to `digests/old/` before you overwrite it: the site generator deletes the page if the file changes without a backup.
