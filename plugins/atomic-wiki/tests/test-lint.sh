#!/bin/bash
# Verifies lint.sh resolves the CONSUMER git root and no-ops outside wiki projects.
set -u
PLUGIN_DIR="$(cd "$(dirname "$0")/.." && pwd)"
LINT="$PLUGIN_DIR/scripts/lint.sh"
fail=0

# Case 1: a wiki project -> lint-report.md is written at the project root.
t1="$(mktemp -d)"; git -C "$t1" init -q
mkdir -p "$t1/wiki/mcp"; printf '# Auth\n\nbody\n' > "$t1/wiki/mcp/auth.md"
( cd "$t1" && CLAUDE_PROJECT_DIR="$t1" bash "$LINT" >/dev/null 2>&1 )
if [ -f "$t1/lint-report.md" ]; then echo "PASS case1"; else echo "FAIL case1"; fail=1; fi

# Case 2: a git repo WITHOUT wiki/ -> no-op, no report.
t2="$(mktemp -d)"; git -C "$t2" init -q
( cd "$t2" && CLAUDE_PROJECT_DIR="$t2" bash "$LINT" >/dev/null 2>&1 )
if [ ! -f "$t2/lint-report.md" ]; then echo "PASS case2"; else echo "FAIL case2"; fail=1; fi

# Case 3: image embeds -> missing targets flagged (atoms + wiki), existing ones pass.
t3="$(mktemp -d)"; git -C "$t3" init -q
mkdir -p "$t3/wiki/mcp" "$t3/atoms/mcp" "$t3/raw/src/images"
printf 'x' > "$t3/raw/src/images/good.jpg"
printf '# Auth\n\n![ok](../../raw/src/images/good.jpg)\n' > "$t3/wiki/mcp/auth.md"
printf -- '---\nid: mcp/a\nversion: 1\n---\n\n![gone](../../raw/src/images/missing.jpg)\n' > "$t3/atoms/mcp/a.md"
( cd "$t3" && CLAUDE_PROJECT_DIR="$t3" bash "$LINT" >/dev/null 2>&1 )
if grep -q 'missing.jpg' "$t3/lint-report.md" && ! grep -q 'good.jpg' "$t3/lint-report.md"; then
  echo "PASS case3"
else
  echo "FAIL case3"; fail=1
fi

# Case 4: a page without a `> summary` line under the title is flagged; one with it is not.
t4="$(mktemp -d)"; git -C "$t4" init -q
mkdir -p "$t4/wiki/mcp"
printf '# Auth\n\n> How tokens flow.\n\nbody\n' > "$t4/wiki/mcp/auth.md"
printf '# Transport\n\nbody\n' > "$t4/wiki/mcp/transport.md"
( cd "$t4" && CLAUDE_PROJECT_DIR="$t4" bash "$LINT" >/dev/null 2>&1 )
section="$(sed -n '/^## 6\. Missing Summaries/,/^---$/p' "$t4/lint-report.md")"
if grep -qF '`mcp/transport`' <<<"$section" && ! grep -qF '`mcp/auth`' <<<"$section"; then
  echo "PASS case4"
else
  echo "FAIL case4"; fail=1
fi

# Case 5: compile debt -> an atom in no page and an atom newer than its page are listed in section 7.
t5="$(mktemp -d)"; git -C "$t5" init -q
mkdir -p "$t5/wiki/mcp" "$t5/atoms/mcp"
printf -- '---\nid: mcp/a\nversion: 2\n---\n\nClaim.\n' > "$t5/atoms/mcp/a.md"
printf -- '---\nid: mcp/b\nversion: 1\n---\n\nClaim.\n' > "$t5/atoms/mcp/b.md"
printf -- '---\nid: mcp/c\nversion: 1\n---\n\nClaim.\n' > "$t5/atoms/mcp/c.md"
printf '# Auth\n\n> s\n\nbody\n\n---\n*Compiled from atoms: mcp/a@1, mcp/c@1*\n' > "$t5/wiki/mcp/auth.md"
( cd "$t5" && CLAUDE_PROJECT_DIR="$t5" bash "$LINT" >/dev/null 2>&1 )
section="$(sed -n '/^## 7\. Compile Debt/,/^---$/p' "$t5/lint-report.md")"
if grep -qF '`mcp/b`: in no page' <<<"$section" && grep -qF '`mcp/a`: changed since `mcp/auth`' <<<"$section" \
  && ! grep -qF '`mcp/c`' <<<"$section"; then
  echo "PASS case5"
else
  echo "FAIL case5"; fail=1
fi

# Case 6: broken link, orphan, bad title and outdated marker are each reported in their section.
t6="$(mktemp -d)"; git -C "$t6" init -q
mkdir -p "$t6/wiki/mcp"
printf '# Auth\n\n> s\n\n[[mcp/transport|the transport]] and [[mcp/nope]] and [[]]\n' > "$t6/wiki/mcp/auth.md"
printf 'Transport\n\n> s\n\nThis was just released.\n' > "$t6/wiki/mcp/transport.md"
printf '[[mcp/ignored]]\n' > "$t6/wiki/mcp/README.md"
out="$( cd "$t6" && CLAUDE_PROJECT_DIR="$t6" bash "$LINT" 2>&1 )"
report="$(cat "$t6/lint-report.md")"
orphans="$(sed -n '/^## 2\. /,/^## 3\. /p' <<<"$report")"
if grep -qF '`mcp/auth` → `[[mcp/nope]]` (not found)' <<<"$report" && ! grep -qF 'mcp/ignored' <<<"$report" \
  && grep -qF -- '- `mcp/auth`' <<<"$orphans" && ! grep -qF '`mcp/transport`' <<<"$orphans" \
  && grep -qF '`mcp/transport`: first line is not' <<<"$report" && grep -qF '5:This was just released.' <<<"$report" \
  && [[ "$out" == "Lint complete: 3 errors, 2 warnings."* ]]; then
  echo "PASS case6"
else
  echo "FAIL case6: $out"; fail=1
fi

# Case 7: the number of processes does not grow with the wiki (the lint runs at the end of every turn).
# Stand-ins on PATH log each call and hand over to the real tool.
t7="$(mktemp -d)"; git -C "$t7" init -q
mkdir -p "$t7/bin" "$t7/wiki/mcp" "$t7/atoms/mcp"
for tool in grep sed awk head basename dirname; do
  printf '#!/bin/bash\necho x >> "%s/calls"\nexec "%s" "$@"\n' "$t7" "$(command -v $tool)" > "$t7/bin/$tool"
  chmod +x "$t7/bin/$tool"
done
calls() {   # calls <pages>: write that many pages and atoms, lint, print the number of tool calls
  local i
  for ((i = 1; i <= $1; i++)); do
    printf '# P\n\n> s\n\n[[mcp/p1]]\n' > "$t7/wiki/mcp/p$i.md"
    printf -- '---\nid: mcp/a%s\nversion: 1\n---\n\nClaim.\n' "$i" > "$t7/atoms/mcp/a$i.md"
  done
  : > "$t7/calls"
  ( cd "$t7" && PATH="$t7/bin:$PATH" CLAUDE_PROJECT_DIR="$t7" bash "$LINT" >/dev/null 2>&1 )
  wc -l < "$t7/calls" | tr -d ' '
}
few="$(calls 2)"; many="$(calls 12)"
if [ "$few" -gt 0 ] && [ "$few" = "$many" ]; then echo "PASS case7"; else echo "FAIL case7: $few calls for 2 pages, $many for 12"; fail=1; fi

rm -rf "$t1" "$t2" "$t3" "$t4" "$t5" "$t6" "$t7"
exit $fail
