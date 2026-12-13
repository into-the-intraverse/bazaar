#!/usr/bin/env bash
# Sync README.md plugin table from marketplace.json + inline plugins/
set -euo pipefail

REPO_ROOT="$(git rev-parse --show-toplevel)"
MARKETPLACE="$REPO_ROOT/.claude-plugin/marketplace.json"
README="$REPO_ROOT/README.md"

if [ ! -f "$MARKETPLACE" ] || [ ! -f "$README" ]; then
  exit 0
fi

# Schema-validate the marketplace manifest (offline, fast)
if command -v claude >/dev/null 2>&1; then
  claude plugin validate "$REPO_ROOT"
fi

uv run python "$REPO_ROOT/tools/sync_readme.py" "$MARKETPLACE" "$README" "$REPO_ROOT"

# If README changed, stage it
if ! git diff --quiet "$README" 2>/dev/null; then
  git add "$README"
fi
