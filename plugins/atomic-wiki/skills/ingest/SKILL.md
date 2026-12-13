---
name: ingest
description: Extract knowledge atoms from raw source material. Use when the user runs /atomic-wiki:ingest, or when new files appear in raw/ and the user asks you to process them.
---

# Ingest

Read raw material from `raw/` (or any path the user names), classify each segment as `extract` / `skip` / `deferred`, and write the `extract` segments as atoms under `atoms/<branch>/`.

## When to use

- User runs `/atomic-wiki:ingest <file-or-folder>`.
- User drops new material into `raw/` and asks you to process it.
- During the lifecycle of any operation that produces new knowledge worth retaining (e.g., a Query that surfaces a synthesis the user wants captured).

Not for checking atoms the user already wrote about a source — that is `/atomic-wiki:factcheck` with the source as input. Do not re-extract what the user has written themselves.

## Procedure

1. **Read the source.** Treat `raw/` as read-only. Never write back into it.
2. **Classify each segment.** Per segment, mark:
   - **extract** — contains a knowledge point, view, experience, or method that stands alone. Even out of original context, this segment has teaching or reference value.
   - **skip** — pure social interaction, restating others' views, filler agreement, action items, unannotated news restatement, time-sensitive ephemera, pure emotion.
   - **deferred** — potentially valuable but uncertain, or requires surrounding context to understand. Skip in the first pass; revisit after the full batch.
3. **Extract atoms.** For each `extract` segment:
   - Search `atoms/` before writing — the same claim from a second source is a link, not a new atom. See **Existing atoms** below.
   - One atom equals one claim. If a passage contains two views, and removing one leaves the other intact, split into two atoms.
   - Refine, don't copy. Strip filler from the source; preserve the author's voice and stance.
   - Place atoms under the matching `atoms/<branch>/` folder.
   - If no branch fits, list the segment as a deferred candidate and surface it to the user. See the branch-design criteria below — **do not create a new branch without user approval.**
4. **Write the atom file.** Use the frontmatter format below. New atoms get `version: 1`.

## Existing atoms — merge before you write

Knowledge arrives from many people over time, and a claim already held by the wiki should gain a
source, not a twin. Before writing any atom, search `atoms/` for one already making that claim —
by the claim's distinctive terms, by slug words, by `tags`.

| What you find | What to do |
|---|---|
| an atom with the same claim, new source agrees | append the new id to its `source_ids`; extend the body only where the new source adds mechanism, evidence or a figure the atom lacks; bump `version` |
| an atom on the same topic, different claim | write the new atom; give both the same tag so they surface together |
| an atom whose claim the new source **contradicts** | write the new atom — one atom carries one claim, and a contradiction is two. Name the other atom's `id` in each body so the disagreement is readable from either side, and tag both alike |
| nothing | write the new atom |

A claim three sources confirm is stronger than the same claim written three times; a claim sources
dispute is worth more than either side alone. Both are lost when the second source quietly becomes
a duplicate atom.

Version: an atom you extend was committed in an earlier session, so `version` goes up by 1. An atom
written earlier in *this* ingest run has never been committed and stays at `version: 1`.

## Atom body

The first line states the claim. Everything after it must earn its place — mechanism, evidence,
numbers, caveats, a worked example, the opposing case. The common defect is a body that
re-announces the claim before adding anything.

| The body | Fix |
|---|---|
| adds nothing the first line lacks | delete it; expand the first line into one tight brief instead |
| restates the claim, then adds substance | delete the restating paragraph, keep the substance |

A one-paragraph atom is a finished atom. Length is not a quality signal — an atom that says its
piece in twenty words beats the same claim padded to a hundred.

Before — the lead, then the lead again in bullets:

```markdown
Don't drink coffee for the first 90-120 minutes after waking, and stop caffeine by 14:00-16:00.

- **Morning:** delay coffee 90-120 minutes after waking — this avoids the afternoon crash.
- **Afternoon:** no caffeine after 14:00-16:00. Even when you feel fine, it wrecks sleep
  architecture.
```

After — one brief, carrying every fact the original had:

```markdown
Don't drink coffee for the first 90–120 minutes after waking — that is what prevents the
afternoon crash — and stop caffeine by 14:00–16:00: even when you feel fine, it wrecks sleep
architecture.
```

A closing `> Source:` quote follows the same rule: it carries what `source_ids` cannot — a
memorable phrasing, an attribution, a figure. A quote that paraphrases the first line is a third
copy of the claim.

## Atom frontmatter

```yaml
---
id: <branch>/<descriptive-slug>
type: explanation | opinion | tutorial | myth-busting | case-study | comparison
depth: beginner | intermediate | advanced
source_type: post | reply | thread | transcript | article | note | screenshot | audio | video
source_ids: ["<stable-id-or-url>"]
reuse_score: high | medium | low
confidence: high | medium | low
tags: []
version: 1
---
```

Use exactly these fields. `source_ids` makes the atom auditable: an atom without it cannot be traced to its source. `confidence` is how well the claim holds up as far as you can tell from the source; `/atomic-wiki:factcheck` updates it after checking.

## Images in sources

Sources may carry images — keyframes woven into a video transcript, screenshots beside a note.
An image belongs to the segment it appears in:

- If the image anchors the segment's claim (a chart, diagram, slide, table, code screenshot),
  the atom **embeds it**: `![<alt>](../../raw/<path-to-image>)`. Atoms live two levels below the
  repo root, so the prefix is always `../../raw/`. Reference the file where it lives — `raw/`
  being read-only means you never *write* there; linking to it is the intended use.
- If the text stands alone without the image, leave the image out.
- For video sources, anchor `source_ids` to the moment: append the segment's timestamp to the
  URL, e.g. `["https://www.youtube.com/watch?v=ID&t=252"]` for a claim made at 04:12. Write the
  URL byte-for-byte with a plain `&` — never HTML-escape it to `&amp;`.

## Filename

`atoms/<branch>/<slug>.md` — all lowercase, hyphens only, 3–6 words. No date prefix. Slug must be unique within the branch and must match the `id:` field.

## After ingest

1. Run the `/atomic-wiki:factcheck` pass over the freshly extracted atoms. It does not re-read the source you just extracted them from: it checks the claims that point outside it (named studies, third-party numbers, people, dates), attaches references, and applies its corrections to these atoms itself.
2. Report to the user, in this order:
   - what needs their decision: new-branch proposals, segments that fit no branch, deferred candidates;
   - factcheck's findings on atoms that are wrong, imprecise or unverifiable, and the corrections it applied;
   - how many atoms you extracted and which branches received them.
3. The user reviews the batch. Commit only after they approve it. The pre-commit hook will enforce `version: 1` on new atoms.

## Branch-design criteria

Add a new branch only when ALL four of the following hold:

1. **Independence** — the topic doesn't fit cleanly under any existing branch.
2. **Scale** — you expect 5+ atoms in this branch.
3. **Clear boundary** — you can state in one paragraph what belongs and what doesn't.
4. **Teaching independence** — the branch could anchor a 30-minute talk on its own.

If only 1–2 atoms fit a candidate topic, use `tags` instead of creating a new branch. Still require user approval before creating any branch.

See `${CLAUDE_PLUGIN_ROOT}/reference/SCHEMA.md` and `${CLAUDE_PLUGIN_ROOT}/METHODOLOGY.md` (Phase 2 + Phase 3) for the full reasoning.
