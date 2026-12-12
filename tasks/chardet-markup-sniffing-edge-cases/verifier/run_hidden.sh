#!/bin/bash
# The hidden tests are upstream's tests for these fixes, taken from the
# upstream test files at the base commit and copied in as tests/hidden_*.py so
# that tests/conftest.py and tests/utf8_oracle.py are available to them. The
# test ids listed in hidden_tests.txt are the ones that fail on the starting
# state. Two of upstream's tests read private names that only the upstream fix
# introduced; in the copies, one of them is removed and the other gets its two
# constants spelled out (see NOTES.md).
set -e
cp /workspace/verifier/hidden/*.py /workspace/repo/tests/
cd /workspace/repo
mapfile -t IDS < /workspace/verifier/hidden_tests.txt
exec timeout 600 python -m pytest -q -p no:cacheprovider --color=no --tb=short \
    --timeout 120 "${IDS[@]}"
