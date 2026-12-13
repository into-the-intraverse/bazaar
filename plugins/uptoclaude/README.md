# uptoclaude

Reads official Anthropic sources for a period into an [atomic-wiki](https://github.com/into-the-intraverse/atomic-wiki)
repo, then writes a note of what is new, what is outdated and how to work now.

The sources are in `skills/uptoclaude/sources.md`: the Anthropic and Claude blogs, the Claude Code
changelog, the Claude Platform release notes, the prompting docs, and the X accounts the owner
approved. Each source is read into `raw/` (the prompting docs by a script, the blogs and
changelogs by subagents where that pays), `/atomic-wiki:ingest` turns the new material into
atoms, and the note lands in `digests/uptoclaude/<since>--<until>.md`. uptoclaude never commits.

## Install

```
claude plugin marketplace add into-the-intraverse/bazaar
claude plugin install uptoclaude@bazaar
```

## Run

Inside an atomic-wiki repo with no uncommitted changes under `atoms/`, `raw/` or `wiki/`:

```
/uptoclaude:uptoclaude              # from the end of the last note, or the last 14 days
/uptoclaude:uptoclaude 30d          # the last 30 days
/uptoclaude:uptoclaude 2026-11-01   # from that day on
/uptoclaude:uptoclaude 14d remove   # also remove the atoms an official source rules out
```

A period is whole UTC days that are over in every timezone: it ends on the UTC date of 36 hours
ago, and later days are read on the next run. Asking "what's new from Anthropic?" starts it too:
then it first tells you the period, the sources and whether X will be read and billed, and asks
before it fetches.

It needs the atomic-wiki plugin, `uv` and `curl`; on Windows, Claude Code must run its Bash
commands in Git Bash. On first use `uvx` downloads `trafilatura` (which turns article pages into
Markdown) from PyPI.

## If a run stops halfway

The next run stops and says so. There is no resume: set the run's files aside, then run again
from the same start date:

```
git stash push --include-untracked -m "uptoclaude <since>--<until> unfinished" -- atoms raw wiki digests/uptoclaude/<since>--<until>.md
/uptoclaude:uptoclaude <since>
```

If `git status` lists `digests/uptoclaude/changes.html`, end the stash command with
` digests/uptoclaude/changes.html`: the run may have put its entries on the summary page. Otherwise
leave it out: git would stash the rest, then exit with an error on a path that matches nothing.

Do not commit those files instead: the fetch skips what `raw/` already holds, so they would never
be ingested. When the new note is finished, drop that stash (`git stash list` shows it by its
message, then `git stash drop stash@{<n>}`); do not pop it.

To read a finished period again, delete its note or move it out of `digests/uptoclaude/`, then run
`/uptoclaude:uptoclaude <since>`. Items already in `raw/` are skipped, and X reads for each account
only the days no earlier run read, so this picks up only what is new since, such as a source
added to `sources.md`.

## What changed: the summary page

`digests/uptoclaude/changes.html` in the wiki is one page for all periods, newest first. It lists
the advice that changed: atoms whose own source revised them, atoms proposed for removal or
removed, and open disagreements, where both atoms stay. Each entry shows the old practice and
the new one. Open the page in a browser and tick "applied" once your harness and your own work
follow the new practice. The ticks live in this browser only (its local storage), not in the
file.

An atom is proposed for removal when an official source explicitly rules out its core claim and
the atom does not come from an official Anthropic page (an X post, a talk, your own notes). A
script checks the official sentence: at least 8 words, found word for word within one paragraph,
list item or table row of an official page this run fetched (for a changed doc, in what
changed). An X post never justifies a removal. Advice for another model, product or setting
removes nothing, and a doubtful case stays an open disagreement.

By default uptoclaude only proposes: nothing is deleted. With `remove` in the arguments, a script
checks each proposal again after ingest and deletes the old atoms that pass, unless more than
its cap (5) pass; then it deletes none and asks you to look at them first. It never deletes an
old atom with uncommitted changes besides the run's own note of the new atom. Later runs read
only new sources and do not come back to a proposal: to apply one, run the command its entry
shows in the wiki's root folder, then run `/atomic-wiki:compile`, then tick it.

uptoclaude never commits, so git still has a removed atom's file: the page shows the command that
brings it back, before or after you commit. Run it in the wiki's root folder. It brings back the
atom as it was before the run, without its line naming the new atom, and no later run adds it:
name each atom's id in the other's body by hand. After a commit, also set `version: 1` in it.

## X posts

X is read through the X API, which bills per post read. Set the token in the environment before
starting Claude Code:

```
export X_BEARER_TOKEN=<your token>          # bash, Git Bash
$env:X_BEARER_TOKEN = "<your token>"        # PowerShell
```

The token is read only from `X_BEARER_TOKEN` and is never written anywhere. Without it uptoclaude
reads everything else and lists X as not read. A run stops after about 1500 posts read; an
account cut short there misses its oldest posts in the range, and the note says how to read them.
