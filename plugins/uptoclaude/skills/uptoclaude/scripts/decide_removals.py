# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Decide a uptoclaude run's removals once, after ingest, and do them: the only code that deletes.

Usage:
    uv run decide_removals.py --root <wiki root> --note <wiki root>/digests/uptoclaude/<since>--<until>.md

Reads the run log. The mode is `remove` only when the log's first line is `mode | remove` and no
other line is a mode line; else `propose`. Each `proposed` line is checked again: its old atom
must still be a tracked file, and the line must pass check_proposal.py's checks. Of two lines
for one old atom the first that passes counts. Then:
- propose mode: nothing is deleted;
- remove mode, at most CAP old atoms passing: each is deleted, unless its file leads outside
  atoms/, is not a regular file, or differs from HEAD by more than its version and lines naming
  the new atom (the run's own edit); for each file that is gone a `removed` line (the proposed
  line's fields) is logged;
- remove mode, more than CAP: nothing is deleted.
It always logs one `decision | <mode> | removed <n> | proposed <n> | cap hit <yes|no>` line, where
proposed counts the passing atoms it did not delete. It prints one line per proposed line,
`<old atom>: removed | <restore command>` or `<old atom>: kept as proposal (<why>)`, then
`DECISION: ...`. Lines of an unknown kind, proposed lines not in their form, lines of the other
kinds that do not count (run_log.problem: a malformed line, a mode line that is not the first, a
decision line before `ingest done`), and lines of the section that are no `- ` entries are
printed first as `LEFT OUT: <line> (<why>)`, each line break inside a line escaped.

Order: a file is deleted first, and its `removed` line is written only once it is gone, so no
line claims a deletion that did not happen. The note is written last, in one step (a temporary
file, then a replace), its bytes and line endings kept; before any delete it is tried once, so
that a note that cannot be written stops the run before any change. If writing it still fails
after deleting, each deleted atom is printed as `NOT LOGGED: <atom file> | <restore command>`
(step 7 also lists it as deleted). A run log with a decision line in its form after `ingest
done`, wherever it sits there, is not decided again: the script prints `ALREADY DECIDED: <line>`
for each such line and changes nothing.

Exit codes: 0 decided and logged; 1 nothing changed (bad arguments, an unreadable note, no
`ingest done` line, a folder where the temporary note goes, or a failed git command); 2 decided,
but an atom was not deleted, because it could not be or was refused (it stays a proposal, and
the log says so), or the note could not be written after deleting.
"""

import argparse
import os
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import run_log
from check_proposal import proposal_problem
from git_state import Git, GitState, run_git

CAP = 5
VERSION = re.compile(r"version:\s*\d+\s*")


class Stop(Exception):
    """A reason to change nothing."""


def plan(
    log: list[str], root: Path, state: GitState
) -> tuple[list[tuple[str, str | None]], dict[str, run_log.Change], list[str]]:
    """Each proposed line's old atom and why it fails, the first passing line per old atom,
    and the LEFT OUT lines."""
    checked: list[tuple[str, str | None]] = []
    chosen: dict[str, run_log.Change] = {}
    left_out: list[str] = []
    for index, line in enumerate(log):
        name = run_log.kind(line)
        why = run_log.problem(log, index)
        if why:
            left_out.append(run_log.left_out(line, why))
            continue
        if name != "proposed":
            continue
        try:
            change = run_log.parse(line)
        except run_log.BadLine as bad:
            left_out.append(run_log.left_out(line, str(bad)))
            continue
        why = state.atom_problem(change.old, "tracked") or proposal_problem(
            change, root, state
        )
        checked.append((change.old, why))
        if not why and change.old not in chosen:
            chosen[change.old] = change
    return checked, chosen, left_out


def refusal(root: Path, path: str, new: str, state: GitState) -> str | None:
    """Why the old atom's file must not be deleted, or None.

    It must be a regular file inside <root>/atoms, and differ from HEAD only by its version and
    added lines naming the new atom: the restore command brings back HEAD, so any other change,
    such as the owner's own edit, would be lost. Raises CalledProcessError if git fails.
    """
    real = (root / path).resolve()
    if not real.is_relative_to(root.resolve() / "atoms"):
        return f"{path} leads outside atoms/: {real.as_posix()}"
    if not real.is_file():
        return f"{path} is not a regular file"
    names = re.compile(rf"(?<![a-z0-9-]){re.escape(new)}(?![a-z0-9-])")
    hunks = state.hunks(path)
    other = f"{path} has changes besides its version and lines naming {new}"
    if hunks is None:
        return other
    for removed, added in hunks:
        if not all(VERSION.fullmatch(line) for line in removed):
            return other
        if not all(
            VERSION.fullmatch(line) or not line.strip() or names.search(line)
            for line in added
        ):
            return other
    return None


def discard(temporary: Path) -> None:
    """Remove the temporary note; a folder in its place is not the script's to remove."""
    try:
        if not temporary.is_dir():
            temporary.unlink(missing_ok=True)
    except OSError:
        pass  # a leftover file changes nothing: the next run writes it again


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Decide and do a uptoclaude run's removals after ingest."
    )
    parser.add_argument("--root", required=True, type=Path, help="the wiki root")
    parser.add_argument("--note", required=True, type=Path, help="the run's note")
    return parser.parse_args(argv)


def main(
    argv: list[str],
    git_for: Callable[[Path], Git] = run_git,
    delete: Callable[[Path], None] = os.remove,
) -> int:
    try:
        args = parse_args(argv)
    except SystemExit as stop:
        return 1 if stop.code else 0
    temporary = args.note.with_name(args.note.name + ".tmp")
    try:
        data = args.note.read_bytes()
        text = data.decode("utf-8")
        log = run_log.lines(text)
        if log is None or "ingest done" not in log:
            raise Stop("the run log has no `ingest done` line: decide after ingest")
        if not run_log.ends_note(text):
            raise Stop("the run log is not the note's last section")
        decided = run_log.decisions(log)
        if decided:
            print(
                "\n".join(f"ALREADY DECIDED: {run_log.shown(log[i])}" for i in decided)
            )
            return 0
        state = GitState(args.root, git_for(args.root))
        checked, chosen, left_out = plan(log, args.root, state)
        strays = [
            run_log.left_out(line, run_log.STRAY) for line in run_log.strays(text)
        ]
        left_out = strays + left_out
        # Before any delete: the note's folder must take the new note.
        if temporary.is_dir():
            raise Stop(f"{temporary} is a folder: move it away, then run again")
        temporary.write_bytes(data)
        mode = run_log.mode(log)
        cap_hit = mode == "remove" and len(chosen) > CAP
        refused = {
            old: refusal(args.root, f"atoms/{old}.md", chosen[old].new, state)
            for old in chosen
            if mode == "remove" and not cap_hit
        }
    except (OSError, UnicodeDecodeError, subprocess.CalledProcessError, Stop) as err:
        discard(temporary)
        print(f"decide_removals: {err}", file=sys.stderr)
        return 1

    outcome: dict[str, str] = {}
    removed: list[str] = []
    for old in chosen:
        if mode == "propose" or cap_hit:
            reason = "cap hit" if cap_hit else "propose mode"
            outcome[old] = f"kept as proposal ({reason})"
            continue
        path = f"atoms/{old}.md"
        if refused[old]:
            outcome[old] = f"kept as proposal (refused: {refused[old]})"
            continue
        try:
            delete(args.root / path)
        except OSError as err:
            outcome[old] = f"kept as proposal (could not delete: {err.strerror or err})"
            continue
        outcome[old] = f"removed | {state.restore(path)}"
        removed.append(old)

    decision = run_log.Decision(mode, len(removed), len(chosen) - len(removed), cap_hit)
    added = [f"removed | {chosen[old].fields}" for old in removed]
    newline = "\r\n" if "\r\n" in text else "\n"
    body = text if text.endswith("\n") else text + newline
    body += "".join(f"- {line}{newline}" for line in [*added, decision.line()])
    try:
        temporary.write_bytes(body.encode("utf-8"))
        os.replace(temporary, args.note)
    except OSError as err:
        discard(temporary)
        for old in removed:
            path = f"atoms/{old}.md"
            print(f"NOT LOGGED: {path} | {state.restore(path)}")
        print(f"decide_removals: cannot write {args.note}: {err}", file=sys.stderr)
        return 2 if removed else 1

    printed = list(left_out)
    reported: set[str] = set()
    for old, why in checked:
        if why:
            label = "line not used" if old in chosen else "kept as proposal"
            printed.append(f"{old}: {label} (check failed: {why})")
        elif old in reported:
            printed.append(f"{old}: same atom as an earlier line")
        else:
            printed.append(f"{old}: {outcome[old]}")
            reported.add(old)
    printed.append(f"DECISION: {decision.line().removeprefix('decision | ')}")
    print("\n".join(printed))
    kept = ("kept as proposal (could not delete: ", "kept as proposal (refused: ")
    failed = any(result.startswith(kept) for result in outcome.values())
    return 2 if failed else 0


if __name__ == "__main__":
    # Reasons can hold non-ASCII paths; a Windows pipe defaults to the ANSI code page.
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main(sys.argv[1:]))
