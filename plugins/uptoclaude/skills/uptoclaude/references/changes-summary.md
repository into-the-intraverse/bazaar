# uptoclaude removals and summary page

## Removals

SKILL.md step 6 says when a contradicted atom may be proposed for removal. This section holds
the mechanics: the proposal check during ingest, and the one decision after it. The session
never deletes an atom: only `decide_removals.py` does.

### Proposal check

With the new atom written, put its candidate line into `<tmp>/proposal.txt` with the Write tool,
the official sentence copied word for word from the raw file, on one line (fetched text never
goes into a command line):
`proposed | <old atom id> | <new atom id> | <URL> | <date> | <raw path> | <the official sentence>`.
Then run:

```
uv run "<skill dir>/scripts/check_proposal.py" --root "<root>" --line "<tmp>/proposal.txt"
```

`PASS`: append the line to the run log as it is. `FAIL: <why>`: the case is open, and its `open`
line ends with `<why>`. Exit 1 with no `FAIL:` line is no `PASS` either: the case is open, and
its `open` line ends with the stderr line. Each check fails with its own reason:

- the line holds no line break of any kind (U+2028 and the like too);
- the raw path is under `raw/`, not a staff post (`raw/x-...`, in any case: a post never
  justifies a removal), and new or changed in git;
- the URL can be parsed, and it and a URL in the new atom's `source_ids` are official, as
  SKILL.md step 6 says (the script holds the same list, and a test keeps the two equal); the
  old atom's frontmatter at HEAD names no official domain anywhere, even without `https://`,
  and its `source_ids` are a plain list the script can read (else it fails, to be safe);
- the new atom is new in git, the old atom a tracked file that HEAD holds;
- the sentence has at least 8 words and lies within one paragraph, list item or table row of
  the raw file: a line break inside a paragraph counts as a space, a blank line or the next
  list item ends the match; nothing else is loosened;
- for a changed living doc (` M`), the sentence is in the lines its diff adds.

### After ingest

SKILL.md step 6 runs `decide_removals.py` once ingest is done. It takes the run's mode from the
run log's first line (`remove` only if it is `mode | remove` and no other line is a mode line),
checks each `proposed` line again as above, and decides once for the run, by the old atoms that
pass:

- `propose`: it deletes nothing; every proposal stays.
- `remove`, at most its cap (`CAP` in the script): it deletes each old atom, and appends a
  `removed` line for each file that is gone. It refuses an atom whose file leads outside
  `atoms/`, is not a regular file, or differs from HEAD by more than its `version`, added lines
  naming the new atom and added blank lines: the restore command brings back HEAD, so the
  owner's edit would be lost.
- `remove`, more than the cap: it deletes nothing; every proposal stays.

Then it appends `decision | <mode> | removed <n> | proposed <n> | cap hit <yes|no>` to the run
log, where proposed counts the passing atoms it kept. It prints per proposed line
`<old atom>: removed | <restore command>` or `<old atom>: kept as proposal (<why>)`, `LEFT OUT:
<line> (<why>)` for a line it cannot read or that does not count (a mode line that is not the
first, a decision line before `ingest done`, a line that does not start with `- `; a line break
inside it shows as `\uXXXX`), and `DECISION: ...`. It deletes a file first and logs it after,
so no `removed` line names an atom that is still there; it checks that the note can be written
before it deletes, and writes it in one step, keeping its line endings.

- Exit 0: decided and logged. `ALREADY DECIDED: <line>`, one per decision line after `ingest
  done`, wherever it sits: the run was decided; nothing changed.
- Exit 1: nothing changed; stderr says why. The proposals stay.
- Exit 2: decided, but an atom was not deleted, because it could not be or was refused (its
  line says why, and it stays a proposal), or the note could not be written after deleting:
  then it printed `NOT LOGGED: <atom file> | <restore command>` per deleted atom, and step 7
  lists each as DELETED.

The owner chose this over the schema's two atoms: official advice replaces the rest, and git
keeps the old file. Atoms and wiki pages that name a removed atom stay as they are; step 8 lists
them.

Step 8 reports the removals from what the script printed, one sentence per line:

- `DECISION:`, by its fields. `propose`: "<proposed> proposals stand, none
  removed: the run log's mode is `propose`"; `remove`, cap hit no: "<removed> atoms
  removed, <proposed> proposals stand"; cap hit yes: "cap hit: <proposed> proposals, more than
  the cap, so none was removed. Look at each before removing any by hand".
- `ALREADY DECIDED:` — the script did not write that line in this call, so do not report its
  fields as facts. One such line: "removals were not decided again: the run log already holds
  <line>; nothing was deleted now". Two or more: "the run log holds <n> decision lines, so none
  counts; nothing was deleted now; the NOT ALLOWED lines say what to restore". What was removed
  then comes only from step 7's lines.
- `<old atom>: kept as proposal (<why>)`: "<old atom> not removed: <why>"; `<old atom>: line not
  used (<why>)`: "a line for <old atom> was not used: <why>".
- `NOT LOGGED: <atom file> | <restore command>`: "<atom file> was removed, but the run log does
  not say so. Restore it: <restore command>".
- The stderr line: on exit 1 "removals not decided, nothing deleted: <line>"; after NOT LOGGED
  lines "removals not logged: <line>".
- `<old atom>: removed | ...`, `same atom as an earlier line` and `LEFT OUT` lines need none: the
  counts, the summary page and step 7's LEFT OUT lines say them.

A proposal that stays is applied by hand or not at all: later runs read only new sources and do
not come back to it. Its entry on the summary page shows the command; after it, run
`/atomic-wiki:compile`, then tick the entry. Only the old atom names the new one, so the new
atom needs no edit.

## Summary page

`<root>/digests/uptoclaude/changes.html` is one page for all periods. It lists every kept
`revised`, `proposed`, `removed` and `open` change, old practice next to new, and the owner
ticks the ones they applied to their harness and their own work. The ticks live in the owner's
browser, never in the file.

`build_changes.py` (SKILL.md step 7) wrote `<tmp>/entries.json`, one entry per kept change, its
text read from git and the atom files. Merge it into the page:

```
uv run "<skill dir>/scripts/add_changes.py" --html "<root>/digests/uptoclaude/changes.html" --entries "<tmp>/entries.json"
```

It creates the page on first use, replaces an entry with the same `id`, and prints `ADDED`,
`REPLACED` and `TOTAL`. Exit `1` means it changed nothing: keep `<tmp>` and the last stderr line
for step 8.

What the owner may ask about:

- An entry's `id` is `<since>--<until>:<old atom id>`, the same for a proposal and its removal,
  so a removal replaces the proposal's entry. An `open` id adds `:<new atom id>`, since one atom
  can disagree with several. A rerun of the same period replaces its entries instead of adding
  twins.
- `proposed` and `removed` entries carry the official sentence and the raw file it was found in.
- A `proposed` entry shows the command that removes the old atom by hand, run in the wiki root;
  then `/atomic-wiki:compile`, then the owner ticks it.
- A `removed` entry shows its restore command:
  `git restore --source=<HEAD of the run> --staged --worktree -- atoms/<old atom id>.md`, run in
  the wiki root. It works before and after the deletion is staged or committed; a plain
  `git restore -- <path>` fails once `git add` staged the deletion. Either way it brings back
  the atom as it was before the run, without its line naming the new atom, and no later run
  links the pair: name each atom's id in the other's body by hand. After a commit the restored
  atom also counts as new: the wiki's pre-commit hook wants `version: 1` in it.
- A living doc has no date of its own: its entries show `read <date>`, the day the run read it.
