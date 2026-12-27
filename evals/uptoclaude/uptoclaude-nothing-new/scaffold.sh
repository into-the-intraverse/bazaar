#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/repo/." .
# the saved copies of the living docs, equal to the stand-in pages except the Opus 5.6 one
web="$(dirname "$0")/../../../tools/web-stand-ins/web/uptoclaude-quiet"
for f in "$web"/platform.claude.com/docs/en/build-with-claude/prompt-engineering/*.md; do
  d="raw/claude-platform-docs/$(basename "$f" .md)"
  mkdir -p "$d"
  cp "$f" "$d/doc.md"
done
mkdir -p raw/claude-code-docs/best-practices
cp "$web/code.claude.com/docs/en/best-practices.md" raw/claude-code-docs/best-practices/doc.md
git init -q
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm base
