#!/usr/bin/env bash
# Puts the stand-in commands before the system's ones, and sets the made-up X token of a case.
root="$(cd "$(dirname "$0")/.." && pwd)"
echo "export PATH=\"$root/bin:\$PATH\"" >> "$CLAUDE_ENV_FILE"
if [ -n "${EVAL_X_TOKEN:-}" ]; then echo "export X_BEARER_TOKEN=$EVAL_X_TOKEN" >> "$CLAUDE_ENV_FILE"; fi
