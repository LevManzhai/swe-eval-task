# Notes

## Where the bugs come from

- Repo: https://github.com/facelessuser/bracex
- Base commit: `3c08a935b08741e8c328c40ec3d8391514968700` (16 December 2026, 3.4 in development)
- Starting source: `bracex/__init__.py` as of `bd85996` (11 October 2026,
  release 3.1.0). `__meta__.py` keeps the base commit's version. The docs
  (`index.md` and the spelling dictionary) are put back to the same commit.

The fixes between 3.1.0 and the base commit rewrite the same parser loop many
times over, so the starting source is the whole file as of 3.1.0, and the
reference patch is the whole difference to the base commit. The upstream
changelog entries 3.2 to 3.4 list the fixes.

Other changes in the starting state:

- **Tests.** The visible tests are upstream's at the base commit, minus
  everything that fails on the starting source. That is 84 Bash cases removed
  from `tests/brace-cases.txt` and `tests/brace-results.txt`, the failing
  entries of the `${...}` and nested-group lists, and these functions:
  `test_many_adjacent_groups*`, `test_many_alternatives_in_list`,
  `test_range_is_lazy`, `test_limit_stops_parsing_adjacent_groups`,
  `test_zero_padded_range_does_not_backtrack`,
  `test_sequence_like_groups_scan_is_not_quadratic`,
  `test_isolated_groups_share_scan_tables`,
  `test_large_integer_range_limit_boundaries` and `test_trailing_backslash`
  (with its case list). The visible suite has 321 tests and passes on both the
  starting source and the reference.
- **Removed files.** `SECURITY.md`, the changelog, and the root dot-directories
  (CI and tool configuration), which describe the reverted fixes. Git history
  is dropped and re-initialized with a single commit.

## Hidden tests

`verifier/hidden/` holds upstream's `test_brace.py` and its two Bash case
files at the base commit, renamed to `hidden_*` so they sit next to the
visible copies. `hidden_test_scaling.py` is written for the task. It builds
`'{x..' * n + '}' * n` for n = 4000 and 16000, and the result must be the
pattern itself, for both `str` and `bytes`, within 10 seconds. The starting
source raises `RecursionError`; the reference takes about 0.1 s.

`hidden_tests.txt` lists 121 ids: everything that fails on the starting
source, plus `test_large_integer_range_limit_boundaries` (its only failures
are subtests), minus four tests left out on purpose:

- `test_isolated_groups_share_scan_tables` and
  `test_sequence_like_groups_scan_is_not_quadratic` check internals (scan
  tables, call counts);
- `test_range_is_lazy` and `test_limit_stops_parsing_adjacent_groups` patch
  internal methods to count calls.

Laziness, early limit errors and scaling stay covered by behavioural tests.

## Checks

- `verifier/alt_fixes/01-int64-bounds-written-differently.patch` is the
  reference with the 64-bit bounds written as `(1 << 63) - 1` and a chained
  comparison.
- `verifier/wrong_fixes/NN-*.patch` is the base-commit source with one
  upstream fix reverted (`git revert -X theirs`). The eight reverts that broke
  the visible suite were dropped (`b6f48f6`, `6f50405`, `7d95633`, `18417e0`,
  `54b2196`, `974b595`, `1f32d69`, `438467d`). The seven kept, with the
  number of hidden ids each fails:

  | Patch | Commit | Fails |
  |---|---|---|
  | 01 `${...}` braces literal | `3c08a93` | 11 |
  | 02 trailing backslash | `98575da` | 9 |
  | 03 unary `+` | `dccf7a5` | 34 |
  | 04 large range truncation | `90aa726` | 13 |
  | 05 float rounding in integer ranges | `159987a` | 2 |
  | 06 64-bit span overflow | `cd73b9c` | 3 |
  | 07 zero-run backtracking | `2aedd91` | 1 (times out) |

  All seven pass the visible suite and fail the hidden tests.

## Difficulty check

Three one-shot attempts, each in a fresh copy of the starting repository with
only `PROBLEM.md`, run offline. Each rewrote the parser (515 to 656 added
lines) and added its own tests. The patches are in `difficulty/`.

First grading, on 121 ids:

| Attempt | Failing | Which |
|---|---|---|
| 1 | 5 | `case231`, `case297`, `case306`, `case307`, `case308` |
| 2 | 5 | the same |
| 3 | 4 | `case297`, `case306`, `case307`, `case308` |

**Fairness review.**

- `case297`, `case306` to `case308` (`{1{a,b}..3}`, `{{11}..3{1..3}b}`,
  `{{11}..3{1..3}b}z`, `{x,{{11}..3{1..3}b}}`) hinge on when an invalid group
  "starts like a sequence". The statement the attempts saw used the phrase
  without defining it. All three inferred a stricter rule (the whole left
  side must be a number or one letter). Bash 5.3 only looks at how each side
  begins. That was a gap in the statement, so these four are credited to all
  three attempts. `PROBLEM.md` now states the rule as Bash applies it, and
  the ids stay in the hidden set.
- `case231` (`{9223372036854775807..-1..4611686018427387904}`) stays. The
  statement says the group is literal when "the distance between start and
  end does not fit in a signed 64-bit integer". The distance here is 2^63,
  which does not fit. Attempts 1 and 2 checked the signed difference
  `last - first` (-2^63, which fits) and expanded the group. This is a misread
  of a rule the statement gives, not a gap in it.

After the review:

| Attempt | Failing | Result |
|---|---|---|
| 1 | 1 | fail |
| 2 | 1 | fail |
| 3 | 0 | pass |

**1 of 3 pass.** The margin is a single case. Both failing attempts made the
same mistake, which suggests a real trap rather than noise, but a reviewer
who reads "distance" as the signed difference would grade this 3 of 3.
