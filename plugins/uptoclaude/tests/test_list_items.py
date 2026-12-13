"""Tests for list_items.py: the item lines of an RSS feed and of an index page."""

import importlib


def module():
    return importlib.import_module("list_items")


def run(tmp_path, kind, text, base="https://claude.dev"):
    page = tmp_path / "list"
    page.write_text(text, encoding="utf-8")
    return module().main([kind, str(page), base])


FEED = """<rss><channel>
<item><title>A</title><link>https://claude.dev/blog/first-post/</link>
<pubDate>Mon, 07 Dec 2026 23:30:00 -0800</pubDate></item>
<item><link> https://claude.dev/blog/second </link><pubDate>not a date</pubDate></item>
<item><link>https://evil.example/claude.dev</link><pubDate>Tue, 08 Dec 2026 10:00:00 GMT</pubDate></item>
<item><link>https://claude.dev/blog/../x</link><pubDate>Tue, 08 Dec 2026 10:00:00 GMT</pubDate></item>
<item><link>https://claude.dev/a?b=$(id)</link><pubDate>Tue, 08 Dec 2026 10:00:00</pubDate></item>
<item><link>https://claude.dev/a b</link><pubDate>Tue, 08 Dec 2026 10:00:00 GMT</pubDate></item>
<item><title>no link</title><pubDate>Tue, 08 Dec 2026 10:00:00 GMT</pubDate></item>
</channel></rss>"""


def test_rss_prints_utc_date_and_link_and_rejects_unsafe_links(tmp_path, capsys):
    assert run(tmp_path, "rss", FEED) == 0

    assert capsys.readouterr().out.splitlines() == [
        "2026-12-08 | https://claude.dev/blog/first-post/",
        "? | https://claude.dev/blog/second",
        "2026-12-08 | REJECTED 'https://evil.example/claude.dev'",
        "2026-12-08 | REJECTED 'https://claude.dev/blog/../x'",
        "2026-12-08 | REJECTED 'https://claude.dev/a?b=$(id)'",
        "2026-12-08 | ?",
        "2026-12-08 | ?",
    ]


INDEX = """<main>
<a data-listing-row="1" href="/research/harness-design"><h3 class="t">Harness
   design &amp; <em>you</em></h3><time>Dec 8,
   2026</time></a>
<a data-listing-row="2" href="/research/a b"><h3>Spaces</h3><time>Dec 7, 2026</time></a>
<a data-listing-row="3" href="https://other.example/x"><h3>Absolute</h3><time>Dec 6, 2026</time></a>
<a data-listing-row="4" href="/news/no-date"><h3>No date</h3></a>
<a data-listing-row="5" href="/news/ünïcode"><h3>Ünïcode</h3><time>Dec 5, 2026</time></a>
</main>"""


def test_index_prints_one_line_per_complete_row(tmp_path, capsys):
    assert run(tmp_path, "index", INDEX, "https://www.anthropic.com") == 0

    assert capsys.readouterr().out.splitlines() == [
        "Dec 8, 2026 | https://www.anthropic.com/research/harness-design | Harness design & you",
        "Dec 7, 2026 | REJECTED '/research/a b' | Spaces",
        "Dec 5, 2026 | REJECTED '/news/\\xfcn\\xefcode' | Ünïcode",
    ]


def test_nothing_found_prints_nothing(tmp_path, capsys):
    assert run(tmp_path, "index", "<html>changed layout</html>") == 0
    assert run(tmp_path, "rss", "<rss></rss>") == 0

    assert capsys.readouterr().out == ""


def test_bad_base_and_missing_file_exit_1(tmp_path, capsys):
    assert run(tmp_path, "rss", FEED, base="https://claude.dev/") == 1
    assert run(tmp_path, "rss", FEED, base="claude.dev") == 1
    assert module().main(["rss", str(tmp_path / "missing"), "https://claude.dev"]) == 1
    assert module().main(["atom", str(tmp_path / "missing"), "https://claude.dev"]) == 1
    assert capsys.readouterr().out == ""
