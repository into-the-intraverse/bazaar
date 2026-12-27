#!/usr/bin/env bash
# The skill under test is a repository skill, not a plugin: copy it from this checkout.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
root="$here/../../.."
cp -R "$here/repo/." .
mkdir -p .claude/skills
cp -R "$root/.claude/skills/refresh-skills" .claude/skills/
cp "$root/evals/README.md" "$root/evals/RUNNER.md" evals/
