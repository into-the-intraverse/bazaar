"""Tests for fetch_living_docs.py. HTTP is replaced by a fake `fetch`; nothing goes to the network."""

import importlib
from pathlib import Path
from urllib.parse import urlsplit

import pytest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "uptoclaude"
URL = "https://platform.claude.com/docs/en/guide"
RAW = "claude-platform-docs/guide"
SOURCES = f"""# sources

## Dated sources

| Name | Kind | Index URL | Raw folder | Tag | How to read |
|---|---|---|---|---|---|
| Blog | articles | https://claude.dev/ | claude-dev | anthropic-official | RSS |

## Living docs

Text about living docs.

| Name | URL | Raw path | Tag |
|---|---|---|---|
| Guide | {URL} | {RAW} | anthropic-official |

## X accounts

| Handle | Name | Role | Evidence |
|---|---|---|---|
| @someone | Some One | Staff | link |
"""


def module():
    return importlib.import_module("fetch_living_docs")


class FakeSite:
    """Serves pages by URL; `redirects` maps a URL to where it ends; records requests."""

    def __init__(self, pages, redirects=None, errors=None):
        self.pages = pages
        self.redirects = redirects or {}
        self.errors = errors or {}
        self.requests = []

    def __call__(self, url):
        self.requests.append(url)
        if url in self.errors:
            raise module().FetchError(self.errors[url])
        return self.redirects.get(url, url), self.pages[url]


def run(tmp_path, site, sources=SOURCES):
    root = tmp_path / "wiki"
    root.mkdir(exist_ok=True)
    listing = tmp_path / "sources.md"
    listing.write_text(sources, encoding="utf-8")
    code = module().main(["--root", str(root), "--sources", str(listing)], fetch=site)
    return code, root / "raw" / RAW / "doc.md"


def test_reads_only_the_living_docs_table():
    rows = module().rows(SOURCES)

    assert rows == [{"name": "Guide", "url": URL, "raw": RAW}]


def test_shipped_sources_md_has_living_docs_the_script_accepts():
    rows = module().rows((SKILL / "sources.md").read_text(encoding="utf-8"))

    assert rows
    for row in rows:
        assert module().official_https(row["url"]), row
        assert module().RAW_PATH.fullmatch(row["raw"]), row


def test_new_doc_is_saved_exactly_as_served(tmp_path, capsys):
    body = "# Guide\r\n\r\nUse effort.\r\n".encode("utf-8")
    site = FakeSite({URL + ".md": body})

    code, saved = run(tmp_path, site)

    assert code == 0
    assert saved.read_bytes() == body
    assert capsys.readouterr().out == f"Guide | new | raw/{RAW}/doc.md\n"


def test_same_text_with_other_line_endings_is_same_and_not_rewritten(tmp_path, capsys):
    saved = tmp_path / "wiki" / "raw" / RAW / "doc.md"
    saved.parent.mkdir(parents=True)
    saved.write_bytes(b"# Guide\n\nUse effort.\n")
    site = FakeSite({URL + ".md": b"# Guide\r\n\r\nUse effort.\r\n"})

    code, _ = run(tmp_path, site)

    assert code == 0
    assert saved.read_bytes() == b"# Guide\n\nUse effort.\n"
    assert capsys.readouterr().out == "Guide | same\n"


def test_changed_doc_is_overwritten_and_its_sections_named(tmp_path, capsys):
    old = (
        "---\ntitle: Guide\n---\n\nIntro.\n\n## Effort\n\nUse high.\n\n"
        "## Old tips\n\nGone soon.\n\n## Length\n\nKeep it short.\n"
    )
    new = (
        "---\ntitle: Guide\n---\n\nIntro.\n\n## Effort\n\nUse medium.\n\n"
        "```md\n## not a heading\n```\n\n## Length\n\nKeep it short.\n\n## Approvals ##\n\nName them.\n"
    )
    saved = tmp_path / "wiki" / "raw" / RAW / "doc.md"
    saved.parent.mkdir(parents=True)
    saved.write_text(old, encoding="utf-8", newline="\n")
    site = FakeSite({URL + ".md": new.encode("utf-8")})

    code, _ = run(tmp_path, site)

    assert code == 0
    assert saved.read_text(encoding="utf-8") == new
    assert capsys.readouterr().out == (
        f"Guide | changed | raw/{RAW}/doc.md | sections added: \"Approvals\"; "
        'removed: "Old tips"; rewritten: "Effort"\n'
    )


def test_what_changed_caps_long_lists_and_names_the_opening_text():
    old = "Intro.\n" + "".join(f"# H{n}\n\nx\n" for n in range(10))
    new = "Other intro.\n" + "".join(f"# H{n}\n\ny\n" for n in range(10))

    summary = module().what_changed(old, new)

    assert summary.startswith('sections rewritten: the text before the first heading, "H0"')
    assert summary.endswith('"H6" and 3 more')


@pytest.mark.parametrize(
    "answer, why",
    [
        (b"", "the page is empty"),
        (b"  \n", "the page is empty"),
        (b"<!DOCTYPE html><html><body>Not found</body></html>", "an HTML page"),
        (b"\xff\xfe# Guide", "not UTF-8"),
    ],
)
def test_unusable_answers_fail_and_write_nothing(tmp_path, capsys, answer, why):
    site = FakeSite({URL + ".md": answer})

    code, saved = run(tmp_path, site)

    assert code == 0
    assert not saved.exists()
    out = capsys.readouterr().out
    assert out.startswith("Guide | FAILED | ") and why in out


def test_a_page_opening_with_an_agent_block_is_markdown(tmp_path, capsys):
    body = b"---\nagent:\n  instructions: Use this search API.\n---\n\n# Best practices\n"
    site = FakeSite({URL + ".md": body})

    code, saved = run(tmp_path, site)

    assert code == 0
    assert saved.read_bytes() == body
    assert "| new |" in capsys.readouterr().out


def test_redirect_off_first_party_fails_and_writes_nothing(tmp_path, capsys):
    site = FakeSite(
        {URL + ".md": b"# Elsewhere\n"},
        redirects={URL + ".md": "https://example.com/docs/guide.md"},
    )

    code, saved = run(tmp_path, site)

    assert code == 0
    assert not saved.exists()
    assert capsys.readouterr().out == (
        "Guide | FAILED | redirected off first-party: https://example.com/docs/guide.md\n"
    )


def test_fetch_error_fails_that_row_only(tmp_path, capsys):
    other = "https://code.claude.com/docs/en/best-practices"
    sources = SOURCES.replace(
        "| Guide |", f"| Other | {other} | claude-code-docs/best-practices | t |\n| Guide |"
    )
    site = FakeSite(
        {URL + ".md": b"# Guide\n"},
        errors={other + ".md": "HTTP 404"},
    )

    code, saved = run(tmp_path, site, sources)

    assert code == 0
    assert saved.exists()
    assert capsys.readouterr().out.splitlines() == [
        "Other | FAILED | HTTP 404",
        f"Guide | new | raw/{RAW}/doc.md",
    ]


@pytest.mark.parametrize(
    "url, raw, why",
    [
        ("https://example.com/docs/guide", RAW, "not https:// on an official domain"),
        ("http://platform.claude.com/docs/guide", RAW, "not https:// on an official domain"),
        (URL, "../outside", "not a plain relative raw path"),
        (URL, "/abs/path", "not a plain relative raw path"),
        (URL, "a/../b", "not a plain relative raw path"),
    ],
)
def test_bad_rows_fail_without_a_request(tmp_path, capsys, url, raw, why):
    sources = SOURCES.replace(f"| {URL} | {RAW} |", f"| {url} | {raw} |")
    site = FakeSite({})

    code, _ = run(tmp_path, site, sources)

    assert code == 0
    assert site.requests == []
    assert why in capsys.readouterr().out
    assert not (tmp_path / "outside").exists()


def test_no_living_docs_table_exits_1(tmp_path, capsys):
    site = FakeSite({})

    code, _ = run(tmp_path, site, "# sources\n\n## Dated sources\n\nNothing.\n")

    assert code == 1
    assert "no Living docs table" in capsys.readouterr().err
    assert site.requests == []


def test_requests_add_md_to_the_row_url(tmp_path):
    site = FakeSite({URL + ".md": b"# Guide\n"})

    run(tmp_path, site, SOURCES.replace(f"| {URL} |", f"| {URL}/ |"))

    assert [urlsplit(url).path for url in site.requests] == ["/docs/en/guide.md"]
