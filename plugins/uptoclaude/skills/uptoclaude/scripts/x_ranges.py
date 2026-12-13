# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Print which days of a period each approved X handle still needs read, for x-posts.md.

Usage:
    uv run x_ranges.py --root <wiki root> --since YYYY-MM-DD --until YYYY-MM-DD <handle>...

A folder raw/x-<handle>/<start>--<end>/ holding posts.md marks those days as read. Handles are
taken in lowercase, without a leading @. One line per handle:
- `<handle> covered`: every day of the period was read;
- `<handle> <start> <end>`: the unread days, one stretch;
- `<handle> <start> <until> overlap`: the unread days are not one stretch, so read from the
  first of them to the period's end.
Exit codes: 0 ok, 1 bad arguments (since after until included).
"""

import argparse
import re
import sys
from datetime import date, timedelta
from pathlib import Path

FOLDER = re.compile(r"(\d{4}-\d{2}-\d{2})--(\d{4}-\d{2}-\d{2})")


def days(start: date, end: date) -> set[date]:
    return {start + timedelta(n) for n in range((end - start).days + 1)}


def unread(root: Path, handle: str, since: date, until: date) -> str:
    left = days(since, until)
    for posts in Path(root, "raw", f"x-{handle}").glob("*/posts.md"):
        found = FOLDER.fullmatch(posts.parent.name)
        if found:
            try:
                start, end = (date.fromisoformat(day) for day in found.groups())
            except ValueError:
                continue
            left -= days(start, end)
    if not left:
        return f"{handle} covered"
    first, last = min(left), max(left)
    if len(left) == (last - first).days + 1:
        return f"{handle} {first} {last}"
    return f"{handle} {first} {until} overlap"


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Unread days per X handle.")
    parser.add_argument("--root", required=True, type=Path, help="the wiki root")
    parser.add_argument("--since", required=True, type=date.fromisoformat)
    parser.add_argument("--until", required=True, type=date.fromisoformat)
    parser.add_argument(
        "handles",
        nargs="+",
        type=lambda h: h.removeprefix("@").lower(),
        help="X handles, with or without @",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    try:
        args = parse_args(argv)
    except SystemExit as stop:
        return 1 if stop.code else 0
    if args.since > args.until:
        print(f"x_ranges: since {args.since} is after until {args.until}", file=sys.stderr)
        return 1
    for handle in args.handles:
        print(unread(args.root, handle, args.since, args.until))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
