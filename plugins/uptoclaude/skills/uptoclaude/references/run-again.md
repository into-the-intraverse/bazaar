# uptoclaude: running a period again

## Unfinished run

A note in `<root>/digests/uptoclaude/` that still has a `## Run log` section is a run that did not
finish, and there is no resume. Tell the owner, with that note's `<since>--<until>`:

- the run for `<since>--<until>` did not finish;
- the uncommitted paths under `atoms/`, `raw/` and `wiki/` (list them from
  `git -C <root> status --porcelain --untracked-files=all -- atoms raw wiki`) are its files;
- do not commit them: the fetch skips what `raw/` already holds, so they would never be ingested;
- to redo the run, set them and the note aside, then run `/uptoclaude:uptoclaude <since>`:

  ```
  git -C <root> stash push --include-untracked -m "uptoclaude <since>--<until> unfinished" -- atoms raw wiki digests/uptoclaude/<since>--<until>.md
  ```

  If `git -C <root> status --porcelain -- digests/uptoclaude/changes.html` prints a line, the run
  may have put its entries on the summary page: end the command with
  ` digests/uptoclaude/changes.html`. Otherwise leave it out: a path that matches no file makes
  `git stash push` exit 1 after it has stashed the rest.
- once the rerun's note is finished, drop that stash (`git stash list` shows it by its message,
  then `git stash drop stash@{<n>}`). Do not pop it: its files would collide with the ones
  fetched again.

Leave the stash to the owner, or run it only when they ask: it moves their uncommitted files.

## Reading a period again

A period whose note exists was read. To read it again, delete that note or move it out of
`digests/uptoclaude/`, then run `/uptoclaude:uptoclaude <since>`. The fetch skips what `raw/`
already holds (for X, the days each account was already read for), so this picks up only what is
new since, such as a source added to `sources.md`.
