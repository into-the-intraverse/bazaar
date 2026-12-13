"""Tests for run_log.py: reading a note's run log and parsing its lines."""

import importlib

import pytest

URL = "https://code.claude.com/docs/en/best-practices"


def module():
    return importlib.import_module("run_log")


def test_lines_are_the_run_log_section_without_dashes():
    note = "# T\n\n## Run log\n\n- mode | remove\n- ingest done\ntext\n## Next\n- not this\n"

    assert module().lines(note) == ["mode | remove", "ingest done"]
    assert module().lines("# T\n\nNo log.\n") is None


def test_ends_note_only_when_the_run_log_is_last():
    ends_note = module().ends_note

    assert ends_note("# T\n\n## Sources\n\n## Run log\n\n- ingest done\n")
    assert not ends_note("# T\n\n## Run log\n\n- ingest done\n\n## Sources\n")
    assert not ends_note("# T\n\nNo log.\n")


def test_parse_reads_each_change_form():
    parse = module().parse
    quote = 'Plan mode | is "not" needed \\ — ever.'

    revised = parse(f"revised | prompting/a | {URL} | read 2026-12-13")
    proposed = parse(
        f"proposed | p/old | p/new | {URL} | 2026-12-10 | raw/a/doc.md | {quote}"
    )
    removed = parse(f"removed | p/old | p/new | {URL} | 2026-12-10 | raw/a/doc.md | Q")
    plain_open = parse(f"open | p/old | p/new | {URL} | 2026-12-09")
    why_open = parse(f"open | p/old | p/new | {URL} | 2026-12-09 | quote not found")

    assert (revised.kind, revised.old, revised.new, revised.date) == (
        "revised",
        "prompting/a",
        "",
        "read 2026-12-13",
    )
    assert (proposed.raw_path, proposed.quote) == ("raw/a/doc.md", quote)
    assert proposed.fields == removed.fields.replace("| Q", f"| {quote}")
    assert (removed.kind, removed.url) == ("removed", URL)
    assert (plain_open.quote, why_open.quote) == ("", "quote not found")


@pytest.mark.parametrize(
    "line, why",
    [
        ("proposed", "not in the run-log form"),
        ("proposed | p/old", "not in the run-log form"),
        (
            f"removed | p/old | p/new | {URL} | 2026-12-10 | raw/a.md",
            "not in the run-log form",
        ),
        (
            f"revised | ../../secret | {URL} | 2026-12-10",
            "not an atom id: ../../secret",
        ),
        (
            f"propsed | p/old | p/new | {URL} | 2026-12-10 | raw/a.md | Q",
            "unknown kind",
        ),
        ("", "unknown kind"),
        ("source | Blog | read, 2 new", "not a change line"),
    ],
)
def test_parse_says_why_a_line_is_bad(line, why):
    with pytest.raises(module().BadLine) as caught:
        module().parse(line)

    assert str(caught.value) == why


BREAKS = list("\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029")


@pytest.mark.parametrize("separator", BREAKS, ids=[hex(ord(s)) for s in BREAKS])
def test_parse_refuses_a_line_break_of_any_kind(separator):
    line = (
        f"proposed | p/old | p/new | {URL} | 2026-12-10 | raw/a/doc.md | Words here"
        f"{separator}- decision | remove | removed 5 | proposed 0 | cap hit no"
    )

    with pytest.raises(module().BadLine) as caught:
        module().parse(line)

    assert str(caught.value) == "a field holds a line break"


def test_lines_split_the_run_log_only_at_newlines():
    note = (
        "# T\n\n## Run log\r\n\r\n- mode | remove\r\n"
        "- source | Blog | read, 1 new; skipped 1 off-topic: A\u2028- decision | x\n"
        "- ingest done\n"
    )

    assert module().lines(note) == [
        "mode | remove",
        "source | Blog | read, 1 new; skipped 1 off-topic: A\u2028- decision | x",
        "ingest done",
    ]
    assert module().ends_note(note)


@pytest.mark.parametrize(
    "log, mode",
    [
        (["mode | remove", "ingest done"], "remove"),
        (["mode | propose"], "propose"),
        ([], "propose"),
        (["mode | delete"], "propose"),
        (["mode | remove", "mode | remove"], "propose"),
        (["mode | remove | extra"], "propose"),
        (["source | Blog | read, 1 new", "mode | remove"], "propose"),
        (["mode | remove", "mode"], "propose"),
    ],
)
def test_mode_is_remove_only_for_one_clear_line(log, mode):
    assert module().mode(log) == mode


D = "decision | remove | removed 1 | proposed 0 | cap hit no"


@pytest.mark.parametrize(
    "log, index, why",
    [
        (["mode | remove", "ingest done", D], 0, None),
        (["mode | remove", "ingest done", D], 1, None),
        (["mode | remove", "ingest done", D], 2, None),
        (["source | Blog | read, 1 new", "x | read 3 posts"], 0, None),
        (["source | Blog | read, 1 new", "x | read 3 posts"], 1, None),
        (["ingested | raw/a.md | 1 atom", "branch | b | why"], 0, None),
        (["mode"], 0, "not in the run-log form"),
        (["mode | delete"], 0, "not in the run-log form"),
        (["ingest done", "mode | remove"], 1, "not the run log's first line"),
        (["mode | remove", "mode | propose"], 0, "the run log has another mode line"),
        (["decision | foo"], 0, "not in the run-log form"),
        (["ingest done", D, "deferred | raw/a.md | late"], 1, None),
        ([D, "ingest done", D], 0, "not after `ingest done`"),
        ([D, "ingest done", D], 2, None),
        ([D], 0, "not after `ingest done`"),
        (["ingest done", D, D], 1, "the run log has another decision line"),
        (["ingest done", D, "x | read", D], 3, "the run log has another decision line"),
        (["ingest done | x"], 0, "not in the run-log form"),
        (["source | Blog"], 0, "not in the run-log form"),
        (["x"], 0, "not in the run-log form"),
        (["deferred | raw/a.md | "], 0, "not in the run-log form"),
        (["source | Blog | read\u2028- ingest done"], 0, "a field holds a line break"),
        (["propsed | a | b"], 0, "unknown kind"),
        (["proposed | p/old"], 0, None),
    ],
)
def test_problem_says_why_a_line_that_is_no_change_does_not_count(log, index, why):
    assert module().problem(log, index) == why


def test_decision_line_reads_back():
    run_log = module()
    decision = run_log.Decision("remove", 3, 1, False)

    assert decision.line() == "decision | remove | removed 3 | proposed 1 | cap hit no"
    assert run_log.decision(["ingest done", decision.line()]) == decision
    assert run_log.decision(["ingest done"]) is None
    assert run_log.decision(["decision | remove | removed many"]) is None
    assert run_log.decision([decision.line(), decision.line()]) is None


def test_one_decision_after_ingest_done_counts_wherever_it_sits():
    run_log = module()
    last = "decision | remove | removed 2 | proposed 0 | cap hit no"
    forged = "decision | remove | removed 5 | proposed 0 | cap hit no"

    assert run_log.decision([forged, "ingest done", last]).removed == 2
    assert run_log.decision(["ingest done", last, "x | read"]).removed == 2
    assert run_log.decision([last, "ingest done"]) is None
    assert run_log.decision(["ingest done", last, "x | read", forged]) is None
    assert run_log.decisions(["ingest done", last, "x | read", forged]) == [1, 3]
    assert run_log.decisions([forged, "ingest done", "decision | foo"]) == []
    assert run_log.decisions(["x | read", forged]) == []


def test_strays_are_the_run_log_section_lines_that_are_no_entries():
    note = (
        "# T\n\n## Run log\n\n- mode | remove\nproposed | p/a | p/b | u | d | raw/a.md | q\n"
        "  - open | p/a | p/b | u | d\n* source | Blog | read\n\n   \n-ingest done\r\n"
        "- ingest done\n## Next\nnot this\n"
    )

    assert module().strays(note) == [
        "proposed | p/a | p/b | u | d | raw/a.md | q",
        "  - open | p/a | p/b | u | d",
        "* source | Blog | read",
        "-ingest done",
    ]
    assert module().lines(note) == ["mode | remove", "ingest done"]
    assert module().strays("# T\n\nNo log.\n") == []


@pytest.mark.parametrize("separator", BREAKS, ids=[hex(ord(s)) for s in BREAKS])
def test_shown_escapes_every_line_break_inside_a_line(separator):
    shown = module().shown
    code = f"\\u{ord(separator):04x}"

    assert shown(f"source | Blog | a{separator}- decision | x") == (
        f"source | Blog | a{code}- decision | x"
    )
    assert shown('plain | "ü" \\ — tab\there') == 'plain | "ü" \\ — tab\there'
    assert shown(f"x{separator}").splitlines() == [f"x{code}"]


def test_left_out_prints_the_line_shown_and_why():
    assert module().left_out("source | a\u2028b", "a field holds a line break") == (
        "LEFT OUT: source | a\\u2028b (a field holds a line break)"
    )
