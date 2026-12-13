"""Tests for x_ranges.py: which days of a period each X handle still needs read."""

import importlib


def module():
    return importlib.import_module("x_ranges")


def read(root, handle, folder):
    path = root / "raw" / f"x-{handle}" / folder / "posts.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# posts\n", encoding="utf-8")


def run(root, *handles, since="2026-12-01", until="2026-12-14"):
    argv = ["--root", str(root), "--since", since, "--until", until, *handles]
    return module().main(argv)


def test_unread_handle_needs_the_whole_period(tmp_path, capsys):
    assert run(tmp_path, "@BCherny") == 0

    assert capsys.readouterr().out == "bcherny 2026-12-01 2026-12-14\n"


def test_covered_handle_and_one_unread_stretch(tmp_path, capsys):
    read(tmp_path, "alice", "2026-11-20--2026-12-14")
    read(tmp_path, "bob", "2026-12-01--2026-12-05")

    assert run(tmp_path, "alice", "bob") == 0

    assert capsys.readouterr().out.splitlines() == [
        "alice covered",
        "bob 2026-12-06 2026-12-14",
    ]


def test_a_gap_in_the_middle_is_read_again_to_the_end(tmp_path, capsys):
    read(tmp_path, "alice", "2026-12-01--2026-12-03")
    read(tmp_path, "alice", "2026-12-08--2026-12-10")

    assert run(tmp_path, "alice") == 0

    assert capsys.readouterr().out == "alice 2026-12-04 2026-12-14 overlap\n"


def test_folders_without_posts_or_with_bad_names_count_for_nothing(tmp_path, capsys):
    (tmp_path / "raw" / "x-alice" / "2026-12-01--2026-12-14").mkdir(parents=True)
    read(tmp_path, "alice", "notes")
    read(tmp_path, "alice", "2026-13-01--2026-13-02")

    assert run(tmp_path, "alice") == 0

    assert capsys.readouterr().out == "alice 2026-12-01 2026-12-14\n"


def test_since_after_until_and_bad_dates_exit_1(tmp_path, capsys):
    assert run(tmp_path, "alice", since="2026-12-15") == 1
    assert run(tmp_path, "alice", since="2026-12-xx") == 1
    assert capsys.readouterr().out == ""
