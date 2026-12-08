#!/usr/bin/env bash
# Commit derived data and results, then push, rebasing on top of any newer commit.
set -u
git config user.name "kme-bot"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add data results
git diff --cached --quiet && exit 0
git commit -q -m "data: $(date -u +%Y-%m-%dT%H:%MZ)"
for i in 1 2 3; do
  git pull -q --rebase && git push -q && exit 0
  sleep $((i * 5))
done
exit 1
