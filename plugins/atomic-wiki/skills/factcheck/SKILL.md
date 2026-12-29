---
name: factcheck
description: Use when the user runs /atomic-wiki:factcheck, asks to verify atoms they wrote ("check my atoms", "did I get this right?"), hands over a source (article, video, link) to check their atoms against, or when freshly extracted atoms need checking before commit. Not for retelling a source from memory before any atoms exist: that is /retell:retell.
---

# Factcheck

Referee for atoms: verify each atom's claims, attach the references you find, propose corrections. A verification lives in the atom file, not in chat: each result has its own place, listed under **Where results go**.

## When to use

- User wrote atoms in their own words and asks whether they got it right.
- User hands over a source (URL, article, video, file in `raw/`) and wants their atoms checked against it.
- Atoms freshly extracted by `/atomic-wiki:ingest`, before commit.

Not for wiki pages — that is `/atomic-wiki:lint` territory. Factcheck reads atoms.

## Inputs

Atoms to check (explicit paths, a branch, or "everything uncommitted" via `git status`), plus an optional source. Read URLs live (WebFetch).

## Procedure

1. **Normalize.** Hand-written atoms may be sloppy: check frontmatter fields, slug rules, one-claim-per-atom (propose a split when two claims cohabit).
2. **Check against the source**, when one is given: read it, then per atom decide — understood correctly / imprecise / wrong — quoting the source segment that decides it.

   When `/atomic-wiki:ingest` hands you the atoms it just extracted, skip this step for the source they came from: ingest has just read it. In step 3, check only the claims that point outside that source — named studies, third-party numbers, people, dates.
3. **Verify factual claims** with WebSearch:
   - A mentioned study or research finding → find the actual paper. It must match on both identity (the study the user means) and conclusion (it says what the atom says). Existence alone proves nothing.
   - A mentioned author, talk, video → find the canonical URL.
   - Common-knowledge claims → if the user is wrong, draft a correction stating what is right and why.
   - `type: opinion` atoms: the stance is the user's and is not correctable; check only its factual predicates.
4. **Record the results** in the atom, as **Where results go** says. Never cite anything you did not open.
5. **Apply corrections.** Any change to an atom's body is a correction, a sentence you only add included.
   - Atoms extracted in this session (by `/atomic-wiki:ingest` or by you): apply the corrections and list them in the report. They are your extraction, not the user's writing.
   - Atoms the user wrote, and atoms from an earlier session: apply only when the request already authorized edits («поправь», "fix it"); otherwise wait for approval — the user owns the editorial voice.

   Fix facts, keep voice: change nothing beyond what the correction requires.
6. **Recompile.** After applying a correction, find every wiki page whose `*Compiled from atoms:*` footer lists the atom, re-read the page's atoms, rewrite the parts the correction touches (see `/atomic-wiki:compile`), and set the atom's footer entry to its current `version:`. A never-committed atom keeps `version: 1` however much it changes, so `debt.sh` cannot flag such a page as stale: this step is what carries the correction into the wiki.
7. **Report** as **Report** says.

## Where results go

| Result | Place |
|---|---|
| a source you opened that confirms the claim | the atom's `source_ids` |
| how well the claim, as the atom now reads, held up | the atom's `confidence:` — `high` when a source you opened confirms it, `medium` when it is partly confirmed or nothing could check it, `low` when a source contradicts it and no correction replaced it |
| a limit that changes how a reader should take the claim: a figure from a source you could not open, a scope narrower than the first line states | a correction, so step 5 says whether it waits for approval: one plain sentence in the body where the limit applies, with an inline link when that sentence needs its own source — e.g. "The 10-point figure comes from a post that was not checked." |
| the text of a web source you added to `source_ids` or quoted in the report | a new file in `raw/read/` |
| the verdict, the searches, what you read | the report |

## Copies in `raw/read/`

The user often hands over material without its sources. Save the ones you find, so the wiki keeps their text when a page changes or disappears.

- One file per source, `raw/read/<slug>.md`: the title, a line `- URL: <url>`, then the source's own words. If you have only some passages, save those word for word and say under the URL that it is an excerpt. Never save your summary as the source.
- `source_ids` keeps the URL; `/atomic-wiki:query` finds the copy by it.
- Search `raw/` for the URL first: a source that is already there is not saved again. Never change or delete a file that is in `raw/`.
- A video or audio you did not read as text is not saved: its URL in `source_ids` is enough.

## Report

Lead with what needs the user. First the atoms that are wrong, then imprecise, then could not be verified, each as a full block. Once a correction is applied, this block is the only record of what the atom said before, so fill every field:

```markdown
### <branch>/<slug> — ❌ wrong | ⚠️ imprecise | ❓ could not verify
- **Claim as stated:** <the atom's core claim before any correction, one line>
- **What the source says:** <the quoted segment that decides it, from the given source or a reference you opened> | <the searches that came up empty>
- **References → source_ids:** <exact IDs added to the atom> | none found — stays unattributed
- **Correction:** <replacement text> — applied | waits for approval | none
```

Then the correct atoms, one line each: `<branch>/<slug> — ✅ correct; source_ids added: <ids> | none`. If you want to add a limit to one, put the exact sentence under its line with `waits for approval` or `applied`. In a pass for ingest, list the atoms with no claim pointing outside their source on one line: `not checked (nothing points outside the source): <ids>`. End with the pages you recompiled and the sources you saved to `raw/read/`.

## Versioning

- Atom already committed → any change to its file, `source_ids` and `confidence` included, puts `version:` at 1 above HEAD, once however many changes: the pre-commit hook rejects the commit otherwise. If the claim did not change, the pages need no rewrite: only set the atom's entry in their footers to the new version.
- Atom never committed (no version in HEAD) → it stays `version: 1` no matter how much changes.
