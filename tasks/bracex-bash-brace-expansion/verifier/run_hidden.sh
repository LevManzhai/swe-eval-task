#!/bin/bash
# Copies the hidden tests into the repository and runs the hidden test ids.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd /workspace/repo
cp -r "$HERE/hidden/." tests/
mapfile -t IDS < <(grep -v '^\s*$' "$HERE/hidden_tests.txt")
ulimit -v 4000000
timeout 900 python -m pytest -q -p no:cacheprovider --color=no --tb=line --timeout 60 "${IDS[@]}"
