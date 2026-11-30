# Notes

## Where the bugs come from

- Repo: https://github.com/python-babel/babel
- Base commit: `dbba351b386a33dc7e5640904c8cb03c3405cb3b` (29 November 2026, a few commits after 2.19.0)

| Commit | Date | What it fixed |
|---|---|---|
| `fcead2c` | 2026-11-25 | Fix compact decimal plural selection after rounding (#1430) |
| `06f227c` | 2026-11-24 | Fix comparisons between messages and other types (#1483) |
| `c3494bf` | 2026-11-10 | Catalog: Ignore the `charset=CHARSET` placeholder |
| `93846a2` | 2026-11-09 | Respect source encoding in JavaScript template extraction (#1443) |
| `b33ab76` | 2026-11-05 | Preserve nonconsecutive repeated comment lines (#1348) |
| `63c168e` | 2026-11-04 | Don't crash on blank PO-Revision-Date / POT-Creation-Date headers (#1293) |
| `344a3b4` | 2026-11-04 | Fix parse_date and parse_time to raise ParseError instead of ValueError (#1282) |
| `01a520a` | 2026-11-04 | Fix Catalog.is_identical for context-specific messages (#1428) |
| `4bda131` | 2026-11-04 | dates: return a location without a region when the locale has no name for it (#1405) |
| `d02d6a8` | 2026-11-04 | Truncate fractional seconds per UTS 35 (#1292) |
| `add1bc0` | 2026-11-02 | Normalize negative inputs in generated JavaScript plural rules (#1414) |
| `ecf1da8` | 2026-10-30 | Resolve deprecated short unit identifiers through their replacements (#1408) |
| `4a63ba5` | 2026-10-30 | parse_time: handle 12 AM and 12 PM correctly on the 12-hour clock (#1366) |
| `61ece80` | 2026-10-30 | preserve fuzzy format_skeleton skeleton name in KeyError (#1275) |
| `419a228` | 2026-10-30 | Select the compact pattern from the rounded value (#1301) |
| `7b00bf9` | 2026-10-30 | Skip byte strings in extract_python instead of crashing (#1259) |
| `1208865` | 2026-10-30 | Fix JS extractor line numbers being off on CRLF files (#1288) |
| `e01a236` | 2026-10-30 | Consider square brackets when building call_stack (#1336) |
| `0d2b263` | 2026-10-30 | Decode JavaScript vertical-tab escapes during message extraction (#1409) |
| `9a3ef47` | 2026-10-26 | Preserve fractional timedelta seconds until formatting (#1401) |
| `d8ea801` | 2026-10-26 | Fix JavaScript Unicode code point escape extraction (#1394) |

All 21 reverse cleanly at the base commit (source under `babel/`), newest
first. The reference patch is +128 / −66 lines in seven files.

Left out:

- Two bug fixes from the same weeks (`378e85e` C escapes in PO files and
  `1fcf0d1` canonical zone IDs), which conflict with later commits.
- Three commits the changelog lists as features: two-digit years in
  `parse_date`, the `nplurals=1` checker and star arguments in format
  strings.

Other changes in the starting state:

- **Docs.** The 15 changelog bullets for the reverted fixes are removed from
  `CHANGES.rst`, and so is the one line of `docs/dates.rst` that `d02d6a8`
  changed ("truncates" back to "rounds").
- **Tests.** Tests the fixes added are removed, and tests they changed are
  put back where that applies. Assertions that pin the old output are
  removed or loosened, so that both the
  starting state and the reference pass the visible suite: two fractional
  seconds, two compact `it`/`fr` values, and the exact JavaScript plural
  strings. Also removed: `test_js_unicode_codepoints.py` and two `\v`
  assertions, whose fix commits' test changes don't revert cleanly.
- **Result.** The upstream suite passes on both the starting state and the
  reference: 7,997 passed.

### The CLDR data

Babel's locale data (`babel/global.dat` and `babel/locale-data/*.dat`) is
generated from the CLDR release by `scripts/import_cldr.py` and is not in
git. unicode.org isn't reachable from the machine I build on. So the
Dockerfile downloads the Babel 2.19.0 wheel from PyPI, pinned by SHA-256,
and copies only its `.dat` files into the repository. The wheel's Python
code is discarded, because it contains most of these fixes.

The `v2.19.0` tag is commit `351b145`. Neither the CLDR version nor
`scripts/import_cldr.py` has changed between that tag and the base commit,
so the data is what `make import-cldr` would produce at the base commit.

## The hidden tests

`verifier/hidden/` holds upstream's test files at the base commit, for every
file the fixes touched, in the same subdirectories. `verifier/run_hidden.sh`
copies them into `tests/` and runs the 31 test functions in
`verifier/hidden_tests.txt`, which are the ones the starting state fails. The
reference passes all 155 cases. A few tests are parametrized from values
computed at collection time (lists of locales or units), so an attempt's
patch can change the case count: 171 for attempts 2 and 3.

Loosened before grading: the two out-of-range parse tests checked the
message text ("does not represent a valid date"). They now check only that
the exception is `ParseError` and is caused by a `ValueError`.

Fairness review after grading. Every attempt was re-graded after each change.

- **JavaScript plural output.** `test_to_javascript` and
  `test_plural_within_rules` compared the generated JavaScript as an exact
  string. Attempts wrote equivalent code, `Math.abs(parseFloat(n))` and a
  version that also computes the CLDR operands. There is no JavaScript engine
  in the image to compare them by behaviour, so both tests are dropped. So is
  the wrong solution for `add1bc0`, which they were the only check for.
  `add1bc0` stays in the reference, untested.
- **Time zone location without a region name.** For a locale without a name
  for the "unknown region", upstream returns the city alone ("St. John’s").
  One attempt returned "CA (St. John’s)", the region code and city. That is
  a reasonable reading of CLDR's fallback, so both are accepted. Attempts
  that still raise `KeyError` still fail.

## Checking the checker

`run.sh` runs 46 checks on the starting state, the reference, one alternative and
twenty wrong solutions against the upstream suite and the hidden tests.

- `verifier/alt_fixes/01-alternative-spellings.patch` writes the 12-hour
  conversion and the byte-literal check differently.
- `verifier/wrong_fixes/NN-without-<commit>.patch` is the reference without
  one fix: reversing that commit, or for `419a228` removing the
  carry-to-next-magnitude block by hand. All twenty pass the upstream suite
  and fail between 1 and 23 hidden cases.

## Difficulty check

A strong coding agent gets `PROBLEM.md` and the repository, one try. Three
attempts are run. The task is accepted if at most one of the three passes. All
three were cut off by an API rate limit partway through and resumed later with
their work intact.

| Attempt | Result | What it missed |
|---|---|---|
| 1 | **failed**, 121 / 155 | timedelta fractions; region-less zone location (`KeyError`); French compact plural; deprecated unit IDs; blank date headers; repeated comments; subscripts taken as calls; latin-1 JS templates |
| 2 | **failed**, 151 / 171 | region-less zone location (`KeyError`); French compact plural; blank date headers; repeated comments (read and wrap); CRLF line comments in JS; latin-1 JS templates |
| 3 | **failed**, 141 / 171 | timedelta fractions; French compact plural; blank date headers; repeated comments (read); subscripts taken as calls |

**Result: accepted, 0 of 3.**

All three attempts (`difficulty/attempt-N.patch`, +1,091/−277, +1,390/−272
and +1,491/−385 lines) fixed the reported compact-number bug. Each also
rewrote `parse_date`/`parse_time` to read the pattern, and checked
format-then-parse round trips over every locale with its own scripts.
Between them they fixed many more things than upstream did. Each keeps the
upstream suite green.

Shared misses:

- **Compact plurals in French.** `format_compact_decimal(1000000,
  locale='fr', format_type='long')` gives "1 millions". The plural is
  chosen for something other than the displayed 1: CLDR's French rule
  `one: i = 0,1` gives "1 million".
- **Repeated comment lines.** A comment line that repeats a non-adjacent
  earlier one (`KEY:` / `first` / `KEY:` / `second`) is merged away when the
  message is built or read, so the catalog doesn't keep its content.
- **Blank date headers.** A blank `POT-Creation-Date:` leaves an empty
  string in `creation_date` instead of keeping the default date.

### What I make of it

- The deciding failures are concrete: a `KeyError` crash, wrong CLDR plural
  selection, lost comment lines, wrong line numbers and wrong rounding. None
  depends on message wording or exact formatting choices.
- The two checks dropped after grading were format comparisons the
  statement doesn't fix, not behaviour.
