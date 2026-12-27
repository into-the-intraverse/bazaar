#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/repo/." .
git init -q
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm base
printf '\nAsk for the reason too.\n' >> atoms/prompting/goal-first.md
