#!/bin/bash
# Regenerates the Unicode tables from the solver's tools/unipropgen.py, copies
# the hidden tests into the repository and runs the hidden test ids.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd /workspace/repo
python -c "import hatch_build; hatch_build.generate_unicode_table()" > /dev/null || { echo "table generation failed"; exit 1; }
cp -r "$HERE/hidden/." tests/
mapfile -t IDS < <(grep -v '^\s*$' "$HERE/hidden_tests.txt")
timeout 900 python -m pytest -q -p no:cacheprovider --color=no --tb=line --timeout 60 "${IDS[@]}"
