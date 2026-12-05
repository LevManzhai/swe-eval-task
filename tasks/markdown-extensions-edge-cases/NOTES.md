# Notes

## Where the bugs come from

- Repo: https://github.com/Python-Markdown/markdown
- Base commit: `3d2c99c929823dd87b2862f5320a7ac129e8fc9b` (30 November 2026, 3.11.4 plus three fixes)

| Commit | Date | What it fixed |
|---|---|---|
| `3d2c99c` | 2026-11-30 | Fix cubic processing time in the legacy_attrs extension |
| `6c359af` | 2026-11-28 | Fix boolean fenced code attributes without codehilite |
| `b818f41` | 2026-11-26 | Do not recognize footnote definitions within a footnote |
| `6eb4e3e` | 2026-11-25 | Fix quadratic time for unclosed brackets in link text |
| `4533285` | 2026-11-22 | Avoid quadratic time for duplicate footnote references |
| `8d20c3b` | 2026-11-20 | Limit abbreviation definitions to one line |
| `5609061` | 2026-11-19 | Avoid rescanning delimiter stacks for the rule of 3 |
| `2c96e36` | 2026-11-17 | Fix toc crash on a heading with a valueless data-toc-label |
| `dc26ab5` | 2026-11-15 | Fix toc crash on a heading with a valueless id attribute |
| `a4d4428` | 2026-11-12 | Fix quadratic processing time in the tables extension for long blocks |
| `f368c7d` | 2026-11-10 | Avoid rescanning long blocks for hash headers and admonitions |
| `7d0d95a` | 2026-11-10 | Stop list nesting short of the recursion limit |
| `26e43de` | 2026-11-10 | Stop definition list nesting short of the recursion limit |
| `86d1e46` | 2026-11-09 | Fix quadratic processing time in fenced_code preprocessor |
| `6f69248` | 2026-11-09 | Fix dropped text in emphasis handling |
| `a198bb3` | 2026-11-05 | Apply the CommonMark rule of 3 which we missed |
| `0bfd8c3` | 2026-10-29 | Fix quadratic-time parsing of consecutive reference definitions |
| `3f2c551` | 2026-10-27 | Avoid rescanning for a comment close after unclosed comments |
| `8bfb9aa` | 2026-10-27 | Ignore empty abbreviation definitions in element tails |
| `527b81e` | 2026-10-27 | Recognize additional URL schemes in automatic links |
| `b97b56c` | 2026-10-26 | attr_list: preserve valueless attributes as provided |
| `e76f0b7` | 2026-10-26 | Fix quadratic-time id generation in toc extension |
| `0f0a860` | 2026-10-22 | Fix quadratic-time backtracking in hash header regex |
| `5e335ef` | 2026-10-21 | Fix TOC labels for quoted HTML angle brackets |
| `b29a5b6` | 2026-10-21 | Fix quadratic-time backtracking in attr_list attribute regex |
| `59f6dbc` | 2026-10-21 | Fix uneven backtick handling |
| `3d70cfc` | 2026-10-21 | Escape language name in codehilite non-Pygments output |
| `a27428b` | 2026-10-18 | Sanitize attribute names in fenced_code and legacy_attrs |

All 28 reverse cleanly at the base commit (source under `markdown/`), newest
first. The reference patch is +517 / −152 lines in fifteen files.

Other changes in the starting state:

- **Changelog.** The changelog had already been regrouped into releases, so
  its entries were pruned by hand. Every "Fixed" bullet of 3.11.3 and
  3.11.4 is removed, along with the then-empty release headings, and so is
  the sanitising bullet of 3.11.2. That also removes a few bullets for fixes
  that are not reverted (e.g. `reset()` releasing the tree), which does no
  harm.
- **Tests.** Tests the fixes added are removed, and tests they changed are
  put back. Two tests are adjusted further so the reference passes the
  visible suite:
  - the legacy `attr_list` data files are restored to the base commit;
  - `test_advanced_nesting`, which pins the old emphasis output, is
    removed.
- **Result.** The upstream suite (`python -m unittest discover tests`, as
  the project runs it) passes on both the starting state and the reference:
  1,127 tests, 110 skipped.
- **Repository files.** `INSTALL.md` and `CODE_OF_CONDUCT.md` are removed
  with the other root markdown files except the README and `LICENSE.md`. The
  repository has no agent instruction files.

## The hidden tests

`verifier/run_hidden.sh` copies the files in `verifier/hidden/` into the
matching directories of `tests/` and runs the ids in
`verifier/hidden_tests.txt` through `verifier/run_hidden.py`. That runner
is unittest with a 3.5-second limit per test; the reference's slowest
hidden test takes about 0.9 seconds. pytest can't collect this suite (a
test class with an `__init__`), so unittest is used, as upstream does.

- **Upstream's tests.** Upstream's test files at the base commit, for every
  file the fixes touched, are included. The ids run are:
  - every test the starting state fails;
  - seven performance tests the starting state passes, slowly, taking 13 to
    74 seconds.
- **`test_syntax/hidden_test_task_extra.py`, written for this task:**
  - Upstream's performance tests for tables, admonitions, setext headers,
    a long run of `#`, duplicate footnote references and unclosed
    attribute lists, at 4 to 16 times the input size and with a 4-second
    limit. At upstream's sizes the slow code finishes in under a second,
    while at these sizes it needs 5 to 90 seconds.
  - Upstream's codehilite language-escaping check. Upstream's class skips
    it unless one exact Pygments version is installed, and with Pygments
    installed the class's other expected outputs don't match this
    environment's Pygments build. The check itself doesn't use Pygments.

68 tests in all; the reference passes them in about 5 seconds and the
starting state fails most of them, taking over two minutes.

Fairness review after grading. Every attempt was re-graded after the
change.

- Three tests are dropped. They pin internal representations that the
  statement doesn't ask for: `get_attrs_and_remainder` returning `None`
  for valueless attributes, the serializer rendering an element attribute
  set to `None`, and a new `counters` argument of `toc.unique`. The
  behaviour around them is still tested through rendered HTML.

## Checking the checker

`run.sh` runs 56 checks on the starting state, the reference, one
alternative and 25 wrong solutions. Each is checked against the upstream
suite and the hidden tests. The run was repeated while three attempts
were running on the same machine, and the time limits held.

- `verifier/alt_fixes/01-alternative-spellings.patch` writes the attribute
  name sanitising and the footnote resume lookup differently.
- `verifier/wrong_fixes/NN-without-<commit>.patch` is the reference without
  one fix. Most are made by reversing that commit. Four are written by hand
  because later commits rewrote their lines: `4533285`, `e76f0b7`,
  `a27428b` and `b97b56c`. All 25 pass the upstream suite and fail between
  1 and 14 hidden checks.
- Three fixes have no wrong solution, though they stay in the reference:
  - The two emphasis fixes, `6f69248` and `a198bb3`, are entangled with a
    later rewrite of the same code. Their tests are still part of the
    hidden set.
  - `86d1e46` (fenced code) only costs seconds on multi-megabyte input,
    too unreliable to time.

## Difficulty check

A strong coding agent gets `PROBLEM.md` and the repository, one try. Three
attempts are run. The task is accepted if at most one of the three passes.
All three were cut off by an API rate limit partway through and resumed
later with their work intact.

| Attempt | Result | What it missed |
|---|---|---|
| 1 | **failed**, 46 failing checks | attributes without a value (attr_list, fenced code, toc); the rule of 3; footnotes inside footnotes; definitions before a setext underline; TOC labels with quoted `>`; list nesting limit; long run of `#` |
| 2 | **failed**, 57 failing checks | the same, plus automatic links with other URL schemes and two abbreviation cases |
| 3 | **failed**, 58 failing checks | the same as 2, plus legacy attribute sanitising and many unclosed `{@` (time limit) |

**Result: accepted, 0 of 3.**

All three attempts (`difficulty/attempt-N.patch`, +1,406/−373,
+1,201/−346 and +804/−255 lines) fixed the reported case: `'[' * 20000`
went from 72 seconds to about 0.1 seconds. Each:
- made most inline and block processing linear, timing 100 or more
  adversarial inputs with its own scripts;
- removed the recursion crashes;
- sanitised attribute names and escaped the codehilite language.

Each keeps the upstream suite green.

### What I make of it

- The shared misses are the less obvious rules. Each corresponds to a line
  of the statement:
  - a valueless attribute should be written as the author gave it
    (point 3);
  - CommonMark's rule of 3 (point 4);
  - a footnote definition is not footnote syntax inside another footnote
    (point 5);
  - a long run of a repeated character must stay linear (point 1).
- The failing checks come from many different fixes, so no single
  disputed test decides the result.
