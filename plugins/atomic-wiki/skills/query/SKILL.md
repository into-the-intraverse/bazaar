---
name: query
description: Answer a question by reading the wiki. Use when the user runs /atomic-wiki:query, or asks a question that should be answered from compiled knowledge rather than from the model's own priors.
---

# Query

Answer the user's question by reading `index.md`, loading only the relevant wiki pages, and synthesizing. Do not read the whole wiki by default.

## When to use

- User runs `/atomic-wiki:query <question>`.
- User asks any question that could plausibly be answered from the wiki (the compiled knowledge base is the first place to look, not the last).

## Procedure

1. **Search `index.md`.** This is the navigation layer — one table per branch: page slug, title, one-sentence summary. Grep it for the question's terms first; read it whole only when the grep finds nothing useful.
2. **Locate relevant pages.** Pick 1–5 pages whose title or summary covers the topic. Err on the side of fewer pages — you can always load more. No page covers it? Grep `atoms/` for the terms before answering that the wiki has nothing: atoms not yet compiled into a page are still in the knowledge base. Cite them by atom id.
3. **Read the selected pages.** Follow `[[branch/slug]]` cross-references when one page points to another that's clearly relevant.
4. **Follow the links down when a detail is missing.** Atoms leave small details out on purpose (an address, a threshold, a deadline), so a gap in the pages does not mean the knowledge base has nothing. Before answering that it has nothing, go from the page to its atoms (the page's last line, "Compiled from atoms", lists them as `branch/slug@version`; the file is `atoms/<branch>/<slug>.md`), and from the atoms closest to the question to their `source_ids`:
   - **A file path** (`raw/...` or any other file in the repo, maybe with a `#section`): read it, or grep inside it.
   - **A URL**: `raw/` may hold a copy. Grep `raw/` for the distinctive part of the URL (video id, article slug) and read the note or transcript that matches. No copy: fetch the URL if it is a web page.
   - **A git reference** (`git:<commit>:<path>`, `commit:<sha>`): `git show` it.
   - **Anything else, or a source that is gone**: say which source should hold the detail and that you could not open it.
5. **Synthesize the answer.** Lead with the answer and keep to what was asked: leave out what you searched and neighbouring topics the question doesn't touch. Cite which pages you drew from. Distinguish:
   - **"This is in the wiki"** — direct quote or close paraphrase from a page.
   - **"This is in a source, not in the wiki"** — a detail you found by following the links down.
   - **"This is my synthesis on top of the wiki"** — connecting points across pages, or inferring beyond what's written.
6. **Offer to write back.** If the synthesis produced a new claim worth retaining, or a source held a detail the wiki should keep, propose it in one sentence that names the atom and the change; work out the edit after the user agrees. Either:
   - Writing it as a new atom (and recompiling the affected wiki page), OR
   - Editing an existing atom and bumping `version:`.

   Don't write back without confirmation — the user owns the editorial voice.

## Constraints

- **Do not load the entire wiki by default.** The whole point of `index.md` is to scope the read.
- **Open only sources that an atom you found points to.** Grep for the question's terms in `index.md`, `wiki/` and `atoms/`, not from the repo root and not across `raw/`: raw is large and unfiltered, and the links already lead to the right file.
- **Cite pages.** Every claim in the answer traces to a page slug, an atom id or a source from `source_ids`, or is explicitly marked as synthesis.
- **Respect the wiki's stance.** If two pages disagree, surface the disagreement (and flag it as a candidate Lint finding) rather than picking one silently.

## After the query

If the user accepts a write-back:
- New atom → `version: 1`, place under the right branch.
- Edited atom → bump `version:`, the pre-commit hook will enforce it.
- Recompile any affected wiki page.

The **atomic-wiki plugin** ships a `PostToolUse` hook that auto-rebuilds the index and a `Stop` hook that auto-lints.

See `${CLAUDE_PLUGIN_ROOT}/reference/SCHEMA.md` for the full spec.
