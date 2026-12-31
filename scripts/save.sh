#!/usr/bin/env bash
# Used by the workflows: commit the given files if they changed, and push.
# Usage: save.sh "message" file...
set -euo pipefail
message=$1; shift
git add -- "$@"
if git diff --cached --quiet; then echo "Nothing changed."; exit 0; fi
git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" commit -qm "$message"
for try in 1 2 3 4; do      # someone else may have pushed in the meantime
  if git push -q; then echo "Saved."; exit 0; fi
  sleep $((try * 2))
  git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" pull -q --rebase
done
echo "Could not push." >&2; exit 1
