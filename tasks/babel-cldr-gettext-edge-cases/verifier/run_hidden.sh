#!/bin/bash
# The hidden tests are upstream's tests for these fixes, taken from the
# upstream test files at the base commit. They run inside the repository's
# tests/ directory (same subdirectories) so that the conftest files and test
# helpers there are available.
set -e
cp -r /workspace/verifier/hidden/. /workspace/repo/tests/
cd /workspace/repo
mapfile -t IDS < /workspace/verifier/hidden_tests.txt
exec python -m pytest -q -p no:cacheprovider --timeout 120 "${IDS[@]}"
