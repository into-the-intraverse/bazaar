"""Tests for add_changes.py. Each test works on files under tmp_path."""

import importlib
import json
import re
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "uptoclaude"
sys.path.insert(0, str(SKILL / "scripts"))

OPEN_TAG = '<script type="application/json" id="uptoclaude-data">'
SHA = "e66977b542e90e14246ddf586410ce82636baa36"
FAKE_TEMPLATE = (
    "<!DOCTYPE html>\n<html><body>\n<p>before</p>\n"
    f"{OPEN_TAG}[]</script>\n"
    "<script>/* page code */</script>\n</body></html>\n"
)


def module():
    return importlib.import_module("add_changes")


def entry(kind, old, period="2026-11-29--2026-12-12", **extra):
    item = {
        "id": f"{period}:{old}",
        "period": period,
        "kind": kind,
        "old_atom": old,
        "old_practice": f"Old practice of {old}.",
        "new_practice": f"New practice for {old}.",
        "source_url": "https://claude.dev/blog/unhobbling-agent-harnesses/",
        "source_date": "2026-12-08",
    }
    if kind in ("proposed", "removed", "open"):
        item["new_atom"] = f"{old}-now"
    if kind in ("proposed", "removed"):
        item["evidence"] = f"Anthropic no longer recommends what {old} says."
        item["evidence_path"] = "raw/claude-blog/2026-12-08-harnesses/article.md"
    if kind == "proposed":
        item["remove"] = f"rm atoms/{old}.md"
    if kind == "removed":
        item["restore"] = (
            f"git restore --source={SHA} --staged --worktree -- atoms/{old}.md"
        )
    item.update(extra)
    return item


def without(item, key):
    return {k: v for k, v in item.items() if k != key}


@pytest.fixture
def template(tmp_path):
    path = tmp_path / "template.html"
    path.write_bytes(FAKE_TEMPLATE.encode("utf-8"))
    return path


def run(tmp_path, html, entries, template, name="entries.json"):
    path = tmp_path / name
    path.write_text(json.dumps(entries), encoding="utf-8")
    argv = ["--html", str(html), "--entries", str(path)]
    return module().main(argv, template=template)


def split_block(text):
    """The text before the data, the data, and the rest, cut where a browser ends the script element."""
    start = text.index(OPEN_TAG) + len(OPEN_TAG)
    end = re.compile("</script", re.IGNORECASE).search(text, start).start()
    return text[:start], text[start:end], text[end:]


def data(html):
    return json.loads(split_block(html.read_text(encoding="utf-8"))[1])


def test_creates_file_from_template(tmp_path, template, capsys):
    html = tmp_path / "digests" / "uptoclaude" / "changes.html"
    entries = [
        entry("revised", "prompting/a"),
        entry("removed", "claude-code/b"),
        entry("open", "claude-code/c"),
        entry("proposed", "claude-code/d"),
    ]

    assert run(tmp_path, html, entries, template) == 0

    before, block, after = split_block(html.read_text(encoding="utf-8"))
    tpl_before, _, tpl_after = split_block(FAKE_TEMPLATE)
    assert (before, after) == (tpl_before, tpl_after)
    assert json.loads(block) == entries
    assert capsys.readouterr().out.splitlines() == [
        "ADDED: 4",
        "REPLACED: 0",
        "TOTAL: 4",
    ]


def test_merges_new_entries_newest_period_first(tmp_path, template, capsys):
    html = tmp_path / "changes.html"
    middle = entry("revised", "prompting/a", period="2026-11-15--2026-11-28")
    assert run(tmp_path, html, [middle], template) == 0
    capsys.readouterr()
    newest = entry("removed", "claude-code/b", period="2026-11-29--2026-12-12")
    oldest = entry("open", "claude-code/c", period="2026-11-01--2026-11-14")
    newest_second = entry("open", "claude-code/d", period="2026-11-29--2026-12-12")

    assert run(tmp_path, html, [oldest, newest, newest_second], template) == 0

    assert data(html) == [newest, newest_second, middle, oldest]
    assert capsys.readouterr().out.splitlines() == [
        "ADDED: 3",
        "REPLACED: 0",
        "TOTAL: 4",
    ]


def test_same_id_is_replaced_not_duplicated(tmp_path, template, capsys):
    html = tmp_path / "changes.html"
    first = entry("removed", "claude-code/b")
    other = entry("revised", "prompting/a")
    assert run(tmp_path, html, [first, other], template) == 0
    capsys.readouterr()
    again = entry("removed", "claude-code/b", new_practice="Corrected new practice.")
    added = entry("open", "claude-code/c")

    assert run(tmp_path, html, [again, added], template) == 0

    assert data(html) == [again, other, added]
    assert capsys.readouterr().out.splitlines() == [
        "ADDED: 1",
        "REPLACED: 1",
        "TOTAL: 3",
    ]


def test_script_closing_tag_in_value_does_not_break_data_block(tmp_path, template):
    html = tmp_path / "changes.html"
    hostile = entry(
        "open",
        "claude-code/c",
        old_practice='Use </script><img src=x onerror=alert(1)> and </SCRIPT >, <!-- & "quotes"',
        new_practice="Back\\slash \\</script> and \u2028 line separator",
    )

    assert run(tmp_path, html, [hostile], template) == 0

    text = html.read_text(encoding="utf-8")
    _, block, after = split_block(text)
    assert "<" not in block and ">" not in block
    assert json.loads(block) == [hostile]
    assert after == split_block(FAKE_TEMPLATE)[2]
    assert text.count(OPEN_TAG) == 1


def test_missing_data_block_exits_1_and_leaves_file(tmp_path, template, capsys):
    html = tmp_path / "changes.html"
    original = "<!DOCTYPE html>\n<html><body><p>no data here</p></body></html>\n"
    html.write_bytes(original.encode("utf-8"))

    assert run(tmp_path, html, [entry("revised", "prompting/a")], template) == 1

    assert html.read_bytes() == original.encode("utf-8")
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "uptoclaude-data" in captured.err


@pytest.mark.parametrize(
    "block",
    [
        "{not json",
        '{"id": "an object, not a list"}',
        '[{"period": "2026-11-29--2026-12-12"}]',
    ],
)
def test_unreadable_data_block_exits_1_and_leaves_file(tmp_path, template, block):
    html = tmp_path / "changes.html"
    original = FAKE_TEMPLATE.replace(f"{OPEN_TAG}[]", f"{OPEN_TAG}{block}")
    html.write_bytes(original.encode("utf-8"))

    assert run(tmp_path, html, [entry("revised", "prompting/a")], template) == 1

    assert html.read_bytes() == original.encode("utf-8")


def test_two_data_blocks_exit_1_and_leave_file(tmp_path, template):
    html = tmp_path / "changes.html"
    original = FAKE_TEMPLATE + f"{OPEN_TAG}[]</script>\n"
    html.write_bytes(original.encode("utf-8"))

    assert run(tmp_path, html, [entry("revised", "prompting/a")], template) == 1

    assert html.read_bytes() == original.encode("utf-8")


def test_bad_entries_file_exits_1(tmp_path, template, capsys):
    html = tmp_path / "changes.html"
    missing = tmp_path / "missing.json"
    not_json = tmp_path / "not.json"
    not_json.write_text("[{", encoding="utf-8")
    not_list = tmp_path / "object.json"
    not_list.write_text(json.dumps(entry("revised", "prompting/a")), encoding="utf-8")

    for path in (missing, not_json, not_list):
        argv = ["--html", str(html), "--entries", str(path)]
        assert module().main(argv, template=template) == 1
        assert capsys.readouterr().out == ""
    assert not html.exists()


@pytest.mark.parametrize(
    "bad",
    [
        entry("replaced", "claude-code/b"),
        entry("removed", "claude-code/b", restore=None),
        without(entry("removed", "claude-code/b"), "restore"),
        without(entry("removed", "claude-code/b"), "evidence"),
        without(entry("removed", "claude-code/b"), "evidence_path"),
        without(entry("proposed", "claude-code/d"), "evidence_path"),
        without(entry("proposed", "claude-code/d"), "remove"),
        entry("proposed", "claude-code/d", restore="git restore -- x"),
        entry("removed", "claude-code/b", remove="rm atoms/claude-code/b.md"),
        without(entry("open", "claude-code/c"), "new_atom"),
        without(entry("removed", "claude-code/b"), "old_practice"),
        entry("revised", "prompting/a", new_atom="prompting/a-now"),
        entry("revised", "prompting/a", evidence="A quote."),
        entry("open", "claude-code/c", restore="git restore -- x"),
        entry("open", "claude-code/c", evidence="A quote."),
        entry("revised", "prompting/a", old_practise="typo in a field name"),
        entry("revised", "prompting/a", old_practice=""),
        entry("revised", "prompting/a", period="2026-12-12"),
        "not an object",
    ],
)
def test_invalid_entry_exits_1_and_writes_nothing(tmp_path, template, bad, capsys):
    html = tmp_path / "changes.html"

    assert run(tmp_path, html, [entry("open", "claude-code/c"), bad], template) == 1

    assert not html.exists()
    assert capsys.readouterr().out == ""


def test_duplicate_id_in_entries_exits_1(tmp_path, template):
    html = tmp_path / "changes.html"
    twice = [entry("open", "claude-code/c"), entry("open", "claude-code/c")]

    assert run(tmp_path, html, twice, template) == 1

    assert not html.exists()


def test_bad_arguments_exit_1(tmp_path, template):
    html = tmp_path / "changes.html"

    assert module().main(["--html", str(html)], template=template) == 1
    assert module().main([], template=template) == 1
    assert not html.exists()


def test_missing_template_exits_1(tmp_path):
    html = tmp_path / "changes.html"

    code = run(
        tmp_path, html, [entry("revised", "prompting/a")], tmp_path / "none.html"
    )

    assert code == 1
    assert not html.exists()


def test_rest_of_file_unchanged(tmp_path, template):
    html = tmp_path / "changes.html"
    before = '<!DOCTYPE html>\r\n<!-- owner note: keep — ü -->\r\n<p class="x">hand edit</p>\n'
    after = '</script>\r\n<script>var y = "</p>";</script>\r\n\r\n'
    existing = [entry("revised", "prompting/a", period="2026-11-15--2026-11-28")]
    html.write_bytes((before + OPEN_TAG + json.dumps(existing) + after).encode("utf-8"))

    assert run(tmp_path, html, [entry("removed", "claude-code/b")], template) == 0

    raw = html.read_bytes().decode("utf-8")
    new_before, block, new_after = split_block(raw)
    assert new_before == before + OPEN_TAG
    assert new_after == after
    assert [item["id"] for item in json.loads(block)] == [
        "2026-11-29--2026-12-12:claude-code/b",
        "2026-11-15--2026-11-28:prompting/a",
    ]


def test_removed_entry_replaces_its_proposal(tmp_path, template, capsys):
    html = tmp_path / "changes.html"
    proposal = entry("proposed", "claude-code/d", evidence='He said "no" — ü \\ ok.')
    assert run(tmp_path, html, [proposal], template) == 0
    capsys.readouterr()
    done = entry("removed", "claude-code/d")

    assert run(tmp_path, html, [done], template) == 0

    assert proposal["id"] == done["id"]
    assert data(html) == [done]
    assert capsys.readouterr().out.splitlines()[1] == "REPLACED: 1"


def test_failed_write_leaves_old_file_intact(tmp_path, template, monkeypatch, capsys):
    html = tmp_path / "changes.html"
    assert run(tmp_path, html, [entry("revised", "prompting/a")], template) == 0
    capsys.readouterr()
    before = html.read_bytes()
    real_write = Path.write_bytes

    def half_write_then_fail(self, data):
        real_write(self, data[: len(data) // 2])
        raise OSError("disk full")

    monkeypatch.setattr(Path, "write_bytes", half_write_then_fail)
    code = run(tmp_path, html, [entry("removed", "claude-code/b")], template)
    monkeypatch.undo()

    assert code == 1
    assert html.read_bytes() == before
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "changes.html",
        "entries.json",
        "template.html",
    ]
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "disk full" in captured.err


def test_shipped_template_is_the_default_and_safe(tmp_path, capsys):
    shipped = (SKILL / "assets" / "changes-template.html").read_text(encoding="utf-8")
    html = tmp_path / "changes.html"
    entries_file = tmp_path / "entries.json"
    entries_file.write_text(
        json.dumps([entry("open", "claude-code/c")]), encoding="utf-8"
    )

    assert module().main(["--html", str(html), "--entries", str(entries_file)]) == 0

    assert shipped.count(OPEN_TAG) == 1
    tpl_before, tpl_block, tpl_after = split_block(shipped)
    assert json.loads(tpl_block) == []
    before, _, after = split_block(html.read_text(encoding="utf-8"))
    assert (before, after) == (tpl_before, tpl_after)
    # Entry text reaches the page only through textContent: no HTML sink anywhere.
    for sink in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write"):
        assert sink not in shipped
    assert re.search(r"\buptoclaude-applied\b", shipped)
    assert "<link" not in shipped and " src=" not in shipped
    # The page has a label for every kind the script accepts.
    for kind in module().REQUIRED:
        assert f'["{kind}", "' in shipped
