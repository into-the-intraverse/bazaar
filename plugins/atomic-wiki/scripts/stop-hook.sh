#!/bin/bash
# Stop hook: run the lint, then send Claude back when the lint found errors or enough atoms wait for a page.
# Reads the hook payload on stdin. Prints hook JSON on stdout, or nothing to let Claude stop.

THRESHOLD=8   # compile debt (lines of debt.sh) that starts an automatic compile
BULK=40       # above this the backlog is too large for the end of a turn: tell the user instead

DIR="$(cd "$(dirname "$0")" && pwd)"
PAYLOAD="$(cat)"

ROOT="$(git -C "${CLAUDE_PROJECT_DIR:-$PWD}" rev-parse --show-toplevel 2>/dev/null)" || exit 0
[ -d "$ROOT/wiki" ] || exit 0      # not a wiki project -> no state, no output

# lint.sh rewrites the report from scratch: carry over the findings /atomic-wiki:lint appended to it.
LLM_LINT="$(sed -n '/^## LLM Lint/,$p' "$ROOT/lint-report.md" 2>/dev/null)"
LINT_OUT="$(bash "$DIR/lint.sh" 2>/dev/null)"
[ -n "$LLM_LINT" ] && printf '\n%s\n' "$LLM_LINT" >> "$ROOT/lint-report.md"

# Claude is already continuing because a stop hook asked: never ask twice in one turn.
case "$PAYLOAD" in
  *'"stop_hook_active":true'*|*'"stop_hook_active": true'*) exit 0 ;;
esac

# Ask once per state: a problem a pass could not fix must not bring Claude back every turn.
# first_time <name> <state>: true when <state> differs from the last one recorded under <name>.
# The record lives in the git directory, outside the work tree.
first_time() {
  local file sig
  file="$(cd "$ROOT" && git rev-parse --git-path "$1")"
  case "$file" in /*|[A-Za-z]:*) ;; *) file="$ROOT/$file" ;; esac
  sig="$(printf '%s\n' "$2" | cksum)"
  [ "$(cat "$file" 2>/dev/null)" = "$sig" ] && return 1
  printf '%s\n' "$sig" > "$file" 2>/dev/null
  return 0
}

REASON=""    # for Claude: it does not stop
MESSAGE=""   # for the user only

# Lint errors (broken [[links]], format violations, missing image files). Warnings stay in the report.
ERRORS="$(sed -n 's/^Lint complete: \([0-9][0-9]*\) errors.*/\1/p' <<<"$LINT_OUT")"
ERROR_LINES="$(awk '/^## /{on = ($0 ~ /^## [0-9]+\. (Ghost Links|Format Violations|Ghost Image Embeds)/)} on && /^- /' \
  "$ROOT/lint-report.md" 2>/dev/null | LC_ALL=C sort)"
if first_time atomic-wiki-lint-errors "$ERROR_LINES" && [ "${ERRORS:-0}" -gt 0 ]; then
  REASON="atomic-wiki: lint.sh reports $ERRORS error(s) in lint-report.md: broken [[links]], format violations or missing image files. Fix them, then tell the user what you fixed and anything you could not fix."
fi

# Compile debt.
DEBT="$(bash "$DIR/debt.sh")"
COUNT=0
[ -n "$DEBT" ] && COUNT="$(printf '%s\n' "$DEBT" | wc -l | tr -d ' ')"
if [ "$COUNT" -ge "$THRESHOLD" ] && first_time atomic-wiki-compile-debt "$DEBT"; then
  if [ "$COUNT" -gt "$BULK" ]; then
    MESSAGE="atomic-wiki: $COUNT atoms are not compiled into wiki pages. That is too many for an automatic pass; run /atomic-wiki:compile pending when you have time for it."
  else
    REASON="${REASON:+$REASON }atomic-wiki: $COUNT atoms are not compiled into wiki pages (the list is section 7 of lint-report.md). Run the atomic-wiki:compile skill in pending mode now, then give the user its report."
  fi
fi

if [ -n "$REASON" ] && [ -n "$MESSAGE" ]; then
  printf '{"decision":"block","reason":"%s","systemMessage":"%s"}\n' "$REASON" "$MESSAGE"
elif [ -n "$REASON" ]; then
  printf '{"decision":"block","reason":"%s"}\n' "$REASON"
elif [ -n "$MESSAGE" ]; then
  printf '{"systemMessage":"%s"}\n' "$MESSAGE"
fi
exit 0
