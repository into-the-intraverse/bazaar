#!/bin/bash
# Wiki Lint — Programmatic Layer
# Checks: ghost links, orphan pages, format violations, outdated markers, ghost image embeds,
# missing summaries, compile debt.
# Output: lint-report.md at repo root.
# stop-hook.sh reads the last stdout line ("Lint complete: N errors, ...") and the "- " lines of the
# error sections by name (Ghost Links, Format Violations, Ghost Image Embeds): keep them in step.
# It runs at the end of every turn, and starting a process is slow on Windows: search all files with
# one grep and use bash builtins per file, never a process per page or atom.

ROOT="$(git -C "${CLAUDE_PROJECT_DIR:-$PWD}" rev-parse --show-toplevel 2>/dev/null)" || exit 0
[ -d "$ROOT/wiki" ] || exit 0      # not a wiki project -> no-op silently
WIKI_DIR="$ROOT/wiki"
REPORT="$ROOT/lint-report.md"
ERRORS=0
WARNINGS=0

echo "# Wiki Lint Report" > "$REPORT"
echo "" >> "$REPORT"
echo "> Generated: $(date '+%Y-%m-%d %H:%M')" >> "$REPORT"
echo "" >> "$REPORT"

# Collect wiki slugs as <branch>/<page>, mirroring wiki/<branch>/<page>.md.
declare -A SLUGS
while IFS= read -r f; do
  rel="${f#$WIKI_DIR/}"
  slug="${rel%.md}"
  case "${slug##*/}" in
    _template|README) continue ;;
  esac
  SLUGS["$slug"]=1
done < <(find "$WIKI_DIR" -type f -name '*.md')

# The slugs in a stable order, for the loops below.
PAGES=()
if [ ${#SLUGS[@]} -gt 0 ]; then
  mapfile -t PAGES < <(printf '%s\n' "${!SLUGS[@]}" | sort)
fi

# Matches of a pattern in the .md files under the given folders of $ROOT, as <file>\0<match>\n,
# with <file> relative to $ROOT.
# search <grep options> <pattern> <folder>...
search() {
  ( cd "$ROOT" && grep -raHZ --include='*.md' "$@" 2>/dev/null )
}

# ─── 1. Ghost Links ───
echo "## 1. Ghost Links (links pointing to non-existent pages)" >> "$REPORT"
echo "" >> "$REPORT"
FOUND_GHOST=0

declare -A INCOMING   # slug -> 1 when a page links to it (section 2)
while IFS= read -r -d '' f && IFS= read -r link; do
  slug="${f#wiki/}"; slug="${slug%.md}"
  [ -n "${SLUGS[$slug]}" ] || continue
  link="${link#\[\[}"; link="${link%\]\]}"
  target="${link%%|*}"
  if [ -n "$target" ] && [ -n "${SLUGS[$target]}" ]; then
    INCOMING["$target"]=1
  else
    echo "- \`$slug\` → \`[[$target]]\` (not found)" >> "$REPORT"
    FOUND_GHOST=1
    ((ERRORS++))
  fi
done < <(search -o '\[\[[^]]*\]\]' wiki)

if [ $FOUND_GHOST -eq 0 ]; then
  echo "None." >> "$REPORT"
fi
echo "" >> "$REPORT"

# ─── 2. Orphan Pages ───
echo "## 2. Orphan Pages (no incoming links from other wiki pages)" >> "$REPORT"
echo "" >> "$REPORT"
FOUND_ORPHAN=0

for slug in "${PAGES[@]}"; do
  if [ -z "${INCOMING[$slug]}" ]; then
    echo "- \`$slug\`" >> "$REPORT"
    FOUND_ORPHAN=1
    ((WARNINGS++))
  fi
done

if [ $FOUND_ORPHAN -eq 0 ]; then
  echo "None." >> "$REPORT"
fi
echo "" >> "$REPORT"

# ─── 3. Format Violations ───
echo "## 3. Format Violations" >> "$REPORT"
echo "" >> "$REPORT"
FOUND_FORMAT=0

for slug in "${PAGES[@]}"; do
  # 3a. First line must be `# title`
  first_line=""
  IFS= read -r first_line < "$WIKI_DIR/$slug.md"
  if [[ ! "$first_line" =~ ^#\  ]]; then
    echo "- \`$slug\`: first line is not \`# title\` → \`$first_line\`" >> "$REPORT"
    FOUND_FORMAT=1
    ((ERRORS++))
  fi

  # 3b. Path components must be lowercase with hyphens only
  if [[ "$slug" =~ [A-Z_] ]]; then
    echo "- \`$slug\`: path contains uppercase or underscore" >> "$REPORT"
    FOUND_FORMAT=1
    ((ERRORS++))
  fi

  # 3c. Wiki page must live in a branch subfolder (slug must contain at least one /)
  if [[ "$slug" != */* ]]; then
    echo "- \`$slug\`: wiki page must live in a branch subfolder (wiki/<branch>/<slug>.md)" >> "$REPORT"
    FOUND_FORMAT=1
    ((ERRORS++))
  fi
done

if [ $FOUND_FORMAT -eq 0 ]; then
  echo "None." >> "$REPORT"
fi
echo "" >> "$REPORT"

# ─── 4. Outdated Markers ───
# Tight patterns only — flag temporal claims tied to specific versions/release events
# that are likely to expire. Generic rhetorical "currently"/"now" is intentionally excluded.
echo "## 4. Outdated Markers (time-sensitive language)" >> "$REPORT"
echo "" >> "$REPORT"
FOUND_OUTDATED=0

PATTERNS='currently v[0-9]|latest v[0-9]|just released|recently released|brand new|newly released'

declare -A OUTDATED   # slug -> its matching lines
while IFS= read -r -d '' f && IFS= read -r match; do
  slug="${f#wiki/}"; slug="${slug%.md}"
  OUTDATED["$slug"]+="$match"$'\n'
done < <(search -nE "$PATTERNS" wiki)

for slug in "${PAGES[@]}"; do
  if [ -n "${OUTDATED[$slug]}" ]; then
    echo "### \`$slug\`" >> "$REPORT"
    echo '```' >> "$REPORT"
    printf '%s' "${OUTDATED[$slug]}" >> "$REPORT"
    echo '```' >> "$REPORT"
    FOUND_OUTDATED=1
    ((WARNINGS++))
  fi
done

if [ $FOUND_OUTDATED -eq 0 ]; then
  echo "None." >> "$REPORT"
fi
echo "" >> "$REPORT"

# ─── 5. Ghost Image Embeds ───
# Every ![...](path) in atoms/ and wiki/ must resolve to an existing file
# relative to the markdown file's directory. External URLs are not checked.
echo "## 5. Ghost Image Embeds (image paths that do not resolve)" >> "$REPORT"
echo "" >> "$REPORT"
FOUND_GHOST_IMG=0

while IFS= read -r -d '' f && IFS= read -r embed; do
  case "${f##*/}" in
    _template.md|README.md) continue ;;
  esac
  path="${embed#*\](}"; path="${path%)}"
  path="${path%% *}"   # drop optional markdown title after the path
  case "$path" in
    http://*|https://*|data:*) continue ;;
  esac
  if [ ! -f "$ROOT/${f%/*}/$path" ]; then
    echo "- \`$f\` → \`$path\` (missing)" >> "$REPORT"
    FOUND_GHOST_IMG=1
    ((ERRORS++))
  fi
done < <(search -o '!\[[^]]*\]([^)]*)' atoms wiki)

if [ $FOUND_GHOST_IMG -eq 0 ]; then
  echo "None." >> "$REPORT"
fi
echo "" >> "$REPORT"

# ─── 6. Missing Summaries ───
# The first non-blank line after the title must be a `> summary` blockquote —
# gen-index.sh copies it into index.md so pages can be picked without opening them.
echo "## 6. Missing Summaries (no \`> summary\` line under the title)" >> "$REPORT"
echo "" >> "$REPORT"
FOUND_NO_SUMMARY=0

# True when the first non-blank line after the title of <file> is a `> summary`.
has_summary() {
  local line summary='^> ?[^[:space:]]'
  {
    IFS= read -r line
    while IFS= read -r line || [ -n "$line" ]; do
      [[ "$line" =~ ^[[:space:]]*$ ]] && continue
      [[ "$line" =~ $summary ]]
      return
    done
  } < "$1"
  return 1
}

for slug in "${PAGES[@]}"; do
  if ! has_summary "$WIKI_DIR/$slug.md"; then
    echo "- \`$slug\`" >> "$REPORT"
    FOUND_NO_SUMMARY=1
    ((WARNINGS++))
  fi
done

if [ $FOUND_NO_SUMMARY -eq 0 ]; then
  echo "None." >> "$REPORT"
fi
echo "" >> "$REPORT"

# ─── 7. Compile Debt ───
# Atoms no page was compiled from, and pages compiled from an older or deleted atom (debt.sh).
# The Stop hook starts `/atomic-wiki:compile pending` once this list is long enough.
echo "## 7. Compile Debt (atoms the wiki pages do not cover yet)" >> "$REPORT"
echo "" >> "$REPORT"
DEBT="$(bash "$(dirname "$0")/debt.sh")"

if [ -n "$DEBT" ]; then
  while IFS=' ' read -r kind atom page; do
    case "$kind" in
      uncompiled) echo "- \`$atom\`: in no page" >> "$REPORT" ;;
      stale)      echo "- \`$atom\`: changed since \`$page\` was compiled" >> "$REPORT" ;;
      gone)       echo "- \`$atom\`: deleted, still listed by \`$page\`" >> "$REPORT" ;;
    esac
    ((WARNINGS++))
  done <<<"$DEBT"
else
  echo "None." >> "$REPORT"
fi
echo "" >> "$REPORT"

# ─── Summary ───
echo "---" >> "$REPORT"
echo "" >> "$REPORT"
echo "**Summary**: $ERRORS errors, $WARNINGS warnings across ${#SLUGS[@]} wiki pages" >> "$REPORT"

echo "Lint complete: $ERRORS errors, $WARNINGS warnings. Report: $REPORT"
