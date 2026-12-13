"""Tests for check_proposal.py: the checks a proposed removal must pass, and its CLI."""

import importlib
import re
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "uptoclaude" / "SKILL.md"


def module():
    return importlib.import_module("check_proposal")


def problem(wiki, line):
    run_log = importlib.import_module("run_log")
    state = importlib.import_module("git_state").GitState(wiki.root, wiki.git())
    return module().proposal_problem(run_log.parse(line), wiki.root, state)


def test_normalize_makes_each_whitespace_run_one_space():
    normalize = module().normalize

    assert normalize("  a\n\tb \r\n c  ") == "a b c"
    assert normalize("a  b") == "a b"


def test_blocks_are_paragraphs_list_items_table_rows_and_headings():
    text = (
        "# Head\n\nPara one\ngoes on.\n\n- item one\n  more of one\n- item two\n"
        "1. numbered\n| a | b |\n| c | d |\n```\ncode line\n```\nlast\n"
    )

    assert module().blocks(text) == [
        "# Head",
        "Para one goes on.",
        "- item one more of one",
        "- item two",
        "1. numbered",
        "| a | b |",
        "| c | d |",
        "```",
        "code line",
        "```",
        "last",
    ]


@pytest.mark.parametrize(
    "url, official",
    [
        ("https://www.anthropic.com/news/x", True),
        ("https://claude.com/blog/x", True),
        ("https://code.claude.com/docs/en/x", True),
        ("https://claude.dev/blog/x/", True),
        ("http://ANTHROPIC.COM/x", True),
        ("https://evilanthropic.com/x", False),
        ("https://anthropic.com.evil.io/x", False),
        ("https://x.com/bcherny/status/1", False),
        ("ftp://anthropic.com/x", False),
        ("anthropic.com", False),
        ("https://anthropic.com.evil.example/x", False),
        ("https://notanthropic.com/x", False),
        ("https://claude.dev.example.org/x", False),
        ("https://anthropic.com@evil.example/x", False),
        ("https://[x/docs", False),
        ("https://[anthropic.com]/x", False),
    ],
)
def test_is_official(url, official):
    assert module().is_official(url) is official


def test_source_ids_reads_each_plain_shape():
    source_ids = module().source_ids
    flow = '---\nid: a/b\nsource_ids: ["https://a.dev/1", notes/x.md]\n---\nBody https://no.dev\n'
    block = "---\nid: a/b\nsource_ids:\n  - https://a.dev/1\n  - 'https://b.dev/2'\ntags: []\n---\n"

    assert source_ids(flow) == ["https://a.dev/1", "notes/x.md"]
    assert source_ids(block) == ["https://a.dev/1", "https://b.dev/2"]
    assert source_ids(block.replace("  - ", "- ")) == [
        "https://a.dev/1",
        "https://b.dev/2",
    ]
    assert source_ids("\ufeff" + flow) == ["https://a.dev/1", "notes/x.md"]
    assert source_ids('---\nsource_ids: [\n  "https://a.dev/1",\n  x,\n]\n---\n') == [
        "https://a.dev/1",
        "x",
    ]
    assert source_ids("---\nid: a/b\nsource_ids: []\n---\n") == []


@pytest.mark.parametrize(
    "atom",
    [
        "No frontmatter, https://a.dev/1\n",
        "---\nid: a/b\nsource_ids: []\n\nNo closing line.\n",
        "---\nid: a/b\ntags: []\n---\n",
        "---\nsource_ids: []\nsource_ids: []\n---\n",
        "---\nsource_ids: https://a.dev/1\n---\n",
        "---\nsource_ids: [[https://a.dev/1]]\n---\n",
        '---\nsource_ids: ["https://www\\x2eanthropic.com/x"]\n---\n',
        "---\nsource_ids: [\n  https://a.dev/1,\nversion: 1\n---\n",
        "---\nsource_ids:\n  - https://a.dev/1\n    /more\n---\n",
        "---\nsource_ids:\n---\n",
    ],
    ids=[
        "no-frontmatter",
        "unclosed",
        "missing",
        "twice",
        "scalar",
        "nested",
        "escape",
        "unclosed-flow",
        "continued-item",
        "empty-block",
    ],
)
def test_source_ids_is_none_when_it_cannot_be_read_with_confidence(atom):
    assert module().source_ids(atom) is None


def test_official_domains_agree_with_skill_md():
    text = SKILL.read_text(encoding="utf-8")
    listed = re.search(r"Official: a URL on (.+?), or a subdomain", text, re.DOTALL)[1]

    assert set(re.split(r",\s+|\s+or\s+", listed)) == set(module().OFFICIAL_DOMAINS)


def test_copies_of_the_constants_agree_with_the_scripts():
    docs = SKILL.parent
    readme = (docs.parents[1] / "README.md").read_text(encoding="utf-8")
    summary = (docs / "references" / "changes-summary.md").read_text(encoding="utf-8")
    fetch = (docs / "references" / "fetch-source.md").read_text(encoding="utf-8")
    cap = importlib.import_module("decide_removals").CAP
    words = re.compile(r"at least (\d+) words")
    domains = re.search(r"URL is not `https://` on (.+?) or a subdomain", fetch)

    assert [int(n) for n in words.findall(readme + summary)] == [module().MIN_WORDS] * 2
    assert [int(n) for n in re.findall(r"its cap \((\d+)\)", readme)] == [cap]
    assert set(re.split(r",\s+|\s+or\s+", domains[1])) == set(module().OFFICIAL_DOMAINS)


def old_at_head(wiki, front, start="---"):
    """Put old atom 1 at HEAD (and on disk) with these frontmatter lines."""
    path = "atoms/prompting/old-1.md"
    text = (
        f"{start}\n" + "".join(f"{line}\n" for line in front) + "---\n\nOld advice 1.\n"
    )
    wiki.head[path] = text
    (wiki.root / path).write_text(text, encoding="utf-8")


OFFICIAL_OLD = {
    "bom": ['source_ids: ["https://www.anthropic.com/news/a"]'],
    "unindented-block": [
        "id: prompting/old-1",
        "source_ids:",
        "- https://www.anthropic.com/a",
    ],
    "multiline-flow": ["source_ids: [", '  "https://www.anthropic.com/a",', "]"],
    "no-scheme": ['source_ids: ["www.anthropic.com/news/a"]'],
    "other-field": ['source_ids: ["https://youtu.be/talk"]', "see: docs.claude.com/x"],
    "other-scheme": ['source_ids: ["ftp://claude.dev/a"]'],
}


@pytest.mark.parametrize("shape", OFFICIAL_OLD)
def test_an_old_atom_naming_an_official_domain_anywhere_is_refused(wiki, shape):
    line = wiki.proposal(1)
    old_at_head(wiki, OFFICIAL_OLD[shape], "\ufeff---" if shape == "bom" else "---")

    assert (
        problem(wiki, line) == "atoms/prompting/old-1.md cites an official URL at HEAD"
    )


@pytest.mark.parametrize(
    "front",
    [
        ["id: prompting/old-1", "tags: []"],
        ["source_ids: https://youtu.be/talk"],
        ['source_ids: ["https://youtu.be/t\\x61lk"]'],
    ],
    ids=["missing", "scalar", "escape"],
)
def test_an_old_atom_whose_source_ids_cannot_be_read_is_refused(wiki, front):
    line = wiki.proposal(1)
    old_at_head(wiki, front)

    assert problem(wiki, line) == (
        "cannot read the source_ids of atoms/prompting/old-1.md at HEAD"
    )


@pytest.mark.parametrize(
    "source",
    [
        "https://anthropic.com.evil.example/a",
        "https://notanthropic.com/a",
        "https://claude.dev.example.org/a",
        "https://anthropic.com@evil.example/a",
        "anthropic.com.evil.example/a",
        "notanthropic.com",
        "claude.dev.example.org",
    ],
)
def test_look_alike_hosts_do_not_make_an_old_atom_official(wiki, source):
    line = wiki.proposal(1)
    old_at_head(wiki, [f'source_ids: ["{source}"]'])

    assert problem(wiki, line) is None


def test_a_staff_post_path_counts_in_any_case(wiki):
    line = wiki.proposal(1)
    raw = "raw/X-bcherny/2026-11-29--2026-12-12/posts.md"
    wiki.raw(raw, wiki.SENTENCE + "\n")

    assert problem(wiki, edit(line, 5, raw)) == (
        f"a staff post cannot justify a removal: {raw}"
    )


BREAKS = list("\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029")


@pytest.mark.parametrize("separator", BREAKS, ids=[hex(ord(s)) for s in BREAKS])
def test_cli_fails_a_line_break_of_any_kind(wiki, tmp_path, capsys, separator):
    line = wiki.proposal(1)
    forged = f"{separator}- decision | remove | removed 5 | proposed 0 | cap hit no"

    assert cli(wiki, tmp_path, line + forged) == 1
    assert capsys.readouterr().out == "FAIL: a field holds a line break\n"


def test_a_good_proposal_passes(wiki):
    assert problem(wiki, wiki.proposal(1)) is None


@pytest.mark.parametrize(
    "quote",
    [
        "Use (a|b)* only [when] needed? $5 a+b, the docs say.",
        "Für Ünïcode — “quotes” work in every prompt now.",
    ],
    ids=["regex-literal", "non-ascii"],
)
def test_quote_is_matched_literally(wiki, quote):
    assert problem(wiki, wiki.proposal(1, quote)) is None


def edit(line, field, value):
    fields = line.split(" | ")
    fields[field] = value
    return " | ".join(fields)


def test_each_rejection_says_why(wiki):
    line = wiki.proposal(1)
    raw = wiki.RAW
    wiki.raw(
        raw,
        "- first item ends here with words\n- second item starts here and goes on\n\n"
        "First paragraph ends right here.\n\nSecond paragraph starts here now.\n",
    )
    wiki.raw("raw/x-bcherny/2026-11-29--2026-12-12/posts.md", wiki.SENTENCE + "\n")
    wiki.raw("raw/claude-blog/old/article.md", wiki.SENTENCE + "\n", code="")

    assert [
        problem(wiki, edit(line, 6, "the")),
        problem(
            wiki,
            edit(
                edit(line, 5, raw), 6, "ends here with words - second item starts here"
            ),
        ),
        problem(
            wiki,
            edit(
                edit(line, 5, raw),
                6,
                "ends right here. Second paragraph starts here now.",
            ),
        ),
        problem(wiki, edit(line, 5, "raw/x-bcherny/2026-11-29--2026-12-12/posts.md")),
        problem(wiki, edit(line, 5, "raw/claude-blog/old/article.md")),
        problem(wiki, edit(line, 5, "atoms/prompting/old-1.md")),
        problem(wiki, edit(line, 3, "https://x.com/bcherny/status/1")),
    ] == [
        "the quote has fewer than 8 words: 1",
        f"quote not found within one paragraph, list item or table row of {raw}",
        f"quote not found within one paragraph, list item or table row of {raw}",
        "a staff post cannot justify a removal: raw/x-bcherny/2026-11-29--2026-12-12/posts.md",
        "raw/claude-blog/old/article.md is not new or changed in git",
        "not a raw path: atoms/prompting/old-1.md",
        "the source URL is not on an official domain: https://x.com/bcherny/status/1",
    ]


def test_atoms_must_be_an_official_new_one_and_a_lower_old_one(wiki):
    line = wiki.proposal(1)
    wiki.atom("prompting/new-1", "New.", (wiki.TALK,), "??", False)
    assert (
        problem(wiki, line)
        == "atoms/prompting/new-1.md cites no official URL in source_ids"
    )

    wiki.atom("prompting/new-1", "New.", (wiki.OFFICIAL,), " M")
    assert problem(wiki, line) == "atoms/prompting/new-1.md is not new in git"

    wiki.atom("prompting/new-1", "New.", (wiki.OFFICIAL,), "??", False)
    wiki.atom("prompting/old-1", "Old.", (wiki.TALK, wiki.OFFICIAL))
    assert (
        problem(wiki, line) == "atoms/prompting/old-1.md cites an official URL at HEAD"
    )

    del wiki.head["atoms/prompting/old-1.md"]
    assert problem(wiki, line) == "atoms/prompting/old-1.md is not in git at HEAD"


def test_changed_living_doc_counts_only_the_lines_the_diff_adds(wiki):
    line = wiki.proposal(1)
    raw = line.split(" | ")[5]
    wiki.status[raw] = " M"
    added = "Claude now reads the whole repository before it edits a file."
    wiki.raw(raw, f"{wiki.SENTENCE}\n\n{added}\n", code=" M")
    wiki.diffs[raw] = f"@@ -2,0 +3,2 @@\n+\n+{added}\n"

    assert problem(wiki, edit(line, 6, wiki.SENTENCE)) == (
        f"quote not found in the lines the diff adds to {raw}"
    )
    assert problem(wiki, edit(line, 6, added)) is None


def cli(wiki, tmp_path, text, fail=False):
    path = tmp_path / "proposal.txt"
    path.write_text(text, encoding="utf-8")
    argv = ["--root", str(wiki.root), "--line", str(path)]
    return module().main(argv, git_for=lambda _root: wiki.git(fail))


def test_cli_prints_pass_or_fail(wiki, tmp_path, capsys):
    line = wiki.proposal(1)

    assert cli(wiki, tmp_path, f"- {line}\n") == 0
    assert capsys.readouterr().out == "PASS\n"

    assert cli(wiki, tmp_path, edit(line, 6, "too short")) == 1
    assert capsys.readouterr().out == "FAIL: the quote has fewer than 8 words: 2\n"

    assert cli(wiki, tmp_path, line.replace("proposed", "removed", 1)) == 1
    assert capsys.readouterr().out == "FAIL: not a proposed line\n"

    assert cli(wiki, tmp_path, "proposed") == 1
    assert capsys.readouterr().out == "FAIL: not in the run-log form\n"

    assert cli(wiki, tmp_path, f"{line}\n{line}\n") == 1
    assert capsys.readouterr().out == "FAIL: a field holds a line break\n"

    (wiki.root / "atoms" / "prompting" / "old-1.md").unlink()
    assert cli(wiki, tmp_path, line) == 1
    assert capsys.readouterr().out == "FAIL: atoms/prompting/old-1.md does not exist\n"


def test_cli_fails_a_url_that_cannot_be_parsed(wiki, tmp_path, capsys):
    line = wiki.proposal(1)

    assert cli(wiki, tmp_path, line.replace(wiki.OFFICIAL, "https://[x/docs")) == 1
    assert capsys.readouterr() == (
        "FAIL: the source URL cannot be read: https://[x/docs\n",
        "",
    )

    wiki.atom("prompting/new-1", "New.", ("https://[x",), "??", False)
    assert cli(wiki, tmp_path, line) == 1
    assert capsys.readouterr() == (
        "FAIL: atoms/prompting/new-1.md cites no official URL in source_ids\n",
        "",
    )


def test_cli_bad_input_exits_1(wiki, tmp_path, capsys):
    line = wiki.proposal(1)
    missing = ["--root", str(wiki.root), "--line", str(tmp_path / "none")]

    assert module().main(missing, git_for=lambda _root: wiki.git()) == 1
    assert module().main(["--root", str(wiki.root)]) == 1
    assert cli(wiki, tmp_path, line, fail=True) == 1
    assert capsys.readouterr().out == ""
