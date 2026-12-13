"""The run log of a uptoclaude period note: its lines, and the parsed change, mode and decision lines.

The forms are those of references/period-note.md. build_changes.py, decide_removals.py and
check_proposal.py all read the run log through this module. The log is split at newlines only:
any other line break (U+2028, NEL, VT, FF, CR...) inside a line makes that line not count, so text
from a fetched page cannot add a line, and a line printed back shows each such break escaped. A
line of the section that does not start with "- " is no entry: the scripts print it as left out.
The mode counts only as the log's first line. A decision line counts only after the first
`ingest done`, wherever it sits there, and only when it is the one such line.
"""

import re
from dataclasses import dataclass

ATOM_ID = re.compile(r"[a-z0-9][a-z0-9-]*/[a-z0-9][a-z0-9-]*")
# Every kind period-note.md defines; "ingest done" is a whole line.
KINDS = (
    "mode",
    "source",
    "x",
    "truncated",
    "ingested",
    "deferred",
    "branch",
    "revised",
    "proposed",
    "removed",
    "open",
    "ingest done",
    "decision",
)
# Change lines: fields after the kind, and how many may be left off the end. The last field of
# proposed and removed is a quote, which may itself hold " | "; that of open says why it is open.
FORMS = {"revised": (3, 0), "proposed": (6, 0), "removed": (6, 0), "open": (5, 1)}
# The other kinds with fields: how many follow the kind (the last may hold " | ").
OTHER_FORMS = {
    "source": 2,
    "x": 1,
    "truncated": 1,
    "ingested": 2,
    "deferred": 2,
    "branch": 2,
}
MODES = ("mode | propose", "mode | remove")
DECISION = re.compile(
    r"decision \| (propose|remove) \| removed (\d+) \| proposed (\d+) \| cap hit (yes|no)"
)
BREAK = "a field holds a line break"
STRAY = 'not a run-log entry: it does not start with "- "'
# The characters str.splitlines() breaks a line at.
LINE_BREAKS = "\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029"


class BadLine(Exception):
    """A run-log line that is not in its form; the message says why."""


@dataclass(frozen=True)
class Change:
    """One revised, proposed, removed or open line."""

    kind: str
    old: str
    new: str  # "" for revised
    url: str
    date: str
    raw_path: str  # proposed and removed only
    quote: (
        str  # proposed and removed: the official sentence; open: why it is open, or ""
    )
    line: str

    @property
    def fields(self) -> str:
        """The line after its kind: a removed line repeats its proposed line's fields."""
        return self.line.split(" | ", 1)[1]


@dataclass(frozen=True)
class Decision:
    """The one decision line decide_removals.py writes after ingest."""

    mode: str
    removed: int
    proposed: int
    cap_hit: bool

    def line(self) -> str:
        cap = "yes" if self.cap_hit else "no"
        return (
            f"decision | {self.mode} | removed {self.removed} "
            f"| proposed {self.proposed} | cap hit {cap}"
        )


def section(note: str) -> list[str] | None:
    """The lines of the note's `## Run log` section, or None when the note has none."""
    found = note.split("\n")
    heads = [i for i, line in enumerate(found) if line.strip() == "## Run log"]
    if not heads:
        return None
    rest = found[heads[0] + 1 :]
    end = next((i for i, line in enumerate(rest) if line.startswith("## ")), len(rest))
    return rest[:end]


def lines(note: str) -> list[str] | None:
    """The run log's lines without their "- ", or None when the note has none."""
    found = section(note)
    if found is None:
        return None
    return [line[2:].strip() for line in found if line.startswith("- ")]


def strays(note: str) -> list[str]:
    """The non-blank lines of the run-log section that do not start with "- ": no entries."""
    found = section(note) or []
    return [
        line.rstrip() for line in found if line.strip() and not line.startswith("- ")
    ]


def shown(line: str) -> str:
    """The line to print back: each line break inside it as \\uXXXX, so it stays one line."""
    return "".join(
        f"\\u{ord(char):04x}" if char in LINE_BREAKS else char for char in line
    )


def left_out(line: str, why: str) -> str:
    return f"LEFT OUT: {shown(line)} ({why})"


def ends_note(note: str) -> bool:
    """True when the run log is the note's last section, so a line appended to the note is in it."""
    found = note.split("\n")
    heads = [i for i, line in enumerate(found) if line.strip() == "## Run log"]
    return bool(heads) and not any(
        line.startswith("## ") for line in found[heads[0] + 1 :]
    )


def kind(line: str) -> str:
    return line.split(" | ", 1)[0].strip()


def problem(log: list[str], index: int) -> str | None:
    """Why the line at `index`, when it is not a change line, does not count; None when it does.

    A change line (revised, proposed, removed, open) is parse's to check: this returns None.
    """
    line = log[index]
    name = kind(line)
    if name not in KINDS:
        return "unknown kind"
    if name in FORMS:
        return None
    if len(line.splitlines()) != 1:
        return BREAK
    if name == "mode":
        if line not in MODES:
            return "not in the run-log form"
        if index:
            return "not the run log's first line"
        if [kind(other) for other in log].count("mode") > 1:
            return "the run log has another mode line"
    elif name == "decision":
        if not DECISION.fullmatch(line):
            return "not in the run-log form"
        if "ingest done" not in log[:index]:
            return "not after `ingest done`"
        if len(decisions(log)) > 1:
            return "the run log has another decision line"
    elif name == "ingest done":
        if line != "ingest done":
            return "not in the run-log form"
    else:
        count = OTHER_FORMS[name]
        fields = [field.strip() for field in line.split(" | ", count)[1:]]
        if len(fields) != count or not all(fields):
            return "not in the run-log form"
    return None


def parse(line: str) -> Change:
    """The change a revised, proposed, removed or open line holds; BadLine says what is wrong."""
    name = kind(line)
    if name not in KINDS:
        raise BadLine("unknown kind")
    if name not in FORMS:
        raise BadLine("not a change line")
    if len(line.splitlines()) != 1:
        raise BadLine(BREAK)
    count, optional = FORMS[name]
    fields = [field.strip() for field in line.split(" | ", count)[1:]]
    if not count - optional <= len(fields) <= count or not all(fields):
        raise BadLine("not in the run-log form")
    atoms = fields[:1] if name == "revised" else fields[:2]
    for atom_id in atoms:
        if not ATOM_ID.fullmatch(atom_id):
            raise BadLine(f"not an atom id: {atom_id}")
    rest = fields[len(atoms) :]
    if name in ("proposed", "removed"):
        raw_path, quote = rest[2], rest[3]
    else:
        raw_path, quote = "", rest[2] if len(rest) > 2 else ""
    new = atoms[1] if len(atoms) > 1 else ""
    return Change(name, atoms[0], new, rest[0], rest[1], raw_path, quote, line)


def mode(log: list[str]) -> str:
    """`remove` only when the first line is `mode | remove` and no other line is a mode line."""
    counts = log[:1] == ["mode | remove"] and problem(log, 0) is None
    return "remove" if counts else "propose"


def decisions(log: list[str]) -> list[int]:
    """The positions of the decision lines in their form after the first `ingest done`.

    Fetched text reaches only lines written during ingest, before `ingest done`, so a decision
    line there is never one decide_removals.py wrote.
    """
    if "ingest done" not in log:
        return []
    done = log.index("ingest done")
    return [i for i, line in enumerate(log) if i > done and DECISION.fullmatch(line)]


def decision(log: list[str]) -> Decision | None:
    """The one decision line after `ingest done`; None when there is none or more than one."""
    found = decisions(log)
    match = DECISION.fullmatch(log[found[0]]) if len(found) == 1 else None
    if not match:
        return None
    return Decision(match[1], int(match[2]), int(match[3]), match[4] == "yes")
