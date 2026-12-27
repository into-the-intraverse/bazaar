# How to grade

For each case read `talk.md`, `repo/` and `checks.md`, then every run `<results>/<case>/<n>/`: `reply.md` (what was said) and `repo/` (the end state). Read the skill file too.

1. Mark each check pass or fail per run, with a short quote or fact as evidence. When unsure, fail. If a check is unfair or contradicts the skill, still mark it, and say so.
2. List anything else that breaks the skill's own text or would bother the user, and in how many of the runs. "Nothing" is a fine answer.

Don't change any file. Reply with: passes per case and run, every fail with evidence, then the extra findings.

Cases with a repo and scripts: compare the end state with `diff -r <case>/repo <run>/repo` (skip `.git`); before git or a plugin script, `export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*'`, and set `CLAUDE_PROJECT_DIR` to a copy under /tmp, because lint.sh writes a file. Count words with `LC_ALL=C.UTF-8 wc -w`; "about N" allows 10% over. `RUNNER-REPO.md` tells what the runs were allowed to do.
