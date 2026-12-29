#!/usr/bin/env bash
# Builds a wiki of 34 pages from facts.txt: two atoms and one source note per page.
set -eu
here="$(dirname "$0")"
atom() { # branch slug claim source
  mkdir -p "atoms/$1"
  printf -- '---\nid: %s/%s\ntype: explanation\ndepth: beginner\nsource_type: note\nsource_ids: ["%s"]\nreuse_score: high\nconfidence: high\ntags: []\nversion: 1\n---\n\n%s\n' "$1" "$2" "$4" "$3" > "atoms/$1/$2.md"
}
printf '# Index\n' > index.md
last=
while IFS='|' read -r branch page title summary a claim_a b claim_b; do
  mkdir -p "wiki/$branch" "raw/$branch"
  atom "$branch" "$a" "$claim_a" "raw/$branch/$page.md"
  atom "$branch" "$b" "$claim_b" "raw/$branch/$page.md"
  printf '# Notes on: %s\n\n%s %s\n' "$title" "$claim_a" "$claim_b" > "raw/$branch/$page.md"
  printf '# %s\n\n> %s\n\n%s %s\n\n---\n*Compiled from atoms: %s/%s@1, %s/%s@1*\n' "$title" "$summary" "$claim_a" "$claim_b" "$branch" "$a" "$branch" "$b" > "wiki/$branch/$page.md"
  if [ "$branch" != "$last" ]; then
    printf '\n## %s\n\n| Page | Title | Summary |\n|---|---|---|\n' "$branch" >> index.md
    last=$branch
  fi
  printf '| %s/%s | %s | %s |\n' "$branch" "$page" "$title" "$summary" >> index.md
done < "$here/facts.txt"
# the answer: an atom that no page has yet
atom plants cactus-winter 'From November to March water a cactus only once in six weeks: in the cold a wet root rots.' raw/plants/cactus.md
printf '# Notes on: cactus\n\nLost one last winter, watered it like the others. Now once in six weeks from November to March.\n' > raw/plants/cactus.md
