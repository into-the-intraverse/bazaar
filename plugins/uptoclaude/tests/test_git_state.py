"""Tests for git_state.py. git is faked, except for one status check against real git."""

import importlib
import subprocess


def module():
    return importlib.import_module("git_state")


def test_status_codes_restore_and_deleted_atoms(wiki):
    wiki.atom("prompting/gone", "Gone.", code=" D")
    wiki.atom("prompting/new", "New.", code="??", at_head=False)
    wiki.raw("raw/blog/old/article.md", "x", code=" D")
    state = module().GitState(wiki.root, wiki.git())

    assert state.head == wiki.HEAD
    assert state.code("atoms/prompting/new.md") == "??"
    assert state.code("atoms/prompting/none.md") == ""
    assert state.deleted_atoms() == ["atoms/prompting/gone.md"]
    assert state.restore("atoms/a/b.md") == wiki.restore("atoms/a/b.md")


def test_at_head_is_none_for_a_file_git_does_not_hold(wiki):
    wiki.atom("prompting/kept", "Kept.")
    state = module().GitState(wiki.root, wiki.git())

    assert "Kept." in state.at_head("atoms/prompting/kept.md")
    assert state.at_head("atoms/prompting/none.md") is None


def test_added_text_keeps_each_hunk_apart(wiki):
    wiki.diffs["raw/doc.md"] = (
        "diff --git a/raw/doc.md b/raw/doc.md\n--- a/raw/doc.md\n+++ b/raw/doc.md\n"
        "@@ -3,0 +4,2 @@\n+New first line\n+goes on here.\n"
        "@@ -9 +11 @@\n-Old line.\n++++ starts with pluses.\n\\ No newline at end of file\n"
    )
    state = module().GitState(wiki.root, wiki.git())

    assert state.added_text("raw/doc.md") == (
        "New first line\ngoes on here.\n\n+++ starts with pluses."
    )
    assert state.added_text("raw/other.md") == ""


def test_atom_problem_names_each_state(wiki):
    wiki.atom("p/changed", "C.", code=" M")
    wiki.atom("p/gone", "G.", code=" D")
    wiki.atom("p/new", "N.", code="??", at_head=False)
    wiki.atom("p/kept", "K.")
    problem = module().GitState(wiki.root, wiki.git()).atom_problem

    assert [
        problem("p/changed", "changed"),
        problem("p/gone", "deleted"),
        problem("p/new", "new"),
        problem("p/kept", "present"),
        problem("p/kept", "tracked"),
    ] == [None] * 5
    assert problem("p/kept", "changed") == "atoms/p/kept.md is not changed in git"
    assert problem("p/kept", "new") == "atoms/p/kept.md is not new in git"
    assert problem("p/gone", "present") == "atoms/p/gone.md does not exist"
    assert problem("p/new", "tracked") == "atoms/p/new.md is not a tracked file"


def test_a_staged_deletion_next_to_a_similar_new_atom_stays_a_deletion(repo):
    old, new = repo.similar_atoms()
    (repo.root / old).unlink()
    repo.call("add", "-A")

    state = module().GitState(repo.root, repo.git())

    assert (state.code(old), state.code(new)) == ("D ", "A ")
    assert state.deleted_atoms() == [old]
    assert state.atom_problem("prompting/old-1", "deleted") is None
    assert state.atom_problem("prompting/new-1", "new") is None


def test_run_git_reads_real_status(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "raw").mkdir()
    (tmp_path / "raw" / "doc.md").write_text("x", encoding="utf-8")
    git = module().run_git(tmp_path)

    out = git(["status", "--porcelain=v1", "-z", "--untracked-files=all", "--", "raw"])

    assert out == "?? raw/doc.md\0"
