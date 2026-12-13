# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Turn one uptoclaude run's run log into summary entries, checked against git and the sources.

Usage:
    uv run build_changes.py --root <wiki root> --note <wiki root>/digests/uptoclaude/<since>--<until>.md --out <json file>

Reads the change lines of the note's `## Run log` (revised, proposed, removed, open) and keeps
the ones git confirms; a proposed or removed line must also pass check_proposal.py's checks. A
removed line must also be allowed by the decision line decide_removals.py wrote, the one decision
line after `ingest done` (two or more allow nothing): the run is in remove mode, the cap was not
hit, the removed line comes between `ingest done` and the decision line, a proposed line has the
same fields, and it is one of the first <removed> such lines (at most CAP), in run-log order, as
decide_removals.py wrote them; a later one is surplus, unless it repeats an allowed atom.

Prints first `NOT ALLOWED: <atom file> | <why> | <restore command>` for each removed line the
decision does not allow, or `NOT ALLOWED: <atom file> | <why> | not deleted` when the atom file
is still there. Then `LEFT OUT: <line> (<why>)` for each line of the section that is no `- `
entry; then, in run-log order, `KEPT: <line>` or `LEFT OUT: <line> (<why>)` (also for a line of
an unknown kind or not in its form, and for a line of another kind that does not count:
run_log.problem), or for an allowed removed line whose atom is deleted but fails the checks
`UNVERIFIED: <atom file> | <why> | <restore command>`. Each line break inside a printed run-log
line is escaped. Then
`DELETED: <atom file> | <restore command>` for each atom git shows deleted that no removed line
names, and `ENTRIES: <n>`. A proposed line is skipped when the removed line for its old atom was
kept or unverified: the removal speaks for it, under the same entry id. When n > 0 it writes the
entries for add_changes.py to --out, one per id (a later line for the same id wins). Atom text
comes from git and the files, never from the run log. A note whose run log is missing or has no
`ingest done` line cannot be split: the script prints `NOT SPLIT: <why>`, every deleted atom
file as DELETED, and `ENTRIES: 0`. Exit codes: 0 ok, 1 bad arguments, a note that cannot be read
or is not named <since>--<until>.md, or a failed git command (nothing is printed or written).
"""

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import run_log
from check_proposal import proposal_problem
from decide_removals import CAP
from git_state import Git, GitState, run_git

NOTE_NAME = re.compile(r"\d{4}-\d{2}-\d{2}--\d{4}-\d{2}-\d{2}\.md")


class LeftOut(Exception):
    """A run-log line git or the sources do not confirm; the message says why."""


class Unverified(Exception):
    """A removed atom whose line fails the proposal checks; the message says why."""


def first_line(text: str) -> str:
    """The first non-blank line after the frontmatter, past a leading BOM: the atom's claim."""
    lines = text.removeprefix("\ufeff").splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        ends = [i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"]
        start = ends[0] + 1 if ends else len(lines)
    return next((line.strip() for line in lines[start:] if line.strip()), "")


class Run:
    """One run's git state, and the entries its change lines make."""

    def __init__(self, root: Path, period: str, state: GitState) -> None:
        self.root, self.period, self.state = root, period, state

    def expect(self, atom_id: str, state: str) -> str:
        why = self.state.atom_problem(atom_id, state)
        if why:
            raise LeftOut(why)
        return f"atoms/{atom_id}.md"

    def claim(self, path: str, at_head: bool) -> str:
        if at_head:
            text = self.state.at_head(path)
            if text is None:
                raise LeftOut(f"{path} is not in git at HEAD")
        else:
            try:
                text = (self.root / path).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as err:
                raise LeftOut(f"cannot read {path}: {err}") from err
        line = first_line(text)
        if not line:
            raise LeftOut(f"{path} has no first line")
        return line

    def entry(self, change: run_log.Change) -> dict[str, str]:
        kind, old = change.kind, change.old
        # A proposal and its removal share an id: the removal replaces the proposal's entry.
        item = {"id": f"{self.period}:{old}", "period": self.period, "kind": kind}
        item["old_atom"] = old
        if kind == "revised":
            path = old_path = self.expect(old, "changed")
            item["old_practice"] = self.claim(path, at_head=True)
            item["new_practice"] = self.claim(path, at_head=False)
        else:
            item["new_atom"] = change.new
            old_state = {"proposed": "tracked", "removed": "deleted", "open": "present"}
            old_path = self.expect(old, old_state[kind])
            if kind == "open":
                new_path = self.expect(change.new, "new")
                item["id"] += f":{change.new}"
            else:
                why = proposal_problem(change, self.root, self.state)
                if why:
                    raise Unverified(why) if kind == "removed" else LeftOut(why)
                new_path = f"atoms/{change.new}.md"
            item["old_practice"] = self.claim(old_path, at_head=kind == "removed")
            item["new_practice"] = self.claim(new_path, at_head=False)
            if kind != "open":
                item["evidence"], item["evidence_path"] = change.quote, change.raw_path
        item["source_url"], item["source_date"] = change.url, change.date
        if kind == "proposed":
            item["remove"] = f"rm {old_path}"
        if kind == "removed":
            item["restore"] = self.state.restore(old_path)
        return item


def refusals(
    log: list[str], removals: list[tuple[int, run_log.Change]], proposals: set[str]
) -> dict[int, str]:
    """Why the decision line does not allow a removed line, by the line's run-log position.

    Allowed are the removed lines decide_removals.py wrote: between `ingest done` and the
    decision line, each matching a proposed line, the first `removed <n>` old atoms of them in
    run-log order, never more than CAP; a later line for an allowed atom repeats it. Any other
    one is surplus, and so is one after the decision line.
    """
    decision = run_log.decision(log)
    if decision is None:
        many = len(run_log.decisions(log)) > 1
        why = (
            "the run log has more than one decision line"
            if many
            else "no decision line allows a removal"
        )
        return {position: why for position, _ in removals}
    (at,) = run_log.decisions(log)
    common = None
    if run_log.mode(log) != "remove" or decision.mode != "remove":
        common = "the run is in propose mode"
    elif decision.cap_hit:
        common = "the decision line says the cap was hit"
    done = log.index("ingest done") if "ingest done" in log else len(log)
    limit = min(decision.removed, CAP)
    refused: dict[int, str] = {}
    allowed: set[str] = set()
    surplus: dict[int, str] = {}
    for position, change in removals:
        if common:
            refused[position] = common
        elif position < done:
            refused[position] = "it comes before `ingest done`"
        elif change.fields not in proposals:
            refused[position] = "no proposed line matches it"
        elif change.old in allowed:
            continue
        elif position > at:
            refused[position] = "it comes after the decision line"
        elif len(allowed) < limit:
            allowed.add(change.old)
        else:
            surplus[position] = change.old
    count = len({*allowed, *surplus.values()})
    if decision.removed > CAP:
        allows = f"the cap allows {CAP} removals"
    else:
        allows = f"the decision line allows {decision.removed} removals"
    for position in surplus:
        refused[position] = f"{allows}, the run log has {count}"
    return refused


def build(root: Path, note: Path, git: Git) -> tuple[list[str], list[dict[str, str]]]:
    """The lines to print and the entries; raises OSError or CalledProcessError on bad input."""
    if not NOTE_NAME.fullmatch(note.name):
        raise OSError(f"{note.name} is not named <since>--<until>.md")
    # Bytes, not read_text: its newline translation would make a CR inside a line a new line.
    text = note.read_bytes().decode("utf-8")
    state = GitState(root, git)
    run = Run(root, note.name.removesuffix(".md"), state)
    first: list[str] = []
    printed: list[str] = []
    log = run_log.lines(text)
    if log is None or "ingest done" not in log:
        printed.append(
            "NOT SPLIT: "
            + ("the note has no run log" if log is None else "no `ingest done` line")
        )
        log = []
    else:
        printed += [
            run_log.left_out(line, run_log.STRAY) for line in run_log.strays(text)
        ]
    parsed: list[tuple[int, str, run_log.Change | str]] = []
    for position, line in enumerate(log):
        why = run_log.problem(log, position)
        if why:
            parsed.append((position, line, why))
        elif run_log.kind(line) in run_log.FORMS:
            try:
                parsed.append((position, line, run_log.parse(line)))
            except run_log.BadLine as bad:
                parsed.append((position, line, str(bad)))
    removals = [
        (position, change)
        for position, _, change in parsed
        if isinstance(change, run_log.Change) and change.kind == "removed"
    ]
    proposals = {
        change.fields
        for _, _, change in parsed
        if isinstance(change, run_log.Change) and change.kind == "proposed"
    }
    refused = refusals(log, removals, proposals)

    # Removed lines first: whether one was kept decides whether its proposal is skipped.
    done: dict[int, tuple[str, dict[str, str] | None]] = {}
    named: set[str] = set()
    handled: set[str] = set()
    for position, removal in removals:
        path = f"atoms/{removal.old}.md"
        if position in refused:
            # An atom still there was not deleted: no "removed", and no restore that would
            # undo the run's own edit to it.
            there = (root / path).exists()
            end = "not deleted" if there else state.restore(path)
            first.append(f"NOT ALLOWED: {path} | {refused[position]} | {end}")
            named.add(path)
            continue
        try:
            done[position] = (
                f"KEPT: {run_log.shown(removal.line)}",
                run.entry(removal),
            )
        except LeftOut as err:
            done[position] = (run_log.left_out(removal.line, str(err)), None)
            continue
        except Unverified as err:
            unverified = f"UNVERIFIED: {path} | {err} | {state.restore(path)}"
            done[position] = (unverified, None)
        named.add(path)
        handled.add(removal.old)

    entries: dict[str, dict[str, str]] = {}
    for position, line, change in parsed:
        if isinstance(change, str):
            printed.append(run_log.left_out(line, change))
            continue
        if change.kind == "removed":
            if position in done:
                result, item = done[position]
                printed.append(result)
                if item:
                    entries[item["id"]] = item
            continue
        if change.kind == "proposed" and change.old in handled:
            continue
        try:
            item = run.entry(change)
        except (LeftOut, Unverified) as err:
            printed.append(run_log.left_out(line, str(err)))
            continue
        printed.append(f"KEPT: {run_log.shown(line)}")
        entries[item["id"]] = item
    for path in state.deleted_atoms():
        if path not in named:
            printed.append(f"DELETED: {path} | {state.restore(path)}")
    printed.append(f"ENTRIES: {len(entries)}")
    return first + printed, list(entries.values())


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build uptoclaude summary entries from a run log and git."
    )
    parser.add_argument("--root", required=True, type=Path, help="the wiki root")
    parser.add_argument("--note", required=True, type=Path, help="the run's note")
    parser.add_argument("--out", required=True, type=Path, help="entries file to write")
    return parser.parse_args(argv)


def main(argv: list[str], git_for: Callable[[Path], Git] = run_git) -> int:
    try:
        args = parse_args(argv)
    except SystemExit as stop:
        return 1 if stop.code else 0
    try:
        printed, entries = build(args.root, args.note, git_for(args.root))
        if entries:
            text = json.dumps(entries, ensure_ascii=False, indent=1) + "\n"
            args.out.write_text(text, encoding="utf-8")
    except (OSError, UnicodeDecodeError, subprocess.CalledProcessError) as err:
        print(f"build_changes: {err}", file=sys.stderr)
        return 1
    print("\n".join(printed))
    return 0


if __name__ == "__main__":
    # Run-log lines and quotes are not ASCII-only; a Windows pipe defaults to the ANSI code page.
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main(sys.argv[1:]))
