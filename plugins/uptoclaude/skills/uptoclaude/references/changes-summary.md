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
its `open` line ends with the stderr line.

Each check fails with its own reason. Pick the sentence so that it passes: it has
at least 8 words and lies within one paragraph, list item or table row of the raw file (a line
break inside a paragraph counts as a space); for a changed living doc it is in the lines its
diff adds. The raw path is never a staff post (`raw/x-...`): a post never justifies a removal.

### After ingest

SKILL.md step 6 runs `decide_removals.py` once ingest is done. It takes the run's mode from the
run log's first line (`remove` only if it is `mode | remove` and no other line is a mode line),
checks each `proposed` line again as above, and decides once for the run, by the old atoms that
pass:

- `propose`: it deletes nothing; every proposal stays.
- `remove`, at most its cap (`CAP` in the script): it deletes each old atom, and appends a
  `removed` line for each file that is gone. It refuses an atom the owner edited beyond the
  run's own change: the restore command brings back HEAD, so their edit would be lost.
- `remove`, more than the cap: it deletes nothing; every proposal stays.

Then it appends one `decision` line to the run log. What it prints and its exit codes, and what
each means for the note and the report, are in the table "Script output" in `period-note.md`.

The owner chose this over the schema's two atoms: official advice replaces the rest, and git
keeps the old file. Atoms and wiki pages that name a removed atom stay as they are; step 8 lists
them.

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

It creates the page on first use and replaces an entry with the same `id`. What it prints, and
its exit 1, are in the table "Script output" in `period-note.md`.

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
