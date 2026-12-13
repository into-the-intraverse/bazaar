"""Tests for build_changes.py. git is faked; atom and raw files live under tmp_path."""

import importlib
import json

import pytest

URL = "https://code.claude.com/docs/en/best-practices"


def module():
    return importlib.import_module("build_changes")


def run(wiki, note, fail=False):
    out = wiki.root.parent / "entries.json"
    argv = ["--root", str(wiki.root), "--note", str(note), "--out", str(out)]
    return module().main(argv, git_for=lambda _root: wiki.git(fail)), out


def removal(wiki, line):
    """Delete the proposal's old atom the way decide_removals.py does; return its removed line."""
    old = line.split(" | ")[1]
    (wiki.root / "atoms" / f"{old}.md").unlink()
    wiki.status[f"atoms/{old}.md"] = " D"
    return line.replace("proposed", "removed", 1)


def decision(mode="remove", removed=1, proposed=0, cap="no"):
    return (
        f"decision | {mode} | removed {removed} | proposed {proposed} | cap hit {cap}"
    )


def test_keeps_confirmed_lines_and_builds_entries(wiki, capsys):
    old_claim = 'Use "plan mode" \\ always → ü'
    quote = 'Plan mode | is "not" needed \\ for small edits — ever, in any repo.'
    wiki.atom(
        "prompting/xml-tags", "Use XML tags where sections could blur.", code=" M"
    )
    wiki.head["atoms/prompting/xml-tags.md"] = wiki.head[
        "atoms/prompting/xml-tags.md"
    ].replace("Use XML tags where sections could blur.", "Wrap everything in XML.")
    first = wiki.proposal(1, quote)
    wiki.atom("prompting/old-1", old_claim)
    second = wiki.proposal(2)
    wiki.atom("claude-code/official", "Official claim stays.", (URL,))
    wiki.atom("claude-code/staff-view", "Staff view disputes it.", code="??")
    removed = removal(wiki, first)
    lines = [
        f"revised | prompting/xml-tags | {URL} | read 2026-12-13",
        first,
        second,
        "open | claude-code/official | claude-code/staff-view | https://x.com/a/status/1 | 2026-12-09 | quote not found",
        "ingest done",
        removed,
        decision(removed=1, proposed=1),
    ]
    note = wiki.note(lines, done=False)

    code, out = run(wiki, note)

    assert code == 0
    assert capsys.readouterr().out.splitlines() == [
        f"KEPT: {lines[0]}",
        f"KEPT: {second}",
        f"KEPT: {lines[3]}",
        f"KEPT: {removed}",
        "ENTRIES: 4",
    ]
    revised, proposed, opened, gone = json.loads(out.read_text(encoding="utf-8"))
    assert revised == {
        "id": f"{wiki.PERIOD}:prompting/xml-tags",
        "period": wiki.PERIOD,
        "kind": "revised",
        "old_atom": "prompting/xml-tags",
        "old_practice": "Wrap everything in XML.",
        "new_practice": "Use XML tags where sections could blur.",
        "source_url": URL,
        "source_date": "read 2026-12-13",
    }
    assert proposed == {
        "id": f"{wiki.PERIOD}:prompting/old-2",
        "period": wiki.PERIOD,
        "kind": "proposed",
        "old_atom": "prompting/old-2",
        "new_atom": "prompting/new-2",
        "old_practice": "Old advice 2 from a talk.",
        "new_practice": "New advice 2.",
        "evidence": second.split(" | ", 6)[6],
        "evidence_path": "raw/claude-platform-docs/guide-2/doc.md",
        "source_url": wiki.OFFICIAL,
        "source_date": "read 2026-12-13",
        "remove": "rm atoms/prompting/old-2.md",
    }
    assert opened["id"] == f"{wiki.PERIOD}:claude-code/official:claude-code/staff-view"
    assert "evidence" not in opened
    assert gone == {
        "id": f"{wiki.PERIOD}:prompting/old-1",
        "period": wiki.PERIOD,
        "kind": "removed",
        "old_atom": "prompting/old-1",
        "new_atom": "prompting/new-1",
        "old_practice": old_claim,
        "new_practice": "New advice 1.",
        "evidence": quote,
        "evidence_path": "raw/claude-platform-docs/guide-1/doc.md",
        "source_url": wiki.OFFICIAL,
        "source_date": "read 2026-12-13",
        "restore": wiki.restore("atoms/prompting/old-1.md"),
    }


def test_leaves_out_lines_git_or_the_sources_do_not_confirm(wiki, capsys):
    wiki.atom("prompting/same", "Unchanged.")
    wiki.atom("claude-code/new", "New claim.", code="??", at_head=False)
    short = wiki.proposal(1).rsplit(" | ", 1)[0] + " | Too short to count."
    lines = [
        f"revised | prompting/same | {URL} | 2026-12-10",
        f"open | claude-code/missing | claude-code/new | {URL} | 2026-12-10",
        f"revised | ../../secret | {URL} | 2026-12-10",
        "proposed",
        "propsed | prompting/a | prompting/b | u | d | raw/x.md | q",
        short,
    ]
    note = wiki.note(lines)

    code, out = run(wiki, note)

    assert code == 0
    assert capsys.readouterr().out.splitlines() == [
        f"LEFT OUT: {lines[0]} (atoms/prompting/same.md is not changed in git)",
        f"LEFT OUT: {lines[1]} (atoms/claude-code/missing.md does not exist)",
        f"LEFT OUT: {lines[2]} (not an atom id: ../../secret)",
        "LEFT OUT: proposed (not in the run-log form)",
        f"LEFT OUT: {lines[4]} (unknown kind)",
        f"LEFT OUT: {short} (the quote has fewer than 8 words: 4)",
        "ENTRIES: 0",
    ]
    assert not out.exists()


def test_removed_line_takes_its_proposal_id(wiki, capsys):
    line = wiki.proposal(1)
    removed = removal(wiki, line)
    note = wiki.note([line, "ingest done", removed, decision()], done=False)

    code, out = run(wiki, note)

    assert code == 0
    assert capsys.readouterr().out.splitlines() == [f"KEPT: {removed}", "ENTRIES: 1"]
    (only,) = json.loads(out.read_text(encoding="utf-8"))
    assert (only["id"], only["kind"]) == (f"{wiki.PERIOD}:prompting/old-1", "removed")


def test_removed_line_without_its_quote_is_unverified(wiki, capsys):
    line = wiki.proposal(1)
    removed = removal(wiki, line)
    raw = line.split(" | ")[5]
    wiki.raw(raw, "The page now says something else entirely.\n")
    note = wiki.note([line, "ingest done", removed, decision()], done=False)

    code, out = run(wiki, note)

    assert code == 0
    path = "atoms/prompting/old-1.md"
    assert capsys.readouterr().out.splitlines() == [
        f"UNVERIFIED: {path} | quote not found within one paragraph, list item or table row of {raw} | {wiki.restore(path)}",
        "ENTRIES: 0",
    ]
    assert not out.exists()


@pytest.mark.parametrize(
    "mode, last, extra, why",
    [
        ("propose", [decision("propose", 0, 1)], [], "the run is in propose mode"),
        ("remove", [], [], "no decision line allows a removal"),
        (
            "remove",
            [decision(removed=0, proposed=1, cap="yes")],
            [],
            "the decision line says the cap was hit",
        ),
        (
            "remove",
            [decision(removed=0)],
            [],
            "the decision line allows 0 removals, the run log has 1",
        ),
        ("remove", [decision()], ["no proposal"], "no proposed line matches it"),
    ],
    ids=["propose-mode", "no-decision", "cap-hit", "count", "no-proposal"],
)
def test_removed_lines_the_decision_does_not_allow_are_flagged_first(
    wiki, capsys, mode, last, extra, why
):
    line = wiki.proposal(1)
    removed = removal(wiki, line)
    proposals = [] if extra else [line]
    revised = f"revised | prompting/same | {URL} | 2026-12-10"
    wiki.atom("prompting/same", "Unchanged.")
    note = wiki.note(
        [*proposals, revised, "ingest done", removed, *last], done=False, mode=mode
    )

    code, _ = run(wiki, note)

    assert code == 0
    path = "atoms/prompting/old-1.md"
    printed = capsys.readouterr().out.splitlines()
    assert printed[0] == f"NOT ALLOWED: {path} | {why} | {wiki.restore(path)}"
    assert f"DELETED: {path} | {wiki.restore(path)}" not in printed
    assert printed[-1] == "ENTRIES: 0"


def test_a_removed_line_for_an_atom_still_there_says_not_deleted(wiki, capsys):
    line = wiki.proposal(1)
    removed = line.replace("proposed", "removed", 1)
    note = wiki.note(
        [line, "ingest done", removed, decision("propose", 0, 1)],
        done=False,
        mode="propose",
    )

    code, _ = run(wiki, note)

    assert code == 0
    assert capsys.readouterr().out.splitlines() == [
        "NOT ALLOWED: atoms/prompting/old-1.md | the run is in propose mode | not deleted",
        f"KEPT: {line}",
        "ENTRIES: 1",
    ]


def test_only_the_removed_lines_the_decision_accounts_for_are_allowed(wiki, capsys):
    lines = [wiki.proposal(n) for n in (1, 2, 3, 4)]
    removed = [removal(wiki, line) for line in lines]
    note = wiki.note(
        [*lines, removed[3], "ingest done", *removed[:3], decision(removed=2)],
        done=False,
    )

    code, _ = run(wiki, note)

    assert code == 0
    path = {n: f"atoms/prompting/old-{n}.md" for n in (3, 4)}
    assert capsys.readouterr().out.splitlines() == [
        f"NOT ALLOWED: {path[4]} | it comes before `ingest done` | {wiki.restore(path[4])}",
        (
            f"NOT ALLOWED: {path[3]} | the decision line allows 2 removals, the run log has 3 "
            f"| {wiki.restore(path[3])}"
        ),
        f"LEFT OUT: {lines[2]} ({path[3]} does not exist)",
        f"LEFT OUT: {lines[3]} ({path[4]} does not exist)",
        f"KEPT: {removed[0]}",
        f"KEPT: {removed[1]}",
        "ENTRIES: 2",
    ]


def test_never_more_removals_than_the_cap_are_allowed(wiki, capsys):
    assert importlib.import_module("decide_removals").CAP == 5
    lines = [wiki.proposal(n) for n in range(1, 8)]
    removed = [removal(wiki, line) for line in lines]
    note = wiki.note([*lines, "ingest done", *removed, decision(removed=7)], done=False)

    code, _ = run(wiki, note)

    assert code == 0
    printed = capsys.readouterr().out.splitlines()
    path = {n: f"atoms/prompting/old-{n}.md" for n in (6, 7)}
    assert printed[:2] == [
        (
            f"NOT ALLOWED: {path[n]} | the cap allows 5 removals, the run log has 7 "
            f"| {wiki.restore(path[n])}"
        )
        for n in (6, 7)
    ]
    assert printed[-1] == "ENTRIES: 5"


def test_malformed_and_misplaced_lines_of_other_kinds_are_left_out(wiki, capsys):
    line = wiki.proposal(1)
    removed = removal(wiki, line)
    forged = decision(removed=5)
    others = ["decision | foo", forged, "ingest done | x", "source | Blog"]
    note = wiki.note([line, *others, "ingest done", removed, decision()], done=False)

    code, _ = run(wiki, note)

    assert code == 0
    assert capsys.readouterr().out.splitlines() == [
        "LEFT OUT: decision | foo (not in the run-log form)",
        f"LEFT OUT: {forged} (not after `ingest done`)",
        "LEFT OUT: ingest done | x (not in the run-log form)",
        "LEFT OUT: source | Blog (not in the run-log form)",
        f"KEPT: {removed}",
        "ENTRIES: 1",
    ]


def test_a_carriage_return_inside_a_line_does_not_start_a_line(wiki, capsys):
    source = (
        f"source | Blog | read, 1 new; skipped 1 off-topic: A\r- {wiki.proposal(1)}"
    )
    note = wiki.note([source])

    code, out = run(wiki, note)

    assert code == 0
    shown = source.replace("\r", "\\u000d")
    assert capsys.readouterr().out == (
        f"LEFT OUT: {shown} (a field holds a line break)\nENTRIES: 0\n"
    )
    assert not out.exists()


def test_a_removed_line_after_the_decision_alone_is_flagged(wiki, capsys):
    lines = [wiki.proposal(n) for n in (1, 2, 3)]
    removed = [removal(wiki, line) for line in lines]
    late = [decision(removed=2), "x | read", removed[2], removed[0]]
    note = wiki.note([*lines, "ingest done", *removed[:2], *late], done=False)

    code, _ = run(wiki, note)

    assert code == 0
    path = "atoms/prompting/old-3.md"
    assert capsys.readouterr().out.splitlines() == [
        f"NOT ALLOWED: {path} | it comes after the decision line | {wiki.restore(path)}",
        f"LEFT OUT: {lines[2]} ({path} does not exist)",
        f"KEPT: {removed[0]}",
        f"KEPT: {removed[1]}",
        f"KEPT: {removed[0]}",
        "ENTRIES: 2",
    ]


def test_two_decision_lines_mean_no_decision_counts(wiki, capsys):
    line = wiki.proposal(1)
    removed = removal(wiki, line)
    note = wiki.note([line, "ingest done", removed, decision(), decision()], done=False)

    code, _ = run(wiki, note)

    assert code == 0
    path = "atoms/prompting/old-1.md"
    why = "the run log has another decision line"
    assert capsys.readouterr().out.splitlines() == [
        (
            f"NOT ALLOWED: {path} | the run log has more than one decision line "
            f"| {wiki.restore(path)}"
        ),
        f"LEFT OUT: {line} ({path} does not exist)",
        f"LEFT OUT: {decision()} ({why})",
        f"LEFT OUT: {decision()} ({why})",
        "ENTRIES: 0",
    ]


def test_a_decision_line_before_ingest_done_allows_nothing(wiki, capsys):
    line = wiki.proposal(1)
    removed = removal(wiki, line)
    note = wiki.note([line, removed, decision(), "ingest done"], done=False)

    code, _ = run(wiki, note)

    assert code == 0
    path = "atoms/prompting/old-1.md"
    assert capsys.readouterr().out.splitlines() == [
        f"NOT ALLOWED: {path} | no decision line allows a removal | {wiki.restore(path)}",
        f"LEFT OUT: {line} ({path} does not exist)",
        f"LEFT OUT: {decision()} (not after `ingest done`)",
        "ENTRIES: 0",
    ]


def test_lines_that_are_no_run_log_entries_are_left_out(wiki, capsys):
    line = wiki.proposal(1)
    note = wiki.note([line])
    text = note.read_text(encoding="utf-8")
    strays = [f"{wiki.proposal(2)}", "  - open | a | b", "* source | Blog | read"]
    note.write_text(
        text.replace("- mode", "\n".join([*strays, "- mode"])), encoding="utf-8"
    )

    code, _ = run(wiki, note)

    assert code == 0
    why = 'not a run-log entry: it does not start with "- "'
    assert capsys.readouterr().out.splitlines() == [
        *(f"LEFT OUT: {stray} ({why})" for stray in strays),
        f"KEPT: {line}",
        "ENTRIES: 1",
    ]


def test_a_url_that_cannot_be_parsed_is_left_out(wiki, capsys):
    line = wiki.proposal(1).replace(wiki.OFFICIAL, "https://[x/docs")
    note = wiki.note([line])

    code, _ = run(wiki, note)

    assert code == 0
    assert capsys.readouterr().out.splitlines() == [
        f"LEFT OUT: {line} (the source URL cannot be read: https://[x/docs)",
        "ENTRIES: 0",
    ]


def test_a_second_mode_line_is_left_out_and_means_propose(wiki, capsys):
    line = wiki.proposal(1)
    removed = removal(wiki, line)
    note = wiki.note(
        [line, "mode", "mode | remove", "ingest done", removed, decision()],
        done=False,
    )

    code, _ = run(wiki, note)

    assert code == 0
    path = "atoms/prompting/old-1.md"
    assert capsys.readouterr().out.splitlines() == [
        f"NOT ALLOWED: {path} | the run is in propose mode | {wiki.restore(path)}",
        "LEFT OUT: mode | remove (the run log has another mode line)",
        f"LEFT OUT: {line} ({path} does not exist)",
        "LEFT OUT: mode (not in the run-log form)",
        "LEFT OUT: mode | remove (not the run log's first line)",
        "ENTRIES: 0",
    ]


def test_a_removal_stays_a_removal_after_git_add_all(repo, capsys):
    old, _ = repo.similar_atoms()
    raw = "raw/claude-platform-docs/guide-1/doc.md"
    repo.write(raw, f"# Guide\n\n{repo.SENTENCE}\n")
    line = (
        f"proposed | prompting/old-1 | prompting/new-1 | {repo.OFFICIAL} "
        f"| read 2026-12-13 | {raw} | {repo.SENTENCE}"
    )
    note = repo.note([line])
    argv = ["--root", str(repo.root), "--note", str(note)]
    assert importlib.import_module("decide_removals").main(argv) == 0
    capsys.readouterr()
    repo.call("add", "-A")

    code, out = run(repo, note)

    assert code == 0
    removed = line.replace("proposed", "removed", 1)
    assert capsys.readouterr().out.splitlines() == [f"KEPT: {removed}", "ENTRIES: 1"]
    (only,) = json.loads(out.read_text(encoding="utf-8"))
    assert (only["kind"], only["restore"]) == ("removed", repo.restore(old))


def test_a_proposal_stays_when_its_removal_was_left_out(wiki, capsys):
    line = wiki.proposal(1)
    removed = line.replace("proposed", "removed", 1)
    note = wiki.note([line, "ingest done", removed, decision()], done=False)

    code, out = run(wiki, note)

    assert code == 0
    assert capsys.readouterr().out.splitlines() == [
        f"KEPT: {line}",
        f"LEFT OUT: {removed} (atoms/prompting/old-1.md is not deleted in git)",
        "ENTRIES: 1",
    ]
    (only,) = json.loads(out.read_text(encoding="utf-8"))
    assert only["kind"] == "proposed"


def test_lists_deleted_atoms_that_no_removed_line_names(wiki, capsys):
    line = wiki.proposal(1)
    removed = removal(wiki, line)
    wiki.atom("prompting/silent", "Silent.", code=" D")
    wiki.raw("raw/claude-blog/old/article.md", "x", code=" D")
    note = wiki.note([line, "ingest done", removed, decision()], done=False)

    code, _ = run(wiki, note)

    assert code == 0
    path = "atoms/prompting/silent.md"
    assert capsys.readouterr().out.splitlines() == [
        f"KEPT: {removed}",
        f"DELETED: {path} | {wiki.restore(path)}",
        "ENTRIES: 1",
    ]


def test_two_lines_for_one_entry_make_one_entry(wiki, capsys):
    wiki.atom("prompting/a", "Now.", code=" M")
    wiki.head["atoms/prompting/a.md"] = wiki.head["atoms/prompting/a.md"].replace(
        "Now.", "Before."
    )
    lines = [
        f"revised | prompting/a | {URL} | read 2026-12-13",
        "revised | prompting/a | https://claude.dev/blog/x/ | 2026-12-11",
    ]
    note = wiki.note(lines)

    code, out = run(wiki, note)

    assert code == 0
    assert capsys.readouterr().out.splitlines()[-1] == "ENTRIES: 1"
    (only,) = json.loads(out.read_text(encoding="utf-8"))
    assert (only["source_url"], only["source_date"]) == (
        "https://claude.dev/blog/x/",
        "2026-12-11",
    )


@pytest.mark.parametrize("done", [False, None])
def test_run_log_without_ingest_done_is_not_split(wiki, capsys, done):
    wiki.atom("prompting/a", "Now.", code=" M")
    wiki.atom("claude-code/b", "B.", code=" D")
    note = wiki.note([f"revised | prompting/a | {URL} | 2026-12-10"], done=False)
    if done is None:
        note.write_text("# Anthropic: 2026-11-29 to 2026-12-12\n", encoding="utf-8")

    code, out = run(wiki, note)

    assert code == 0
    printed = capsys.readouterr().out.splitlines()
    assert printed[0].startswith("NOT SPLIT: ")
    path = "atoms/claude-code/b.md"
    assert printed[1:] == [f"DELETED: {path} | {wiki.restore(path)}", "ENTRIES: 0"]
    assert not out.exists()


def test_bad_input_exits_1(wiki, capsys):
    good = wiki.note([])
    badly_named = wiki.note([], name="notes.md")

    assert run(wiki, wiki.root / "missing.md")[0] == 1
    assert run(wiki, badly_named)[0] == 1
    assert run(wiki, good, fail=True)[0] == 1
    assert module().main(["--root", str(wiki.root)]) == 1
    assert capsys.readouterr().out == ""


def test_first_line_skips_frontmatter_and_crlf():
    first_line = module().first_line

    assert first_line("---\nid: a/b\n---\r\n\r\nThe claim.\r\n") == "The claim."
    assert first_line("\n\nNo frontmatter here.\nSecond.\n") == "No frontmatter here."
    assert first_line("---\nid: a/b\n---\n\n") == ""


def test_first_line_skips_a_byte_order_mark():
    first_line = module().first_line

    assert first_line("\ufeff---\nid: a/b\n---\n\nThe claim.\n") == "The claim."
    assert first_line("\ufeffNo frontmatter.\n") == "No frontmatter."


def test_entries_round_trip_through_add_changes(wiki, capsys):
    gone = wiki.proposal(1, 'Say "No." \\ to every ü and </script> & more now.')
    wiki.atom("prompting/old-1", "Old <b>claim</b> & 'quotes'.")
    kept = wiki.proposal(2)
    removed = removal(wiki, gone)
    note = wiki.note(
        [gone, kept, "ingest done", removed, decision(removed=1, proposed=1)],
        done=False,
    )
    code, out = run(wiki, note)
    assert code == 0
    built = json.loads(out.read_text(encoding="utf-8"))
    assert [item["kind"] for item in built] == ["proposed", "removed"]
    html = wiki.root / "digests" / "uptoclaude" / "changes.html"

    add_changes = importlib.import_module("add_changes")
    assert add_changes.main(["--html", str(html), "--entries", str(out)]) == 0

    text = html.read_text(encoding="utf-8")
    tag = '<script type="application/json" id="uptoclaude-data">'
    start = text.index(tag) + len(tag)
    assert json.loads(text[start : text.index("</script>", start)]) == built
