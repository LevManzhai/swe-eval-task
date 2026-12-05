#!/bin/bash
# The hidden tests are upstream's tests for these fixes, taken from the
# upstream test files at the base commit and placed next to the originals in
# tests/ (as hidden_*.py), plus hidden_test_task_extra.py. They run with
# unittest, the project's own runner, through run_hidden.py, which gives each
# test a time limit: some of the bugs make rendering take quadratic or cubic
# time.
set -e
cp -r /workspace/verifier/hidden/. /workspace/repo/tests/
cd /workspace/repo
mapfile -t IDS < /workspace/verifier/hidden_tests.txt
exec timeout 1200 python /workspace/verifier/run_hidden.py "${IDS[@]}"
