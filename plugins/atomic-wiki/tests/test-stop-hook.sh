#!/bin/bash
# Verifies stop-hook.sh sends Claude back to compile once debt reaches the threshold, and to fix lint errors,
# each only once per state.
set -u
PLUGIN_DIR="$(cd "$(dirname "$0")/.." && pwd)"
HOOK="$PLUGIN_DIR/scripts/stop-hook.sh"
fail=0

project() { # project <atom count> -> path of a wiki project with that many uncompiled atoms
  local t; t="$(mktemp -d)"; git -C "$t" init -q; mkdir -p "$t/wiki/mcp" "$t/atoms/mcp"
  local i; for i in $(seq 1 "$1"); do
    printf -- '---\nid: mcp/a%s\nversion: 1\n---\n\nClaim.\n' "$i" > "$t/atoms/mcp/a$i.md"
  done
  echo "$t"
}
hook() { ( cd "$1" && printf '%s' "$2" | CLAUDE_PROJECT_DIR="$1" bash "$HOOK" 2>/dev/null ); }
IDLE='{"hook_event_name":"Stop","stop_hook_active":false}'
ACTIVE='{"hook_event_name":"Stop","stop_hook_active":true}'

# Case 1: below the threshold -> no output, lint report still written.
t1="$(project 7)"; out="$(hook "$t1" "$IDLE")"
if [ -z "$out" ] && [ -f "$t1/lint-report.md" ]; then echo "PASS case1"; else echo "FAIL case1: $out"; fail=1; fi

# Case 2: at the threshold -> block with the count; the same debt does not block twice.
t2="$(project 8)"; out="$(hook "$t2" "$IDLE")"; again="$(hook "$t2" "$IDLE")"
if grep -q '"decision":"block"' <<<"$out" && grep -q '8 atoms' <<<"$out" && [ -z "$again" ]; then
  echo "PASS case2"
else
  echo "FAIL case2: $out / $again"; fail=1
fi

# Case 3: debt that changed since the last block blocks again.
printf -- '---\nid: mcp/b\nversion: 1\n---\n\nClaim.\n' > "$t2/atoms/mcp/b.md"
out="$(hook "$t2" "$IDLE")"
if grep -q '"decision":"block"' <<<"$out" && grep -q '9 atoms' <<<"$out"; then echo "PASS case3"; else echo "FAIL case3: $out"; fail=1; fi

# Case 4: while Claude is already continuing from a stop hook -> never block.
t4="$(project 12)"; out="$(hook "$t4" "$ACTIVE")"
if [ -z "$out" ]; then echo "PASS case4"; else echo "FAIL case4: $out"; fail=1; fi

# Case 5: a backlog too large for one pass -> tell the user, do not block.
t5="$(project 41)"; out="$(hook "$t5" "$IDLE")"
if grep -q '"systemMessage"' <<<"$out" && ! grep -q '"decision"' <<<"$out" && grep -q '41 atoms' <<<"$out"; then
  echo "PASS case5"
else
  echo "FAIL case5: $out"; fail=1
fi

# Case 6: not a wiki project -> no output, exit 0, no state written into its git directory.
t6="$(mktemp -d)"; git -C "$t6" init -q; out="$(hook "$t6" "$IDLE")"; rc=$?
if [ -z "$out" ] && [ $rc -eq 0 ] && ! ls "$t6/.git" | grep -q '^atomic-wiki'; then
  echo "PASS case6"
else
  echo "FAIL case6: $out rc=$rc"; fail=1
fi

# Case 7: the state file stays out of the work tree.
if [ -z "$(git -C "$t2" status --porcelain -- . ':!atoms' ':!wiki' ':!lint-report.md')" ]; then echo "PASS case7"; else echo "FAIL case7"; fail=1; fi

# Case 8: a lint error and no debt -> block about the error; the same errors do not block twice; a new one does.
t8="$(project 1)"
printf '# Auth\n\n> s\n\nSee [[mcp/missing]].\n\n---\n*Compiled from atoms: mcp/a1@1*\n' > "$t8/wiki/mcp/auth.md"
out="$(hook "$t8" "$IDLE")"; again="$(hook "$t8" "$IDLE")"
printf '# Transport\n\n> s\n\nSee [[mcp/gone]] and [[mcp/auth]].\n' > "$t8/wiki/mcp/transport.md"
third="$(hook "$t8" "$IDLE")"
if grep -q '"decision":"block"' <<<"$out" && grep -q '1 error' <<<"$out" && ! grep -q 'not compiled' <<<"$out" \
  && [ -z "$again" ] && grep -q '"decision":"block"' <<<"$third" && grep -q '2 error' <<<"$third"; then
  echo "PASS case8"
else
  echo "FAIL case8: $out / $again / $third"; fail=1
fi

# Case 9: lint errors and debt at the threshold -> one block that names both.
t9="$(project 8)"; printf '# Auth\n\n> s\n\nSee [[mcp/missing]].\n' > "$t9/wiki/mcp/auth.md"
out="$(hook "$t9" "$IDLE")"
if [ "$(grep -o '"decision"' <<<"$out" | wc -l | tr -d ' ')" = 1 ] && grep -q 'error(s)' <<<"$out" && grep -q '8 atoms' <<<"$out"; then
  echo "PASS case9"
else
  echo "FAIL case9: $out"; fail=1
fi

# Case 10: lint errors and a backlog too large for one pass -> block about the errors, message the user about the backlog.
t10="$(project 41)"; printf '# Auth\n\n> s\n\nSee [[mcp/missing]].\n' > "$t10/wiki/mcp/auth.md"
out="$(hook "$t10" "$IDLE")"
if grep -q '"decision":"block"' <<<"$out" && grep -q '"reason":"[^"]*error(s)' <<<"$out" \
  && grep -q '"systemMessage":"[^"]*41 atoms' <<<"$out"; then
  echo "PASS case10"
else
  echo "FAIL case10: $out"; fail=1
fi

# Case 11: the findings /atomic-wiki:lint appended to the report survive the hook, once, turn after turn.
t11="$(project 1)"; hook "$t11" "$IDLE" >/dev/null
printf '\n## LLM Lint\n\n### Contradictions\n\n- a page against b page\n' >> "$t11/lint-report.md"
hook "$t11" "$IDLE" >/dev/null; hook "$t11" "$ACTIVE" >/dev/null
if [ "$(grep -c '^## LLM Lint' "$t11/lint-report.md")" = 1 ] && [ "$(grep -c '^## 7\. ' "$t11/lint-report.md")" = 1 ] \
  && [ "$(tail -n 1 "$t11/lint-report.md")" = '- a page against b page' ]; then
  echo "PASS case11"
else
  echo "FAIL case11"; fail=1
fi

rm -rf "$t1" "$t2" "$t4" "$t5" "$t6" "$t8" "$t9" "$t10" "$t11"
exit $fail
