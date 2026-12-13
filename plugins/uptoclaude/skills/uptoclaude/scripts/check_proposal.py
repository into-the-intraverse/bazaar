# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Check a proposed removal before it goes into the uptoclaude run log.

Usage:
    uv run check_proposal.py --root <wiki root> --line <file holding one proposed line>

The file holds one run-log line,
`proposed | <old atom> | <new atom> | <URL> | <date> | <raw path> | <official sentence>`, so
fetched text never becomes part of a command line. Prints `PASS` and exits 0 when the proposal
passes every check, else `FAIL: <why>` and exits 1; a line holding a line break of any kind
fails. Exit 1 with a message on stderr: bad arguments, an unreadable line file, or a failed git
command.

The checks (proposal_problem): the raw file is under raw/ but not a staff post (raw/x-, in any
case), and new or changed in git; the URL can be parsed, and it and one of the new atom's
source_ids are on an official domain (a URL that cannot be parsed is not); the new atom is new
in git; the old atom is held at HEAD, its frontmatter there names no official domain (a URL of
any scheme or a bare host, anywhere), and its source_ids can be read with confidence; the
sentence has at least MIN_WORDS words and lies within one paragraph, list item or table row of
the raw file, or for a changed living doc within the lines the diff adds. Whitespace runs count
as one space; nothing else is loosened. decide_removals.py and build_changes.py run the same
checks before they act on a proposed or removed line.
"""

import argparse
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from urllib.parse import unquote, urlsplit

import run_log
from git_state import Git, GitState, run_git

# SKILL.md step 6 lists the same domains for rank; a test keeps the two in step.
OFFICIAL_DOMAINS = ("anthropic.com", "claude.com", "claude.dev")
MIN_WORDS = 8
LIST_ITEM = re.compile(r"\s*([-*+]|\d+[.)])\s")
# A table row, a heading or a code fence is a block of its own.
OWN_BLOCK = re.compile(r"\s*(\||#{1,6}\s|```|~~~)")
# In an old atom's frontmatter: a URL of any scheme, and any run of host characters.
SCHEME_URL = re.compile(r"[a-z][a-z0-9+.-]*://[^\s\"'<>\[\]{}`|\\,]*", re.IGNORECASE)
HOST_RUN = re.compile(r"[a-z0-9.-]+", re.IGNORECASE)
# A source_ids item: double-quoted without escapes, single-quoted, or a plain scalar.
ITEM = re.compile(
    r"\"([^\"\\]*)\"|'([^']*)'|([^\s\"'\[\]{},#&*!|>%@`\\?:-][^\s\[\]{},\\]*(?<!:))"
)
BLOCK_ITEM = re.compile(r"\s*-\s+(.*?)\s*")
KEY = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*:(\s|$)")


def on_official_domain(host: str) -> bool:
    host = host.lower()
    return any(
        host == domain or host.endswith("." + domain) for domain in OFFICIAL_DOMAINS
    )


def readable(url: str) -> bool:
    """False for a URL urlsplit refuses, such as one with an unclosed `[`."""
    try:
        urlsplit(url)
    except ValueError:
        return False
    return True


def is_official(url: str) -> bool:
    """True for an http(s) URL on an official domain or one of its subdomains."""
    if not readable(url):
        return False
    parts = urlsplit(url)
    return parts.scheme in ("http", "https") and on_official_domain(
        parts.hostname or ""
    )


def names_official(text: str) -> bool:
    """True when the text holds a URL of any scheme, or a bare host, on an official domain."""
    for url in SCHEME_URL.findall(text):
        try:
            host = urlsplit(url).hostname or ""
        except ValueError:
            return True
        if on_official_domain(unquote(host).strip(".")):
            return True
    rest = SCHEME_URL.sub(" ", text)
    return any(on_official_domain(run.strip(".")) for run in HOST_RUN.findall(rest))


def frontmatter(atom: str) -> list[str] | None:
    """The lines between an atom's opening and closing `---`, or None when it has no such block."""
    lines = atom.removeprefix("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for end in range(1, len(lines)):
        if lines[end].strip() == "---":
            return lines[1:end]
    return None


def source_ids(atom: str) -> list[str] | None:
    """The items of an atom's source_ids, or None when they cannot be read with confidence.

    With confidence: one `source_ids:` key in a closed frontmatter, holding a flow list (on one
    line or several) or a block list (indented or not) of plain or quoted scalars, no escapes.
    """
    lines = frontmatter(atom)
    starts = [i for i, line in enumerate(lines or []) if line.startswith("source_ids:")]
    if lines is None or len(starts) != 1:
        return None
    value = lines[starts[0]].removeprefix("source_ids:").strip()
    rest = lines[starts[0] + 1 :]
    if value.startswith("["):
        while "]" not in value and rest:
            value += " " + rest.pop(0).strip()
        if not value.endswith("]") or value.count("[") + value.count("]") != 2:
            return None
        found = [item.strip() for item in value[1:-1].split(",")]
        if not found[-1]:
            found.pop()  # a trailing comma, or the empty list
    elif not value:
        matches = [BLOCK_ITEM.fullmatch(line) for line in rest]
        count = next((i for i, match in enumerate(matches) if not match), len(rest))
        found = [match[1] for match in matches[:count] if match]
        if not found or (count < len(rest) and not KEY.match(rest[count])):
            return None
    else:
        return None
    items = [ITEM.fullmatch(item) for item in found]
    if not all(items):
        return None
    return [
        next(group for group in item.groups() if group is not None)
        for item in items
        if item
    ]


def normalize(text: str) -> str:
    """The text with every whitespace run, line breaks included, as one space."""
    return " ".join(text.split())


def blocks(text: str) -> list[str]:
    """The text cut into paragraphs, list items, table rows, headings and fences, normalized."""
    found: list[str] = []
    current: list[str] = []
    for line in text.splitlines():
        starts = not line.strip() or LIST_ITEM.match(line) or OWN_BLOCK.match(line)
        if starts and current:
            found.append(" ".join(current))
            current = []
        if OWN_BLOCK.match(line):
            found.append(line)
        elif line.strip():
            current.append(line)
    if current:
        found.append(" ".join(current))
    return [normalize(block) for block in found]


def proposal_problem(change: run_log.Change, root: Path, state: GitState) -> str | None:
    """Why a proposed or removed line does not stand, or None when it does.

    The old atom's state now (present for a proposal, deleted for a removal) is the caller's
    check. Raises CalledProcessError if git fails.
    """
    raw = change.raw_path
    if not raw.startswith("raw/"):
        return f"not a raw path: {raw}"
    if raw.lower().startswith("raw/x-"):
        return f"a staff post cannot justify a removal: {raw}"
    if not readable(change.url):
        return f"the source URL cannot be read: {change.url}"
    if not is_official(change.url):
        return f"the source URL is not on an official domain: {change.url}"
    why = state.atom_problem(change.new, "new")
    if why:
        return why
    new_path = f"atoms/{change.new}.md"
    try:
        new_atom = (root / new_path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as err:
        return f"cannot read {new_path}: {err}"
    if not any(is_official(item) for item in source_ids(new_atom) or []):
        return f"{new_path} cites no official URL in source_ids"
    old_path = f"atoms/{change.old}.md"
    old_atom = state.at_head(old_path)
    if old_atom is None:
        return f"{old_path} is not in git at HEAD"
    # Fail closed: an official atom is never removed, however its frontmatter is written.
    front = frontmatter(old_atom)
    if front is not None and names_official("\n".join(front)):
        return f"{old_path} cites an official URL at HEAD"
    if source_ids(old_atom) is None:
        return f"cannot read the source_ids of {old_path} at HEAD"
    code = state.code(raw)
    if not code or "D" in code:
        return f"{raw} is not new or changed in git"
    wanted = normalize(change.quote)
    words = len(wanted.split())
    if words < MIN_WORDS:
        return f"the quote has fewer than {MIN_WORDS} words: {words}"
    changed = "M" in code
    if changed:
        text = state.added_text(raw)
    else:
        try:
            text = (root / raw).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as err:
            return f"cannot read {raw}: {err}"
    if any(wanted in block for block in blocks(text)):
        return None
    if changed:
        return f"quote not found in the lines the diff adds to {raw}"
    return f"quote not found within one paragraph, list item or table row of {raw}"


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check a uptoclaude proposed removal before it is logged."
    )
    parser.add_argument("--root", required=True, type=Path, help="the wiki root")
    parser.add_argument(
        "--line", required=True, type=Path, help="file with one proposed line"
    )
    return parser.parse_args(argv)


def main(argv: list[str], git_for: Callable[[Path], Git] = run_git) -> int:
    try:
        args = parse_args(argv)
    except SystemExit as stop:
        return 1 if stop.code else 0
    try:
        text = args.line.read_text(encoding="utf-8-sig").strip()
        state = GitState(args.root, git_for(args.root))
        line = text.removeprefix("- ").strip()
        try:
            change = run_log.parse(line)
        except run_log.BadLine as bad:
            why: str | None = str(bad)
        else:
            why = (
                "not a proposed line"
                if change.kind != "proposed"
                else state.atom_problem(change.old, "tracked")
                or proposal_problem(change, args.root, state)
            )
    except (OSError, UnicodeDecodeError, subprocess.CalledProcessError) as err:
        print(f"check_proposal: {err}", file=sys.stderr)
        return 1
    print(f"FAIL: {why}" if why else "PASS")
    return 1 if why else 0


if __name__ == "__main__":
    # A reason can hold a non-ASCII path; a Windows pipe defaults to the ANSI code page.
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main(sys.argv[1:]))
