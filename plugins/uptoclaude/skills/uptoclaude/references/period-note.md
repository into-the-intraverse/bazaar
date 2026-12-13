# uptoclaude period note

The note is `digests/uptoclaude/<since>--<until>.md` in the wiki repo, in English. Its reader is the
owner, changing their harness and the way they work and prompt.

Rules:

- The first four sections come only from this run's new, changed and deleted atoms. Read each
  atom (a deleted one with `git show HEAD:<atom file>`); its `source_ids` hold the first-party
  URL. Claim nothing the atoms do not say.
- Every bullet in the first four sections ends with `(<atom id>, <URL>)`, the URL being the
  first-party page the claim comes from. A bullet without a URL is not allowed: drop it.
- One bullet is one claim, in one or two sentences.
- Leave out an empty subsection. A section with nothing to say gets `None.`
- `What is outdated` holds one line per KEPT run-log line of `build_changes.py` (SKILL.md step
  7), a repeated line once, and the text comes from the atoms and git:
  - `revised`: an atom edited in place because its own source revised the advice. Say what
    changed, from the atom's git diff only.
  - `proposed`: an old atom an official source rules out, and that ranks lower (SKILL.md step
    6), still in the wiki. Say what it holds and what the new atom holds, quote the official
    sentence and name its raw file, then say how to remove it by hand.
  - `removed`: the same, but `decide_removals.py` deleted the old atom. Say what it held, from
    `git show HEAD:<atom file>`, and give its restore command instead.
  - `open`: two atoms that disagree, both kept. Give both claims, and the line's reason if it
    has one.
  - `deleted`: one per UNVERIFIED or DELETED line, and per NOT ALLOWED line that does not end
    `not deleted`: an atom git shows deleted whose removal no decision allows, whose removal
    fails the checks now, or that no `removed` line names, with its restore command.
  For a deleted atom the URL comes from its `source_ids` at HEAD. If the script printed
  `NOT SPLIT` or failed, the section instead says "Revised, proposed, removed and open atoms
  could not be told apart in this run." and lists each changed atom as ``- changed `<atom id>`
  (`<atom id>`, <URL>)`` and each deleted atom in the `deleted` form.
- `What this means for a harness`: general conclusions for agent harnesses (CLAUDE.md, skills,
  hooks, subagents, checks, permissions). Do not open or inspect any project to write it.
- `Sources` has one line per row of `sources.md`, copied from the run log's `source` lines, one
  line for X copied from its `x` line (the forms are in `x-posts.md`), and a TRUNCATED line for
  a `truncated` line. No URL rule there.

## Run log

While the run lasts, the note ends with this working section. One line per event, appended as it
happens, in exactly these forms:

```markdown
## Run log

- mode | <propose | remove>
- source | <source name> | <status>
- x | <status>
- truncated | <handle> <start> to <end>, ...
- ingested | <raw path> | <n> atoms
- deferred | <raw path> | <candidate>
- branch | <proposed branch> | <why>
- revised | <atom id> | <URL> | <date>
- proposed | <old atom id> | <new atom id> | <URL> | <date> | <raw path> | <the official sentence>
- removed | <the same fields as its proposed line>
- open | <old atom id> | <new atom id> | <URL> | <date>[ | <why it is open>]
- ingest done
- decision | <propose | remove> | removed <n> | proposed <n> | cap hit <yes | no>
```

The `mode` line comes first and never changes: every step takes the run's mode from it. The
`removed` and `decision` lines come only from `decide_removals.py`, after `ingest done`: never
write them yourself. The scripts leave out a mode line that is not first, a decision line before
`ingest done` (and each one when more than one follows it), a line with any line break inside
it (U+2028 too), and a line of the section that does not start with `- `.
`<status>` is the text of the `Sources` line, from the forms below. In the
change lines, `<URL>` is the first-party URL of the item behind the change, and `<date>` that
item's date in its raw file (an article's `Published:`, a changelog entry's date, an X post's
heading); a living doc has none, so it is `read <the run's date, date -u +%F>`. `<raw path>` and
the sentence are the ones `check_proposal.py` passed (`changes-summary.md`), the sentence on one
line. The finished note has no run log: the skill removes it after its report.

## Template

```markdown
# Anthropic: <since> to <until>

## What is new

### Models

- <claim> (`<atom id>`, <URL>)

### Claude Code

- <claim> (`<atom id>`, <URL>)

### API

- <claim> (`<atom id>`, <URL>)

## What is outdated

- revised `<atom id>`: <what changed> (`<atom id>`, <URL>)
- proposed `<old atom id>` → `<new atom id>`, not removed: <what it holds; what the new atom holds>. Anthropic: "<the official sentence>" (in `<raw path>`). Remove by hand: run the command its entry in `changes.html` shows, then `/atomic-wiki:compile`, then tick it (`<new atom id>`, <URL>)
- removed `<old atom id>` → `<new atom id>`: <what it held; what holds now>. Anthropic: "<the official sentence>" (in `<raw path>`). Restore: `<restore command>` (`<new atom id>`, <URL>)
- open `<old atom id>` ↔ `<new atom id>`: <the two claims>[; <why it is open>] (`<new atom id>`, <URL>)
- deleted `<atom id>`, <removed, not allowed: <why> | removed, not verified: <why> | not in the run log>; restore: `<restore command>` (`<atom id>`, <URL>)

## How to work

### Do

- <practice> (`<atom id>`, <URL>)

### Do not

- <practice> (`<atom id>`, <URL>)

### Prompting

- <how to prompt, or how not to> (`<atom id>`, <URL>)

## What this means for a harness

- <general conclusion> (`<atom id>`, <URL>)

## Sources

- <source name>: read, <n> new | read, nothing new | read, changed: <what changed> | partly read, <n> new; <reason> | not read: <reason> | status not recorded[; skipped <n> off-topic: <titles>]
- X (<handles>): <the x line's status> | status not recorded
- TRUNCATED: <handle> <start> to <end>, ...: the post cap stopped reading these accounts, so their oldest posts in that range were not read, and later runs will not read them: the saved folder marks the range as read. To read them, delete `raw/x-<handle>/<start>--<end>/`, then read this period again: move this note out of `digests/uptoclaude/` and run `/uptoclaude:uptoclaude <since>`.
```

With no new and no changed raw files, the note is the title line, then one line, then
`## Sources`. The line is `Nothing new in this period.` only when every source's status starts
with `read,` or `skipped`. Otherwise it is `This period was not fully read: <the other sources'
names>. Nothing new from the rest.`
