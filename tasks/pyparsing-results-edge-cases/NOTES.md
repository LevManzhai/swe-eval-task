# Notes

## Where the bugs come from

- Repo: https://github.com/pyparsing/pyparsing
- Base commit: `2b41a32f2e9a3ee322d44d65b415547a2e64b569` (1 December 2026, 3.3.3 in development)

| Commit | Date | What it fixed |
|---|---|---|
| `2b41a32` | 2026-12-01 | Escape parser element names in generated railroad diagram HTML (#730) |
| `850e787` | 2026-11-23 | Keep a single optional repetition as Opt (#682) |
| `cd15b71` | 2026-11-23 | Fix QuotedString octal, hex, and \u escape translation (#696) |
| `d979037` | 2026-11-23 | Handle single-use iterables in make_compressed_re (#710) |
| `733170c` | 2026-11-23 | Honor bounded repetition limits in Each (#715) |
| `1e7d5bc` | 2026-11-23 | Fix exponential backtracking in quoted string regexes (#725) |
| `65d5035` | 2026-06-24 | Store a parse action's non-list return value whole under its results name |
| `efd56db` | 2026-08-18 | Fix match_previous_expr to match nested and repeated expressions (#653) |
| `51560ca` | 2026-08-12 | Fix RecursionError for bounded repetition with large upper bound (#332) |
| `b0e2777` | 2026-07-20 | Guard ParseResults.__iadd__ against non-ParseResults operands |
| `59b167d` | 2026-07-25 | Preserve whitespace in QuotedString multi-char delimiters (#492) |
| `d3388aa` | 2026-07-20 | Carry a rounded-up fractional second in as_datetime instead of overflowing |
| `a5e0807` | 2026-07-03 | Escape control characters in set_debug() debug output |
| `e378aaf` | 2026-06-24 | as_datetime passes ParseResults instead of input string to ParseException |
| `73a8b55` | 2026-06-20 | Fix as_datetime mis-scaling fractional seconds into microsecond field |
| `dd391e8` | 2026-08-08 | Redo regex for builtin quoted string expressions |
| `4fb4aa0` | 2026-08-08 | Make Word(max) consistent between the regex and non-regex paths |

These are the source parts (`pyparsing/`, without version bumps), reverted
at the base commit newest first. The reference patch is +194 / −118 lines in
six files.

Left out: six more `ParseResults` and `Located` fixes from the same months
(`a6ae98b`, `6f2fbcb`, `94842d0`, `92f52e2`, `16f3486`, `0a2d906`), which
don't reverse over later refactors of `results.py` and `core.py`.

Other changes in the starting state:

- **Changelog.** The `CHANGES` entries for the reverted fixes are removed.
  The entries for fixes that stay in the code are kept.
- **Tests.** Tests the fixes added are removed, and tests they changed are
  put back where that applies. The tests of four commits whose test changes
  don't revert cleanly (`65d5035`, `51560ca`, `e378aaf`, `73a8b55`) are
  removed by hand, together with `testQuotedStringOctalHexUnicodeEscapes`
  and two `as_datetime` subtests. The upstream suite (`tests` and
  `examples/tiny/tests`) then passes on both the starting state and the
  reference: 2,064 passed, 27 skipped.
- **Repository files.** `BUILDING.md` and `CONTRIBUTING.md` are removed with
  the other root markdown files; the README is reStructuredText and stays.

## The hidden tests

`verifier/run_hidden.sh` copies upstream's `tests/test_unit.py`,
`test_diagram.py` and `test_util.py` at the base commit into `tests/` (as
`hidden_*.py`), and selects the 18 test functions in
`verifier/hidden_tests.txt` by name. Most of them run once for each of
`test_unit.py`'s parser configurations: 101 cases and 288 subtests. The
reference passes them in about 2 seconds.

Two of the bugs never return:
- `Each` with a nullable bounded member loops forever (`733170c`);
- the quoted-string regexes backtrack exponentially on an unclosed quote
  (`1e7d5bc`).

So the run uses pytest-timeout's thread method (60 seconds per test, which
aborts the whole run). A regex stuck in the C engine holds the interpreter
lock even against that, so the run is also capped at 300 seconds. Either way
a hang fails the run; the starting state hangs.

Not used:
- `testExceptionExplainVariations` and `testMiscellaneousExceptionBits`
  fail on the reference too, because they compare traceback file names and
  line numbers that change when the file is copied in.
- **The new `max=` argument.** `51560ca` and `733170c` add a `max=` argument
  to `ZeroOrMore` and `OneOrMore`, and eight of upstream's tests construct
  their expressions with it (`testZeroOrMoreMax`, `testOneOrMoreMax`, their
  `Negative` variants, and four `testEachWith...BoundedMatch` tests). The
  starting state has no such argument and the statement doesn't ask for
  one, so those tests are dropped. Rewriting them with the existing
  `expr[min, max]` syntax was tried and doesn't work: in the reference,
  `Each` only treats the `max=` form as a bounded member. Bounded
  repetition is still tested through `testEachWithBoundedSlice`,
  `testBoundedRepetitionLargeUpperBound(EarlyExit)` and
  `testSingleOptionalRepetitionKeepsScalarResultsName`.

Loosened after grading: `as_datetime` on `...00.999999999` and
`...59.9999995`. Upstream rounds to the nearest microsecond and carries into
the next second. One attempt truncated the digits past microseconds instead,
which is also an exact reading of "converts every valid timestamp", so
both results are accepted. Raising is still a failure. Every attempt was
re-graded after these changes.

## Checking the checker

`run.sh` runs 38 checks on the starting state, the reference, one
alternative and sixteen wrong solutions. Each is checked against the
upstream suite and the hidden tests.

- `verifier/alt_fixes/01-alternative-spellings.patch` dedupes
  `make_compressed_re`'s words with a set and a list comprehension.
- `verifier/wrong_fixes/NN-without-<commit>.patch` is the reference without
  one fix. Two are written by hand: `51560ca` brings back the recursive
  optional chain, and `73a8b55` brings back the millisecond scaling. There
  is none for `dd391e8`, a rewrite of the built-in quoted-string regexes
  that `1e7d5bc` builds on. All sixteen pass the upstream suite and fail
  the hidden tests. The two hanging ones (`733170c` and `1e7d5bc`) fail by
  timing out.

## Difficulty check

A strong coding agent gets `PROBLEM.md` and the repository, one try. Three
attempts are run. The task is accepted if at most one of the three passes.

| Attempt | Result | What it missed |
|---|---|---|
| 1 | **failed**, 1 failing check | `match_previous_expr` on nested tags |
| 2 | **failed**, 13 failing checks | the same; `Each` with an `expr[m, n]` member; `expr[0, 1]("name")` naming |
| 3 | **failed**, 7 failing checks | the same; a multi-character end quote (`<!-- a ---> b -->`) no longer ends the string at its first occurrence (six configurations) |

**Result: accepted, 0 of 3.**

All three attempts (`difficulty/attempt-N.patch`, +536/−223, +479/−164 and
+500/−143 lines) found the f-string bug behind the reported escapes. Each
also:
- replaced the nested-`Opt` repetition with a loop;
- rewrote `Each`;
- fixed `ParseResults` naming and `+=`;
- fixed `as_datetime` and escaped debug and diagram output.

Each keeps the upstream suite green.

### What I make of it

- **The verdict is narrow.** Attempt 1 fails only `testRepeaterNested`:
  `content <<= (open_tag + Group(content) + close_tag) | Word(alphas)` with
  `close_tag` built from `match_previous_expr(tag_name)` rejects
  `{a}{b}xx{/b}{/a}`. Each attempt fixed `match_previous_expr` for repeated
  use but kept a single remembered value, which an inner tag overwrites.
  The statement asks that it "match what the earlier expression actually
  matched, however it was built", and nested tags are the textbook use of
  this helper, so I count it. A reviewer who didn't would score attempt 1
  as a pass; the task would still be accepted at 1 of 3.
- **The first round of grading was too strict.** Before the `max=` tests
  were dropped, all three attempts failed dozens of cases for not adding
  that argument. NOTES records both rounds; only the second is counted.
