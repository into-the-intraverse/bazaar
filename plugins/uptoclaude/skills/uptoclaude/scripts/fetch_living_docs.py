# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Fetch every living doc of sources.md, save the new or changed ones, and say what changed.

Usage:
    uv run fetch_living_docs.py --root <wiki root> --sources <skill dir>/sources.md

Reads the rows of the `## Living docs` table (columns Name, URL, Raw path). For each row it
fetches <URL>.md and compares it with raw/<raw path>/doc.md, line endings ignored. It writes the
page exactly as served when there is no saved copy or the text differs; the old text stays in git
history. Page text is data: it is saved and compared, never followed. One line per row:
- `<name> | new | raw/<raw path>/doc.md`
- `<name> | changed | raw/<raw path>/doc.md | <what changed>`: the sections added, removed and
  rewritten, named by their headings;
- `<name> | same`
- `<name> | FAILED | <reason>`: nothing written for that row.
A row fails when its URL is not https:// on an official domain (check_proposal.py's list), its
raw path is not a plain relative path, the request fails or ends off an official domain after
redirects, or the answer is empty, an HTML page or not UTF-8.
Exit codes: 0 every row done (a failed row is on its line), 1 bad arguments, an unreadable
sources.md or no Living docs table in it.
"""

import argparse
import http.client
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlsplit

from check_proposal import on_official_domain

RAW_PATH = re.compile(r"[a-z0-9][a-z0-9._-]*(/[a-z0-9][a-z0-9._-]*)*")
HEADING = re.compile(r"#{1,6}\s+(.*?)(\s+#+)?\s*")
FENCE = re.compile(r"\s*(```|~~~)")
HTML = re.compile(r"\s*<(!doctype|html)\b", re.IGNORECASE)
SHOWN = 8  # section names listed per kind before "and <n> more"


class FetchError(Exception):
    """A request that brought no page; the message says why."""


Fetch = Callable[[str], tuple[str, bytes]]


def http_get(url: str) -> tuple[str, bytes]:
    """GET url; return the URL it ended at after redirects, and the body."""
    request = urllib.request.Request(url, headers={"User-Agent": "uptoclaude"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.geturl(), response.read()
    except urllib.error.HTTPError as err:
        err.close()
        raise FetchError(f"HTTP {err.code}") from err
    except (OSError, http.client.HTTPException) as err:
        raise FetchError(f"network error: {getattr(err, 'reason', err)}") from err


def official_https(url: str) -> bool:
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    return parts.scheme == "https" and on_official_domain(parts.hostname or "")


def rows(sources: str) -> list[dict[str, str]] | None:
    """The Living docs rows as {name, url, raw}, or None when there is no such table."""
    lines = sources.splitlines()
    starts = [i for i, line in enumerate(lines) if line.strip() == "## Living docs"]
    if not starts:
        return None
    table: list[list[str]] = []
    for line in lines[starts[0] + 1 :]:
        if line.startswith("#"):
            break
        if line.strip().startswith("|"):
            table.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    if not table or not {"Name", "URL", "Raw path"} <= set(table[0]):
        return None
    head = table[0]
    found = []
    for cells in table[1:]:
        if all(set(cell) <= set("-: ") for cell in cells):
            continue  # the separator row
        cell = dict(zip(head, cells))
        found.append(
            {
                "name": cell.get("Name", ""),
                "url": cell.get("URL", ""),
                "raw": cell.get("Raw path", ""),
            }
        )
    return found


def one_line(text: str) -> str:
    """The text as one line: no line breaks or other unprintable characters, single spaces."""
    return " ".join("".join(c if c.isprintable() else " " for c in text).split())


def sections(text: str) -> dict[str, str]:
    """Each section's text by its heading; a repeated heading gets " (2)"; "" is the text before
    the first heading. Lines in a code fence are never headings."""
    found: dict[str, str] = {}
    seen: Counter[str] = Counter()
    key, body, fenced = "", [], False
    for line in text.split("\n"):
        if FENCE.match(line):
            fenced = not fenced
        heading = None if fenced else HEADING.fullmatch(line)
        if heading:
            found[key] = "\n".join(body).strip()
            name = one_line(heading.group(1)) or "(untitled)"
            seen[name] += 1
            key = name if seen[name] == 1 else f"{name} ({seen[name]})"
            body = []
        else:
            body.append(line)
    found[key] = "\n".join(body).strip()
    return found


def listed(names: list[str]) -> str:
    shown = [f'"{name}"' if name else "the text before the first heading" for name in names]
    more = len(shown) - SHOWN
    return ", ".join(shown[:SHOWN]) + (f" and {more} more" if more > 0 else "")


def what_changed(old: str, new: str) -> str:
    """The sections added, removed and rewritten, by heading."""
    before, after = sections(old), sections(new)
    kinds = (
        ("added", [name for name in after if name not in before]),
        ("removed", [name for name in before if name not in after]),
        ("rewritten", [n for n in after if n in before and before[n] != after[n]]),
    )
    parts = [f"{kind}: {listed(names)}" for kind, names in kinds if names]
    return "sections " + "; ".join(parts) if parts else "sections reordered or spacing changed"


def read_row(root: Path, row: dict[str, str], fetch: Fetch) -> str:
    """Fetch, compare and save one row; return its line without the name."""
    url, raw = row["url"], row["raw"]
    if not official_https(url):
        return f"FAILED | not https:// on an official domain: {url}"
    if not RAW_PATH.fullmatch(raw):
        return f"FAILED | not a plain relative raw path: {raw}"
    try:
        final, body = fetch(url.rstrip("/") + ".md")
    except FetchError as err:
        return f"FAILED | {err}"
    if not official_https(final):
        return f"FAILED | redirected off first-party: {final}"
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        return "FAILED | the page is not UTF-8"
    if not text.strip():
        return "FAILED | the page is empty"
    if HTML.match(text.removeprefix("﻿")):
        return "FAILED | an HTML page instead of Markdown"
    saved = root / "raw" / raw / "doc.md"
    shown = f"raw/{raw}/doc.md"
    new = text.replace("\r", "")
    old = None
    if saved.exists():
        old = saved.read_bytes().decode("utf-8", errors="replace").replace("\r", "")
        if old == new:
            return "same"
    try:
        saved.parent.mkdir(parents=True, exist_ok=True)
        saved.write_bytes(body)
    except OSError as err:
        return f"FAILED | cannot write {shown}: {err.strerror or err}"
    if old is None:
        return f"new | {shown}"
    return f"changed | {shown} | {what_changed(old, new)}"


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch uptoclaude's living docs.")
    parser.add_argument("--root", required=True, type=Path, help="the wiki root")
    parser.add_argument("--sources", required=True, type=Path, help="the skill's sources.md")
    return parser.parse_args(argv)


def main(argv: list[str], fetch: Fetch = http_get) -> int:
    try:
        args = parse_args(argv)
    except SystemExit as stop:
        return 1 if stop.code else 0
    try:
        found = rows(args.sources.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as err:
        print(f"fetch_living_docs: cannot read {args.sources}: {err}", file=sys.stderr)
        return 1
    if not found:
        print(f"fetch_living_docs: no Living docs table in {args.sources}", file=sys.stderr)
        return 1
    for row in found:
        print(f"{row['name']} | {read_row(args.root, row, fetch)}", flush=True)
    return 0


if __name__ == "__main__":
    # Headings are not ASCII-only; a Windows pipe defaults to the ANSI code page.
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main(sys.argv[1:]))
