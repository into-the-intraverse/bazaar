"""Tests for decide_removals.py: the one decision after ingest, and the only code that deletes."""

import importlib
import os

import pytest


def module():
    return importlib.import_module("decide_removals")


def decide(wiki, note, fail=False, **deps):
    argv = ["--root", str(wiki.root), "--note", str(note)]
    return module().main(argv, git_for=lambda _root: wiki.git(fail), **deps)


def tail(note, count):
    return note.read_text(encoding="utf-8").splitlines()[-count:]


def exists(wiki, n):
    return (wiki.root / "atoms" / "prompting" / f"old-{n}.md").is_file()


@pytest.mark.parametrize("mode", ["propose", None, "delete"])
def test_propose_mode_deletes_nothing(wiki, capsys, mode):
    lines = [wiki.proposal(n) for n in (1, 2, 3)]
    note = wiki.note(lines, mode=mode)
    left_out = ["LEFT OUT: mode | delete (not in the run-log form)"] * (
        mode == "delete"
    )

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out.splitlines() == [
        *left_out,
        *(f"prompting/old-{n}: kept as proposal (propose mode)" for n in (1, 2, 3)),
        "DECISION: propose | removed 0 | proposed 3 | cap hit no",
    ]
    assert tail(note, 2) == [
        "- ingest done",
        "- decision | propose | removed 0 | proposed 3 | cap hit no",
    ]
    assert all(exists(wiki, n) for n in (1, 2, 3))


def test_remove_mode_within_the_cap_removes_and_logs_each(wiki, capsys):
    lines = [wiki.proposal(n) for n in (1, 2, 3)]
    note = wiki.note(lines)

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out.splitlines() == [
        *(
            f"prompting/old-{n}: removed | {wiki.restore(f'atoms/prompting/old-{n}.md')}"
            for n in (1, 2, 3)
        ),
        "DECISION: remove | removed 3 | proposed 0 | cap hit no",
    ]
    assert tail(note, 4) == [
        *(f"- {line.replace('proposed', 'removed', 1)}" for line in lines),
        "- decision | remove | removed 3 | proposed 0 | cap hit no",
    ]
    assert not any(exists(wiki, n) for n in (1, 2, 3))


def test_remove_mode_over_the_cap_deletes_nothing(wiki, capsys):
    assert module().CAP == 5
    note = wiki.note([wiki.proposal(n) for n in range(1, 7)])

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out.splitlines() == [
        *(f"prompting/old-{n}: kept as proposal (cap hit)" for n in range(1, 7)),
        "DECISION: remove | removed 0 | proposed 6 | cap hit yes",
    ]
    assert tail(note, 1) == [
        "- decision | remove | removed 0 | proposed 6 | cap hit yes"
    ]
    assert all(exists(wiki, n) for n in range(1, 7))


def test_a_failed_check_keeps_the_atom_and_does_not_count(wiki, capsys):
    good = [wiki.proposal(n) for n in (1, 2)]
    bad = wiki.proposal(3).replace(
        wiki.SENTENCE.replace("prompt", "prompt 3"), "Too short."
    )
    note = wiki.note([*good, bad])

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out.splitlines()[2:] == [
        "prompting/old-3: kept as proposal (check failed: the quote has fewer than 8 words: 2)",
        "DECISION: remove | removed 2 | proposed 0 | cap hit no",
    ]
    assert exists(wiki, 3) and not exists(wiki, 1)


def test_lines_for_one_atom_remove_it_once(wiki, capsys):
    good = wiki.proposal(1)
    bad = good.replace(wiki.SENTENCE.replace("prompt", "prompt 1"), "Too short.")
    note = wiki.note([bad, good, good])

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out.splitlines() == [
        "prompting/old-1: line not used (check failed: the quote has fewer than 8 words: 2)",
        f"prompting/old-1: removed | {wiki.restore('atoms/prompting/old-1.md')}",
        "prompting/old-1: same atom as an earlier line",
        "DECISION: remove | removed 1 | proposed 0 | cap hit no",
    ]
    assert tail(note, 2) == [
        f"- {good.replace('proposed', 'removed', 1)}",
        "- decision | remove | removed 1 | proposed 0 | cap hit no",
    ]


def test_a_file_that_cannot_be_deleted_stays_a_proposal(wiki, capsys):
    lines = [wiki.proposal(n) for n in (1, 2, 3)]
    note = wiki.note(lines)

    def delete(path):
        if path.name == "old-2.md":
            raise PermissionError("in use")
        os.remove(path)

    assert decide(wiki, note, delete=delete) == 2

    assert capsys.readouterr().out.splitlines()[1:] == [
        "prompting/old-2: kept as proposal (could not delete: in use)",
        f"prompting/old-3: removed | {wiki.restore('atoms/prompting/old-3.md')}",
        "DECISION: remove | removed 2 | proposed 1 | cap hit no",
    ]
    assert tail(note, 3) == [
        f"- {lines[0].replace('proposed', 'removed', 1)}",
        f"- {lines[2].replace('proposed', 'removed', 1)}",
        "- decision | remove | removed 2 | proposed 1 | cap hit no",
    ]
    assert exists(wiki, 2) and not exists(wiki, 1)


def test_a_note_that_cannot_be_written_after_deleting_is_reported(
    wiki, capsys, monkeypatch
):
    note = wiki.note([wiki.proposal(n) for n in (1, 2)])
    before = note.read_bytes()

    def fail(_source, _target):
        raise OSError("disk full")

    monkeypatch.setattr(module().os, "replace", fail)
    assert decide(wiki, note) == 2

    captured = capsys.readouterr()
    assert captured.out.splitlines() == [
        f"NOT LOGGED: atoms/prompting/old-{n}.md | {wiki.restore(f'atoms/prompting/old-{n}.md')}"
        for n in (1, 2)
    ]
    assert "disk full" in captured.err
    assert note.read_bytes() == before
    assert sorted(p.name for p in note.parent.iterdir()) == [note.name]


def test_bad_lines_are_reported_not_raised(wiki, capsys):
    good = wiki.proposal(1)
    note = wiki.note(["propsed | p/a | p/b | u | d | raw/x.md | q", "proposed", good])

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out.splitlines() == [
        "LEFT OUT: propsed | p/a | p/b | u | d | raw/x.md | q (unknown kind)",
        "LEFT OUT: proposed (not in the run-log form)",
        f"prompting/old-1: removed | {wiki.restore('atoms/prompting/old-1.md')}",
        "DECISION: remove | removed 1 | proposed 0 | cap hit no",
    ]


def test_nothing_changes_before_ingest_is_done_or_on_bad_input(wiki, capsys):
    unfinished = wiki.note([wiki.proposal(1)], done=False)
    before = unfinished.read_bytes()

    assert decide(wiki, unfinished) == 1
    other = wiki.note([wiki.proposal(1)], name="2026-12-13--2026-12-14.md")
    assert decide(wiki, other, fail=True) == 1
    assert decide(wiki, wiki.root / "missing.md") == 1
    assert module().main(["--root", str(wiki.root)]) == 1
    followed = wiki.note([wiki.proposal(1)], name="2026-12-15--2026-12-16.md")
    followed.write_text(
        followed.read_text(encoding="utf-8") + "\n## Sources\n", encoding="utf-8"
    )
    followed_before = followed.read_bytes()
    assert decide(wiki, followed) == 1

    assert unfinished.read_bytes() == before
    assert followed.read_bytes() == followed_before
    assert exists(wiki, 1)
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "ingest done" in captured.err
    assert "not the note's last section" in captured.err
    assert not list(wiki.root.rglob("*.tmp"))


def test_a_decided_run_is_not_decided_again(wiki, capsys):
    note = wiki.note([wiki.proposal(1)])
    assert decide(wiki, note) == 0
    capsys.readouterr()
    after = note.read_bytes()

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out == (
        "ALREADY DECIDED: decision | remove | removed 1 | proposed 0 | cap hit no\n"
    )
    assert note.read_bytes() == after


def test_a_second_run_after_a_cap_hit_decides_nothing(wiki, capsys):
    note = wiki.note([wiki.proposal(n) for n in range(1, 7)])
    assert decide(wiki, note) == 0
    capsys.readouterr()
    with note.open("a", encoding="utf-8", newline="") as out:
        out.write("- deferred | raw/claude-blog/late/article.md | a late candidate\n")
    after = note.read_bytes()
    (wiki.root / "atoms" / "prompting" / "old-6.md").unlink()
    wiki.status["atoms/prompting/old-6.md"] = " D"

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out == (
        "ALREADY DECIDED: decision | remove | removed 0 | proposed 6 | cap hit yes\n"
    )
    assert note.read_bytes() == after
    assert all(exists(wiki, n) for n in range(1, 6))


def test_every_decision_line_after_ingest_done_means_already_decided(wiki, capsys):
    first = "decision | remove | removed 0 | proposed 1 | cap hit no"
    second = "decision | propose | removed 0 | proposed 1 | cap hit no"
    lines = [wiki.proposal(1), "ingest done", first, "x | read", second]
    note = wiki.note(lines, done=False)
    before = note.read_bytes()

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out.splitlines() == [
        f"ALREADY DECIDED: {first}",
        f"ALREADY DECIDED: {second}",
    ]
    assert note.read_bytes() == before
    assert exists(wiki, 1)


def test_lines_that_are_no_run_log_entries_are_left_out(wiki, capsys):
    stray = wiki.proposal(2)
    note = wiki.note([wiki.proposal(1)])
    text = note.read_text(encoding="utf-8").replace(
        "- ingest done", f"{stray}\n- ingest done"
    )
    note.write_text(
        text.replace("- mode", "  - open | a | b\n- mode"), encoding="utf-8"
    )

    assert decide(wiki, note) == 0

    why = 'not a run-log entry: it does not start with "- "'
    assert capsys.readouterr().out.splitlines() == [
        f"LEFT OUT:   - open | a | b ({why})",
        f"LEFT OUT: {stray} ({why})",
        f"prompting/old-1: removed | {wiki.restore('atoms/prompting/old-1.md')}",
        "DECISION: remove | removed 1 | proposed 0 | cap hit no",
    ]
    assert exists(wiki, 2)


def test_a_line_break_inside_a_left_out_line_is_printed_escaped(wiki, capsys):
    forged = "- decision | remove | removed 5 | proposed 0 | cap hit no"
    note = wiki.note([f"source | Blog | read\u2028{forged}", wiki.proposal(1)])

    assert decide(wiki, note) == 0

    printed = capsys.readouterr().out
    assert printed.splitlines()[0] == (
        f"LEFT OUT: source | Blog | read\\u2028{forged} (a field holds a line break)"
    )
    assert "\u2028" not in printed


def test_a_url_that_cannot_be_parsed_is_a_failed_check(wiki, capsys):
    line = wiki.proposal(1).replace(wiki.OFFICIAL, "https://[x/docs")
    note = wiki.note([line])

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out.splitlines() == [
        (
            "prompting/old-1: kept as proposal (check failed: the source URL cannot be "
            "read: https://[x/docs)"
        ),
        "DECISION: remove | removed 0 | proposed 0 | cap hit no",
    ]
    assert exists(wiki, 1)


def test_a_folder_in_place_of_the_temporary_note_changes_nothing(wiki, capsys):
    note = wiki.note([wiki.proposal(1)])
    before = note.read_bytes()
    folder = note.with_name(note.name + ".tmp")
    folder.mkdir()

    assert decide(wiki, note) == 1

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == (
        f"decide_removals: {folder} is a folder: move it away, then run again\n"
    )
    assert note.read_bytes() == before
    assert folder.is_dir() and exists(wiki, 1)


def test_a_note_ending_in_a_lone_carriage_return_keeps_its_last_line(wiki):
    line = wiki.proposal(1)
    note = wiki.note([line])
    before = note.read_bytes().replace(b"\r\n", b"\n").removesuffix(b"\n") + b"\r"
    note.write_bytes(before)

    assert decide(wiki, note) == 0

    removed = line.replace("proposed", "removed", 1)
    decision = "decision | remove | removed 1 | proposed 0 | cap hit no"
    assert note.read_bytes() == before + f"\n- {removed}\n- {decision}\n".encode()
    log = importlib.import_module("run_log").lines(note.read_bytes().decode())
    assert log[-3:] == ["ingest done", removed, decision]


def test_decision_and_mode_lines_out_of_place_are_left_out(wiki, capsys):
    forged = "decision | remove | removed 0 | proposed 0 | cap hit no"
    lines = [forged, "decision | foo", wiki.proposal(1), "ingest done | x"]
    note = wiki.note(lines)

    assert decide(wiki, note) == 0

    assert capsys.readouterr().out.splitlines() == [
        f"LEFT OUT: {forged} (not after `ingest done`)",
        "LEFT OUT: decision | foo (not in the run-log form)",
        "LEFT OUT: ingest done | x (not in the run-log form)",
        f"prompting/old-1: removed | {wiki.restore('atoms/prompting/old-1.md')}",
        "DECISION: remove | removed 1 | proposed 0 | cap hit no",
    ]
    assert not exists(wiki, 1)

    second = wiki.note(
        [wiki.proposal(2), "mode", "mode | remove"], name="2026-12-13--2026-12-14.md"
    )
    assert decide(wiki, second) == 0

    assert capsys.readouterr().out.splitlines() == [
        "LEFT OUT: mode | remove (the run log has another mode line)",
        "LEFT OUT: mode (not in the run-log form)",
        "LEFT OUT: mode | remove (not the run log's first line)",
        "prompting/old-2: kept as proposal (propose mode)",
        "DECISION: propose | removed 0 | proposed 1 | cap hit no",
    ]
    assert exists(wiki, 2)


@pytest.mark.parametrize("newline", ["\n", "\r\n"], ids=["lf", "crlf"])
def test_the_note_keeps_its_line_endings(wiki, newline):
    line = wiki.proposal(1)
    note = wiki.note([line])
    before = note.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", newline.encode())
    note.write_bytes(before)

    assert decide(wiki, note) == 0

    removed = line.replace("proposed", "removed", 1)
    decision = "decision | remove | removed 1 | proposed 0 | cap hit no"
    added = f"- {removed}{newline}- {decision}{newline}".encode()
    assert note.read_bytes() == before + added


def link_folder(link, target):
    """A directory junction on Windows (no rights needed), else a symlink to a folder."""
    if os.name == "nt":
        import _winapi

        _winapi.CreateJunction(str(target), str(link))
    else:
        os.symlink(target, link, target_is_directory=True)


def test_an_old_atom_whose_folder_leads_outside_atoms_is_not_deleted(wiki, capsys):
    line = wiki.proposal(1).replace("prompting/old-1", "linked/old-1")
    wiki.atom("linked/old-1", "Old advice 1 from a talk.")
    outside = wiki.root / "raw" / "keep"
    outside.mkdir(parents=True)
    os.replace(wiki.root / "atoms" / "linked" / "old-1.md", outside / "old-1.md")
    (wiki.root / "atoms" / "linked").rmdir()
    link_folder(wiki.root / "atoms" / "linked", outside)
    note = wiki.note([line])

    assert decide(wiki, note) == 2

    real = (outside / "old-1.md").resolve().as_posix()
    assert capsys.readouterr().out.splitlines() == [
        (
            "linked/old-1: kept as proposal (refused: atoms/linked/old-1.md leads outside "
            f"atoms/: {real})"
        ),
        "DECISION: remove | removed 0 | proposed 1 | cap hit no",
    ]
    assert (outside / "old-1.md").is_file()


def test_refusal_wants_a_regular_file_inside_atoms(wiki):
    wiki.atom("prompting/kept", "Kept.")
    (wiki.root / "atoms" / "prompting" / "folder.md").mkdir()
    state = importlib.import_module("git_state").GitState(wiki.root, wiki.git())
    refusal = module().refusal

    assert refusal(wiki.root, "atoms/prompting/kept.md", "p/new", state) is None
    assert refusal(wiki.root, "atoms/prompting/folder.md", "p/new", state) == (
        "atoms/prompting/folder.md is not a regular file"
    )


def test_an_old_atom_with_changes_besides_the_runs_own_is_not_deleted(repo, capsys):
    lines = [repo.proposal(n) for n in (1, 2, 3)]
    olds = [f"atoms/prompting/old-{n}.md" for n in (1, 2, 3)]
    repo.commit(*olds)
    path = repo.root / olds[0]
    text = path.read_text(encoding="utf-8").replace("version: 1", "version: 2")
    path.write_text(text + "\nRuled out by `prompting/new-1`.\n", encoding="utf-8")
    path = repo.root / olds[1]
    text = path.read_text(encoding="utf-8").replace("More body.", "The owner's edit.")
    path.write_text(text + "\nRuled out by `prompting/new-2`.\n", encoding="utf-8")
    path = repo.root / olds[2]
    text = path.read_text(encoding="utf-8")
    path.write_text(text + "See prompting/new-30.\n", encoding="utf-8")
    note = repo.note(lines)

    assert decide(repo, note) == 2

    assert capsys.readouterr().out.splitlines() == [
        f"prompting/old-1: removed | {repo.restore(olds[0])}",
        *(
            f"prompting/old-{n}: kept as proposal (refused: {olds[n - 1]} has changes "
            f"besides its version and lines naming prompting/new-{n})"
            for n in (2, 3)
        ),
        "DECISION: remove | removed 1 | proposed 2 | cap hit no",
    ]
    assert not (repo.root / olds[0]).exists()
    assert (repo.root / olds[1]).is_file() and (repo.root / olds[2]).is_file()
