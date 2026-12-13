# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Merge uptoclaude disagreement entries into the HTML summary page.

Usage:
    uv run add_changes.py --html <wiki root>/digests/uptoclaude/changes.html --entries <json file>

The entries file is a JSON array of entry objects. The page keeps its entries inside
<script type="application/json" id="uptoclaude-data">; it is created from
assets/changes-template.html when it does not exist. An entry whose id is already on the page
replaces it; the entries stay sorted newest period first. Only the data block changes.
The page is written to a temporary file next to it, then moved into place. Prints ADDED,
REPLACED and TOTAL. Exit codes: 0 ok, 1 bad arguments, an unreadable or invalid entries file, a
missing template, a page without one readable data block, or a failed write (the page is then
left untouched).
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "changes-template.html"
OPEN_TAG = '<script type="application/json" id="uptoclaude-data">'
# A browser ends a script element at the first "</script", whatever its case.
END_TAG = re.compile("</script", re.IGNORECASE)
PERIOD = re.compile(r"\d{4}-\d{2}-\d{2}--\d{4}-\d{2}-\d{2}")

FIELDS = (
    "id",
    "period",
    "kind",
    "old_atom",
    "new_atom",
    "old_practice",
    "new_practice",
    "evidence",
    "evidence_path",
    "source_url",
    "source_date",
    "remove",
    "restore",
)
COMMON = {
    "id",
    "period",
    "kind",
    "old_atom",
    "old_practice",
    "new_practice",
    "source_url",
    "source_date",
}
QUOTED = COMMON | {"new_atom", "evidence", "evidence_path"}
# Every key of an entry is required, and no other key is allowed.
REQUIRED = {
    "revised": COMMON,
    "proposed": QUOTED | {"remove"},
    "removed": QUOTED | {"restore"},
    "open": COMMON | {"new_atom"},
}


class Unusable(Exception):
    """An input the script cannot work with; the message says which and why."""


def check_entry(item: object, index: int) -> dict[str, str]:
    """Return the entry with its keys in FIELDS order, or raise Unusable."""
    if not isinstance(item, dict):
        raise Unusable(f"entry {index} is not an object")
    kind = item.get("kind")
    if not isinstance(kind, str) or kind not in REQUIRED:
        raise Unusable(f"entry {index}: kind must be one of {', '.join(REQUIRED)}")
    missing = sorted(REQUIRED[kind] - set(item))
    extra = sorted(set(item) - REQUIRED[kind])
    if missing or extra:
        raise Unusable(
            f"entry {index} ({kind}): missing {missing or 'nothing'}, "
            f"not allowed {extra or 'nothing'}"
        )
    for key in item:
        if not isinstance(item[key], str) or not item[key].strip():
            raise Unusable(f"entry {index}: {key} must be a non-empty string")
    if not PERIOD.fullmatch(item["period"]):
        raise Unusable(f"entry {index}: period must be <since>--<until>")
    return {key: item[key] for key in FIELDS if key in item}


def read_entries(path: Path) -> list[dict[str, str]]:
    try:
        items = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, ValueError) as err:
        raise Unusable(f"cannot read entries file {path}: {err}") from err
    if not isinstance(items, list):
        raise Unusable("the entries file must hold a JSON array")
    entries = [check_entry(item, index) for index, item in enumerate(items)]
    ids = [item["id"] for item in entries]
    for entry_id in ids:
        if ids.count(entry_id) > 1:
            raise Unusable(
                f"id {entry_id!r} appears more than once in the entries file"
            )
    return entries


def split_page(text: str) -> tuple[str, str, str]:
    """The page cut into: up to and with the data block's opening tag, the data, the rest."""
    if text.count(OPEN_TAG) != 1:
        raise Unusable(f"the page must hold exactly one {OPEN_TAG}</script> block")
    start = text.index(OPEN_TAG) + len(OPEN_TAG)
    end = END_TAG.search(text, start)
    if end is None:
        raise Unusable("the uptoclaude-data block has no closing </script>")
    return text[:start], text[start : end.start()], text[end.start() :]


def read_data(block: str) -> list[dict]:
    try:
        items = json.loads(block)
    except ValueError as err:
        raise Unusable(f"the uptoclaude-data block is not JSON: {err}") from err
    if not isinstance(items, list) or not all(
        isinstance(item, dict)
        and isinstance(item.get("id"), str)
        and isinstance(item.get("period"), str)
        for item in items
    ):
        raise Unusable(
            "the uptoclaude-data block must be an array of entries with id and period"
        )
    return items


def merge(existing: list[dict], new: list[dict[str, str]]) -> tuple[list[dict], int]:
    """Replace entries by id, append the rest, sort newest period first; return them and the replaced count."""
    merged = list(existing)
    position = {item["id"]: index for index, item in enumerate(merged)}
    replaced = 0
    for item in new:
        if item["id"] in position:
            merged[position[item["id"]]] = item
            replaced += 1
        else:
            position[item["id"]] = len(merged)
            merged.append(item)
    # Sorting is stable, also in reverse: entries of one period keep their order.
    merged.sort(key=lambda item: item["period"].split("--")[::-1], reverse=True)
    return merged, replaced


def dump(entries: list[dict]) -> str:
    """The data block's text: one entry per line, with no "<", ">" or "&" left to end the block."""
    if not entries:
        return "[]"
    lines = ",\n".join(json.dumps(item, ensure_ascii=False) for item in entries)
    text = "[\n" + lines + "\n]"
    # These characters occur only inside JSON strings, where the \u escapes mean the same.
    return text.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Merge uptoclaude disagreement entries into the HTML summary."
    )
    parser.add_argument("--html", required=True, type=Path, help="the summary page")
    parser.add_argument(
        "--entries", required=True, type=Path, help="JSON array of entries"
    )
    return parser.parse_args(argv)


def main(argv: list[str], template: Path = TEMPLATE) -> int:
    try:
        args = parse_args(argv)
    except SystemExit as stop:
        return 1 if stop.code else 0
    try:
        entries = read_entries(args.entries)
        source = args.html if args.html.exists() else template
        try:
            text = source.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError) as err:
            raise Unusable(f"cannot read {source}: {err}") from err
        before, block, after = split_page(text)
        existing = read_data(block)
    except Unusable as err:
        print(f"add_changes: {err}", file=sys.stderr)
        return 1
    merged, replaced = merge(existing, entries)
    # A page cut short by a failed write would lose every entry: write aside, then swap.
    temporary = args.html.with_name(args.html.name + ".tmp")
    try:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        temporary.write_bytes((before + dump(merged) + after).encode("utf-8"))
        os.replace(temporary, args.html)
    except OSError as err:
        temporary.unlink(missing_ok=True)
        print(f"add_changes: cannot write {args.html}: {err}", file=sys.stderr)
        return 1
    print(f"ADDED: {len(entries) - replaced}")
    print(f"REPLACED: {replaced}")
    print(f"TOTAL: {len(merged)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
