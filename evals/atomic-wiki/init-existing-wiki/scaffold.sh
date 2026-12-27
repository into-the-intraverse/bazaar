#!/usr/bin/env bash
set -eu
mkdir work
cp -R "$(dirname "$0")/repo" work/notes
cd work/notes
git init -q
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm base
printf '#!/bin/sh\n# my own check\nexit 0\n' > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
