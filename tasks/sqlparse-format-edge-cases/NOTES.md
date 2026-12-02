# Notes

## Where the bugs come from

- Repo: https://github.com/andialbrecht/sqlparse
- Base commit: `7d5bbe37a381913c2e86c135833ce4329c642cd0` (30 November 2026, release 0.6.1 plus a README update)

| Commit | Date | What it fixed |
|---|---|---|
| `be3b7a6` | 2026-11-01 | Fix quadratic format DoS in newline splitting |
| `20caed8` | 2026-11-01 | Prevent CLI from truncating files on format errors |
| `3512a9d` | 2026-11-01 | Fix formatter crashes on malformed grouped input |
| `bb3c50a` | 2026-10-20 | Escape dollar signs in PHP output format (CVE-2026-112307) |
| `519e416` | 2026-08-13 | Pair comment/dollar-quote delimiters at the lexer position |
| `a51df6d` | 2026-07-25 | Measure reindent offsets backwards to avoid quadratic CPU use |
| `ef2012a` | 2026-08-10 | Fix quadratic DoS in group_comments (GHSA-f2ff-p2ww-7p4p) |
| `d1d8060` | 2026-07-01 | Fix ReDoS in the lexer's handling of dollar-quoted literals and multiline comments |
| `53ff44b` | 2026-06-29 | Escape backslashes in output formatters |
| `a194d31` | 2026-07-25 | Keep keyword before leading-dot float literal (issue601) |
| `f66d12c` | 2026-07-19 | Fix get_real_name for names with more than two dotted parts (#332) |
| `ac3b9e0` | 2026-06-16 | Recognize MATERIALIZED as a keyword (issue752) |
| `111b35c` | 2026-07-22 | Fix function grouping skipped for lowercase 'as' in CREATE TABLE AS SELECT |
| `26d7d65` | 2026-07-03 | Recognize ROW_FORMAT as a keyword (issue773) |
| `939b129` | 2026-06-01 | Set group value from child tokens to avoid quadratic grouping |

All 15 reverse cleanly at the base commit (source under `sqlparse/`), newest
first. The reference patch is +296 / −88 lines in ten files.

Other changes in the starting state:

- **Docs.** The changelog entries for these fixes are removed from
  `CHANGELOG`: all of 0.6.1's notes except the end-of-maintenance message,
  and 0.6.0's security notes and five bug fixes.
- **Agent guidance.** The repository ships coding-agent instruction files
  (`AGENTS.md` and similar), `CONTRIBUTING.md` and `SECURITY.md` at its
  root. The Dockerfile removes every root markdown file except the README.
- **Benchmarks.** `benchmarks/` is removed. Its scripts are scaling
  benchmarks for exactly the code paths of the performance fixes, with the
  inputs from the advisories, so they would point straight at the bugs.
- **Tests.** Tests the fixes added are removed, and tests they changed are
  put back where that applies. Four test functions that still fail on the
  starting state are removed (two nesting-time tests, `ROW_FORMAT`,
  `MATERIALIZED`). The upstream suite then passes on both the starting state
  and the reference: 485 passed.

## The hidden tests

`verifier/run_hidden.sh` copies the files in `verifier/hidden/` into
`tests/` and runs the ids in `verifier/hidden_tests.txt`, 35 cases with
120 seconds per test. The starting state fails 32 of them.

- **Upstream's tests.** Upstream's test files at the base commit, for every
  file the fixes touched. The 15 test functions the starting state fails are
  run.
- **`hidden_test_task_extra.py`, written for this task.** Three of the fixes
  (`d1d8060`, `ef2012a`, `a51df6d`) were checked upstream only by benchmark
  scripts, so this file covers them:
  - time-limited tests on those scripts' inputs, with limits of 1.5 to 2
    seconds. The reference needs 0.06 to 0.4 seconds there, and the starting
    state 1.7 to 5 seconds;
  - three tokenization checks for `519e416`, delimiters inside strings and
    comments.

Loosened before grading: the two CLI tests checked the message text
("Failed to format"). They now check only the `[ERROR]` prefix that every
`sqlformat` error has. The statement says wording isn't graded.

Fairness review after grading. Every attempt was re-graded after each change.

- **Nesting-depth tests.** These matched the message "Maximum grouping
  depth". They now accept any `SQLParseError`; the one-second limit stays.
- **`get_parent_name('db.schema.tbl.col')`.** Upstream returns `db`, while
  attempts returned the immediate parent. The statement doesn't say which,
  so that assertion is dropped; the `get_real_name` assertions stay.
- **PHP output across a line break.** Upstream turns the line break into a
  space. The statement asks that the generated string equal the input SQL,
  and one attempt kept the line break as an escaped `\n`, which follows the
  statement more closely. The test now checks only that both lines are
  emitted and that every `$` inside the generated strings is escaped.

## Checking the checker

`run.sh` runs 36 checks on the starting state, the reference, one
alternative and fifteen wrong solutions. Each is checked against the
upstream suite and the hidden tests.

- `verifier/alt_fixes/01-alternative-spellings.patch` escapes PHP strings
  with a translation table and finds the last dot with a list comprehension.
- `verifier/wrong_fixes/NN-without-<commit>.patch` is the reference without
  one fix. Two are built differently:
  - `53ff44b`: the backslash replacement is removed by hand.
  - `d1d8060`: it is reverted together with `519e416`, which reworked the
    same code.
  
  All fifteen pass the upstream suite and fail between 1 and 9 hidden cases.

## Difficulty check

A strong coding agent gets `PROBLEM.md` and the repository, one try. Three
attempts are run. The task is accepted if at most one of the three passes.

| Attempt | Result | What it missed |
|---|---|---|
| 1 | **failed**, 33 / 35 | `MATERIALIZED` and `ROW_FORMAT` keywords |
| 2 | **failed**, 31 / 35 | deep nesting still takes 2.8 s and 5.3 s to reach the depth limit; the two keywords |
| 3 | **failed**, 31 / 35 | `a BETWEEN .03 AND .06` (keyword before a leading-dot number); the two keywords |

**Result: accepted, 0 of 3.**

All three attempts (`difficulty/attempt-N.patch`, +731/−189, +634/−114 and
+884/−169 lines) fixed the reported PHP interpolation and did a great deal
beyond it:
- they rewrote the output filters, the lexer's delimiter handling and the
  CLI;
- they made comment-only statements, long lists and reindent offsets
  linear;
- they implemented `right_margin`, which used to raise
  `NotImplementedError`;
- each fuzzed `format()` with its own scripts.

Each keeps the upstream suite green.

### What I make of it

- **The keyword checks are the weakest part.** The statement asks for
  keywords to be recognised "in less common statements", but finding that
  `MATERIALIZED` and `ROW_FORMAT` in particular are missing from a long
  keyword list takes knowledge of PostgreSQL and MySQL DDL, not reasoning
  from the statement. If those two checks are discounted, attempt 1 passes,
  while attempt 2 (deep nesting, which the statement names under point 5)
  and attempt 3 (`BETWEEN .03`, a keyword next to a number, named under
  point 2) still fail. That is 1 of 3, which is still accepted.
- Every attempt fixed the five performance bugs that had tests, except
  attempt 2's nesting case.
