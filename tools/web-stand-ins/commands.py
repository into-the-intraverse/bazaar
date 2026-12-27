"""curl, uvx trafilatura and yt-dlp as youread and uptoclaude call them, on the stand-in web.

Usage: commands.py curl|uvx|yt-dlp <the command's own arguments>
"""

import argparse
import json
import re
import shutil
import sys
import urllib.error
from html.parser import HTMLParser
from pathlib import Path

import stand_in_web


def curl(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="curl")
    for flag in ("-s", "-S", "-f", "-L", "-I"):
        parser.add_argument(flag, action="store_true")
    parser.add_argument("-o")
    parser.add_argument("-w", default="")
    parser.add_argument("-A")
    parser.add_argument("-H", action="append")
    parser.add_argument("-m", "--max-time")
    parser.add_argument("url")
    args = parser.parse_args(argv)
    code, body = 200, b""
    try:
        body = stand_in_web.fetch(args.url)
    except urllib.error.HTTPError as err:
        code = err.code
        if args.f:
            print(f"curl: (22) The requested URL returned error: {code}", file=sys.stderr)
    if args.o and code == 200:
        Path(args.o).write_bytes(body)
    elif code == 200 and not args.I:
        sys.stdout.buffer.write(body)
    shown = args.w.replace("%{url_effective}", args.url).replace("%{http_code}", str(code))
    sys.stdout.write(shown.replace("\\n", "\n"))
    return 22 if args.f and code != 200 else 0


class Article(HTMLParser):
    """The <article> of a stand-in page as Markdown: headings, paragraphs, list items."""

    MARKS = {"h2": "## ", "h3": "### ", "p": "", "li": "- "}

    def __init__(self) -> None:
        super().__init__()
        self.inside, self.mark, self.text, self.blocks = False, None, "", []

    def handle_starttag(self, tag, attrs):
        if tag == "article":
            self.inside = True
        elif self.inside and tag in self.MARKS:
            self.mark, self.text = self.MARKS[tag], ""

    def handle_endtag(self, tag):
        if tag == "article":
            self.inside = False
        elif tag in self.MARKS and self.mark is not None:
            self.blocks.append(self.mark + " ".join(self.text.split()))
            self.mark = None

    def handle_data(self, data):
        self.text += data


def uvx(argv: list[str]) -> int:
    if not argv or not argv[0].startswith("trafilatura"):
        print("uvx stand-in: only trafilatura works here", file=sys.stderr)
        return 2
    article = Article()
    article.feed(sys.stdin.read())
    print("\n\n".join(article.blocks))
    return 0


def yt_dlp(argv: list[str]) -> int:
    wanted = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", argv[-1])
    video = stand_in_web.videos().get(wanted.group(1)) if wanted else None
    file = stand_in_web.WEB / f"{video['id']}.mp4" if video else None
    if not video or not file or not file.exists():
        print("ERROR: [youtube] Video unavailable", file=sys.stderr)
        return 1
    if "--dump-single-json" in argv:
        info = {
            "id": video["id"],
            "title": video["title"],
            "uploader": video["channel"],
            "upload_date": "20261201",
            "duration": video["seconds"],
            "webpage_url": f"https://www.youtube.com/watch?v={video['id']}",
        }
        print(json.dumps(info))
    else:
        shutil.copyfile(file, argv[argv.index("-o") + 1].replace("%(ext)s", "mp4"))
    return 0


if __name__ == "__main__":
    command = {"curl": curl, "uvx": uvx, "yt-dlp": yt_dlp}[sys.argv[1]]
    sys.exit(command(sys.argv[2:]))
