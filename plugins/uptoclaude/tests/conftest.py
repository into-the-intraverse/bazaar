"""Shared test helpers: the scripts folder on sys.path, a fake git, a wiki builder, a real repo."""

import importlib
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "uptoclaude" / "scripts"
sys.path.insert(0, str(SCRIPTS))


class FakeGit:
    """Answers `rev-parse HEAD`, `status --porcelain -z`, `show HEAD:<path>` and `diff` like git."""

    def __init__(self, wiki, fail=False):
        self.wiki = wiki
        self.fail = fail

    def __call__(self, args):
        if self.fail:
            raise subprocess.CalledProcessError(128, ["git", *args])
        if args[0] == "rev-parse":
            return Wiki.HEAD + "\n"
        if args[0] == "status":
            assert "-z" in args and args[-2:] == ["atoms", "raw"]
            return "".join(
                f"{code} {path}\0" for path, code in self.wiki.status.items()
            )
        if args[0] == "show":
            path = args[1].removeprefix("HEAD:")
            if path not in self.wiki.head:
                raise subprocess.CalledProcessError(128, ["git", *args])
            return self.wiki.head[path]
        if args[0] == "diff":
            return self.wiki.diffs.get(args[-1], "")
        raise AssertionError(f"unexpected git call {args}")


def atom_text(atom_id, claim, sources, newline="\n"):
    ids = ", ".join(f'"{source}"' for source in sources)
    lines = ["---", f"id: {atom_id}", f"source_ids: [{ids}]", "version: 1", "---"]
    return newline.join([*lines, "", claim, "", "More body."]) + newline


class Wiki:
    """A wiki folder under tmp_path, with the git state FakeGit reports for it."""

    HEAD = "e66977b542e90e14246ddf586410ce82636baa36"
    PERIOD = "2026-11-29--2026-12-12"
    OFFICIAL = "https://platform.claude.com/docs/en/build-with-claude/prompting"
    TALK = "https://youtu.be/talk"
    RAW = "raw/claude-platform-docs/prompting/doc.md"
    SENTENCE = "Do not ask Claude to think step by step in every prompt anymore."

    def __init__(self, root):
        self.root = root
        self.status = {}
        self.head = {}
        self.diffs = {}
        (root / "atoms").mkdir(parents=True)

    def atom(self, atom_id, claim, sources=(TALK,), code="", at_head=True):
        """Write an atom; `code` is its git status, `at_head` puts the same text at HEAD."""
        path = f"atoms/{atom_id}.md"
        text = atom_text(atom_id, claim, sources)
        if at_head:
            self.head[path] = text
        if code:
            self.status[path] = code
        if "D" not in code:
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text, encoding="utf-8")
        return path

    def raw(self, path, text, code="??"):
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_text(text, encoding="utf-8")
        if code:
            self.status[path] = code

    def proposal(self, n, sentence=None):
        """A proposal that passes every check: old atom from a talk, new official atom, raw file."""
        sentence = sentence or self.SENTENCE.replace("prompt", f"prompt {n}")
        self.atom(f"prompting/old-{n}", f"Old advice {n} from a talk.")
        self.atom(
            f"prompting/new-{n}", f"New advice {n}.", (self.OFFICIAL,), "??", False
        )
        raw = f"raw/claude-platform-docs/guide-{n}/doc.md"
        words = sentence.split(" ")
        wrapped = " ".join(words[:5]) + "\n" + " ".join(words[5:])
        self.raw(raw, f"# Guide\n\nIntro line.\n{wrapped}\n\n- Item.\n")
        return (
            f"proposed | prompting/old-{n} | prompting/new-{n} | {self.OFFICIAL} "
            f"| read 2026-12-13 | {raw} | {sentence}"
        )

    def note(self, lines, done=True, mode="remove", name=None):
        path = self.root / "digests" / "uptoclaude" / (name or f"{self.PERIOD}.md")
        path.parent.mkdir(parents=True, exist_ok=True)
        head = [f"mode | {mode}"] if mode else []
        body = [*head, *lines, *(["ingest done"] if done else [])]
        log = "".join(f"- {line}\n" for line in body)
        path.write_text(
            f"# Anthropic: 2026-11-29 to 2026-12-12\n\n## Run log\n\n{log}",
            encoding="utf-8",
        )
        return path

    def git(self, fail=False):
        return FakeGit(self, fail)

    def restore(self, path):
        return f"git restore --source={self.HEAD} --staged --worktree -- {path}"


class Repo(Wiki):
    """A Wiki in a real git repository: status, show and diff come from git, not from FakeGit."""

    def __init__(self, root):
        super().__init__(root)
        self.call("init", "-q")
        self.call("config", "core.autocrlf", "false")

    def call(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            capture_output=True,
            check=True,
            encoding="utf-8",
        ).stdout

    def write(self, path, text):
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_bytes(text.encode("utf-8"))
        return path

    def commit(self, *paths):
        self.call("add", "--", *paths)
        identity = ["-c", "user.name=uptoclaude", "-c", "user.email="]
        self.call(*identity, "-c", "commit.gpgsign=false", "commit", "-q", "-m", "base")

    def similar_atoms(self):
        """Old atom 1 at HEAD, and new atom 1 so alike that git would call the pair a rename."""
        old, new = "atoms/prompting/old-1.md", "atoms/prompting/new-1.md"
        body = (
            "tags: [prompting, effort]\nversion: 1\n---\n\n{claim}\n\n"
            "This paragraph explains the context in detail: when the task is hard, a long\n"
            "chain of reasoning helps, and the model then checks each step before it answers.\n"
            "It applies to coding, research and analysis alike, and to agentic work.\n"
        )
        head = f'---\nid: prompting/old-1\nsource_ids: ["{self.TALK}"]\n'
        self.write(old, head + body.format(claim="Ask Claude to think step by step."))
        self.commit(old)
        head = f'---\nid: prompting/new-1\nsource_ids: ["{self.OFFICIAL}"]\n'
        self.write(
            new, head + body.format(claim="Do not ask Claude to think it through.")
        )
        return old, new

    def git(self, fail=False):
        return importlib.import_module("git_state").run_git(self.root)

    def restore(self, path):
        head = self.call("rev-parse", "HEAD").strip()
        return f"git restore --source={head} --staged --worktree -- {path}"


@pytest.fixture
def wiki(tmp_path):
    return Wiki(tmp_path / "wiki")


@pytest.fixture
def repo(tmp_path):
    return Repo(tmp_path / "repo")
