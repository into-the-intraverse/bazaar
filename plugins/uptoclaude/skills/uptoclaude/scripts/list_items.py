# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Print the items of a dated source's list, one line per item, for fetch-source.md.

Usage:
    uv run list_items.py rss <feed file> <base>
    uv run list_items.py index <index file> <base>

<base> is the scheme and host of the row's Index URL, such as https://claude.dev.
rss: one `<UTC date of pubDate> | <link>` line per <item>, with `?` for a field it cannot read.
index: one `<date> | <URL> | <title>` line per `data-listing-row` row that has a link starting
with `/`, a heading and a <time>; the URL is <base> plus the link.
A link is printed as it is only if it is <base> followed by nothing but [A-Za-z0-9/._~%-], with
no `.` or `..` segment; any other link is printed as `REJECTED '<link>'` (at most 120
characters, non-ASCII escaped), so it never reaches a command. Each title and date is one line,
its whitespace runs made one space. Nothing printed means nothing found: the caller decides.
Exit codes: 0 ok, 1 bad arguments or an unreadable file.
"""

import argparse
import html
import re
import sys
from datetime import timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

BASE = re.compile(r"https://[a-z0-9.-]+", re.IGNORECASE)


def one_line(text: str) -> str:
    """The text with every whitespace run, line breaks included, as one space."""
    return " ".join(text.split())


def checked(url: str, base: str, shown: str) -> str:
    """The URL when it is safe to put into a command, else `REJECTED '<shown>'`."""
    safe = re.fullmatch(re.escape(base) + r"(/[A-Za-z0-9/._~%-]*)?", url)
    if safe and not {".", ".."} & set(url.split("/")):
        return url
    return "REJECTED " + ascii(shown)[:120]


def rss_items(feed: str, base: str) -> list[str]:
    lines = []
    for item in re.findall(r"<item\b[^>]*>(.*?)</item>", feed, re.S):
        link = re.search(r"<link>\s*([^<\s]+)\s*</link>", item)
        date = re.search(r"<pubDate>([^<]+)</pubDate>", item)
        try:
            when = parsedate_to_datetime(date.group(1).strip())
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
            day = str(when.astimezone(timezone.utc).date())
        except (AttributeError, TypeError, ValueError):
            day = "?"
        url = checked(link.group(1), base, link.group(1)) if link else "?"
        lines.append(f"{day} | {url}")
    return lines


def index_items(page: str, base: str) -> list[str]:
    lines = []
    for row in page.split("data-listing-row=")[1:]:
        link = re.search(r'href="(/[^"]*)"', row)
        title = re.search(r"<h[1-6][^>]*>(.*?)</h[1-6]>", row, re.S)
        date = re.search(r"<time[^>]*>([^<]+)</time>", row)
        if link and title and date:
            url = checked(base + link.group(1), base, link.group(1))
            name = one_line(html.unescape(re.sub(r"<[^>]+>", "", title.group(1))))
            lines.append(f"{one_line(date.group(1))} | {url} | {name}")
    return lines


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="List a dated source's items.")
    parser.add_argument("kind", choices=("rss", "index"), help="an RSS feed or an index page")
    parser.add_argument("file", type=Path, help="the fetched feed or index page")
    parser.add_argument("base", help="scheme and host of the row's Index URL")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    try:
        args = parse_args(argv)
    except SystemExit as stop:
        return 1 if stop.code else 0
    if not BASE.fullmatch(args.base):
        print(f"list_items: base must be https://<host>: {args.base}", file=sys.stderr)
        return 1
    try:
        text = args.file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as err:
        print(f"list_items: cannot read {args.file}: {err}", file=sys.stderr)
        return 1
    items = rss_items if args.kind == "rss" else index_items
    for line in items(text, args.base):
        print(line)
    return 0


if __name__ == "__main__":
    # Titles are not ASCII-only; a Windows pipe defaults to the ANSI code page.
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main(sys.argv[1:]))
