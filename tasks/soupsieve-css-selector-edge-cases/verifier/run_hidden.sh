#!/bin/bash
# The hidden tests are upstream's tests for these fixes, taken from the
# upstream test files at the base commit and copied into the repository's test
# tree as hidden_*.py, next to the files they come from. Only the ids listed in
# hidden_tests.txt are run; the other tests in those copies check internals
# (caches, call counts, private helpers) and are not part of the grade.
#
# test_extra/hidden_test_scaling.py is written for this task. It checks with
# time limits, through public selectors only, the scaling cases that upstream
# checks by counting internal calls (see NOTES.md).
set -u
cp -r /workspace/verifier/hidden/. /workspace/repo/tests/
cd /workspace/repo
mapfile -t IDS < /workspace/verifier/hidden_tests.txt
timeout 1200 python -m pytest -q -p no:cacheprovider --color=no --tb=short \
    --timeout 120 "${IDS[@]}"
