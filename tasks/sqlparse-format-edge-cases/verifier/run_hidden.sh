#!/bin/bash
# The hidden tests are upstream's tests for these fixes, taken from the
# upstream test files at the base commit. They run inside the repository's
# tests/ directory so that tests/conftest.py provides their fixtures. Some of
# the bugs make formatting take quadratic time, so each test has a time limit.
set -e
cp /workspace/verifier/hidden/*.py /workspace/repo/tests/
cd /workspace/repo
mapfile -t IDS < /workspace/verifier/hidden_tests.txt
exec python -m pytest -q -p no:cacheprovider --timeout 120 "${IDS[@]}"
