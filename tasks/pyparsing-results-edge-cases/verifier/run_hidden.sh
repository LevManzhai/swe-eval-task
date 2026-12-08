#!/bin/bash
# The hidden tests are upstream's tests for these fixes, taken from the
# upstream test files at the base commit (tests/test_unit.py, test_diagram.py
# and test_util.py, copied in as hidden_*.py). The test functions listed in
# hidden_tests.txt are selected by name; most of them run once for each of
# test_unit.py's parser configurations (with and without packrat, left
# recursion, ...).
#
# Two of the bugs make parsing loop forever or backtrack for minutes inside the
# regex engine, where a signal can't interrupt it. The thread-based timeout
# aborts the whole run when a test takes longer than 60 seconds; a regex stuck
# in the C engine holds the interpreter lock even against that, so the run as a
# whole is also limited to 300 seconds (the reference needs about 2). Either
# way the run fails.
set -e
cp /workspace/verifier/hidden/*.py /workspace/repo/tests/
cd /workspace/repo
K=$(paste -sd'|' /workspace/verifier/hidden_tests.txt | sed 's/|/ or /g')
exec timeout 300 python -m pytest -q -p no:cacheprovider --color=no --tb=short \
    --timeout 60 --timeout-method=thread -k "$K" \
    tests/hidden_test_unit.py tests/hidden_test_diagram.py tests/hidden_test_util.py
