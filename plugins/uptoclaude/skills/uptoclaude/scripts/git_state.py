"""A wiki's git state for uptoclaude: HEAD, the status of atoms/ and raw/, and text git holds.

build_changes.py, decide_removals.py and check_proposal.py read git only through this module.
"""

import subprocess
from collections.abc import Callable
from pathlib import Path

Git = Callable[[list[str]], str]


def run_git(root: Path) -> Git:
    def git(args: list[str]) -> str:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            check=True,
            encoding="utf-8",
        ).stdout

    return git


class GitState:
    """HEAD and the status of atoms/ and raw/, read once; raises CalledProcessError if git fails."""

    def __init__(self, root: Path, git: Git) -> None:
        self.root, self.git = root, git
        self.head = git(["rev-parse", "HEAD"]).strip()
        # Without --no-renames a staged deletion next to a similar new file reads as a rename.
        out = git(
            ["status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all"]
            + ["--", "atoms", "raw"]
        )
        self.status = {record[3:]: record[:2] for record in out.split("\0") if record}

    def code(self, path: str) -> str:
        """The path's two-letter status code, "" when git shows no change."""
        return self.status.get(path, "")

    def restore(self, path: str) -> str:
        return f"git restore --source={self.head} --staged --worktree -- {path}"

    def deleted_atoms(self) -> list[str]:
        return sorted(
            path
            for path, code in self.status.items()
            if path.startswith("atoms/") and "D" in code
        )

    def at_head(self, path: str) -> str | None:
        """The file's text at HEAD, or None when HEAD does not hold it."""
        try:
            return self.git(["show", f"HEAD:{path}"])
        except subprocess.CalledProcessError:
            return None

    def hunks(self, path: str) -> list[tuple[list[str], list[str]]] | None:
        """The diff against HEAD as hunks of (removed lines, added lines); [] when git shows no
        change, None when it shows a change without lines (a binary or a mode change)."""
        out = self.git(
            ["diff", "--no-color", "--no-ext-diff", "-U0", "HEAD", "--", path]
        )
        found: list[tuple[list[str], list[str]]] = []
        for line in out.split("\n"):
            if line.startswith("@@"):
                found.append(([], []))
            elif found and line.startswith("-"):
                found[-1][0].append(line[1:])
            elif found and line.startswith("+"):
                found[-1][1].append(line[1:])
        return None if out.strip() and not found else found

    def added_text(self, path: str) -> str:
        """The lines the diff against HEAD adds to the file, each hunk apart by a blank line."""
        hunks = self.hunks(path) or []
        return "\n\n".join("\n".join(added) for _, added in hunks if added)

    def atom_problem(self, atom_id: str, state: str) -> str | None:
        """Why atoms/<atom_id>.md is not in `state`, or None when it is.

        States: changed, deleted, new (in git status); present (the file exists); tracked (the
        file exists and is not new).
        """
        path = f"atoms/{atom_id}.md"
        code = self.code(path)
        present = (self.root / path).is_file()
        if state in ("present", "tracked") and not present:
            return f"{path} does not exist"
        if state == "tracked" and code in ("??", "A "):
            return f"{path} is not a tracked file"
        ok = {
            "changed": "M" in code,
            "deleted": "D" in code,
            "new": code in ("??", "A "),
        }.get(state, True)
        return None if ok else f"{path} is not {state} in git"
