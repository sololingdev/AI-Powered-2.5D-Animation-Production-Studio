#!/bin/bash
set -euo pipefail
v=$1
if [[ "$v" != v2.* ]]; then
 echo "Use qa/gate.py and explicit milestone review for 3.1 or later. No automatic commit/tag."
 exit 2
fi
prev=$2
test "$(git describe --tags --exact-match)" = "$prev"
echo "$v" > VERSION
log=qa/v3/$v.log
python qa/gate.py "$v" "${3:-projects/star/check.json}" > "$log" 2>&1 || { tail -40 "$log";exit 1; }
grep -E 'Ran |PASS' "$log" | tail -6
git add .
git commit -qm "$v • tested milestone"
git tag "$v"
