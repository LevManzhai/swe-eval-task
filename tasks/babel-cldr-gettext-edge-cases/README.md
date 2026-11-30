# Babel: locale formatting, parsing and translation catalogs wrong at the edges

> **Status: accepted.** Three of three one-shot attempts failed (121 of 155,
> 151 of 171 and 141 of 171 hidden test cases). All three keep merging
> repeated comment lines, misread blank PO date headers and pick the wrong
> French compact plural. `run.sh` passes all 46 of its checks. Details at the end of
> [`NOTES.md`](NOTES.md).

[Babel](https://github.com/python-babel/babel) is the internationalisation
library behind Flask-Babel, Sphinx and Odoo: CLDR-based number, date and unit
formatting, plural rules, and gettext catalogs and message extraction. In
autumn 2026 upstream fixed a long run of edge cases for the 2.19.0 release.
I took Babel as of 29 November 2026 and reverted 21 of them:

| Area | Trigger | What goes wrong |
|---|---|---|
| numbers | `format_compact_decimal(999999)` | `1000K` instead of `1M` |
| numbers | `format_compact_decimal(1000000, locale='fr', format_type='long')` | plural chosen before rounding |
| dates | `SSS` on `.999999` | rounded up instead of truncated (UTS #35) |
| dates | `parse_time('12:30 AM', 'h:mm a')` | 12:30 instead of 00:30 |
| dates | `parse_date('2005-02-30')` | a bare `ValueError` instead of `ParseError` |
| dates | `format_timedelta` of 1.5 s | the fraction dropped before rounding |
| dates | a locale without a region name | `KeyError` from `get_timezone_location` |
| dates | fuzzy `format_skeleton` miss | `KeyError: None` |
| units | deprecated unit IDs | not resolved |
| plural | negative numbers in `to_javascript` | differ from the Python rule |
| catalogs | blank `POT-Creation-Date`, `charset=CHARSET` | crash or misread |
| catalogs | repeated, non-consecutive comment lines | merged into one |
| catalogs | `Message` compared with other types, `is_identical` with contexts | `TypeError`, wrong answer |
| extraction | JS `\v`, `\u{...}`, CRLF files, latin-1 templates | wrong text or line numbers |
| extraction | Python `b'...'`, `_()` inside `[...]` | crash, missed calls |

The problem statement shows **only the first row** and a six-point
contract.

## Why this one

Same recipe as the other tasks in this repository. The rules come from
Unicode UTS #35 and CLDR, GNU gettext's PO format, and the JavaScript and
Python string grammars. The hidden tests are upstream's own tests for these
fixes.

## Layout

| Path | What it is |
|---|---|
| `task/PROBLEM.md` | what the solver sees |
| `environment/Dockerfile` | Babel at commit `dbba351`, plus `starting_state.patch`; CLDR data from the 2.19.0 wheel; git history removed |
| `solution/reference.patch` | the upstream fixes, source only |
| `verifier/hidden/`, `verifier/hidden_tests.txt`, `verifier/run_hidden.sh` | the hidden tests: upstream's test files at the base commit, run by id inside `tests/` |
| `verifier/alt_fixes/` | a correct solution written differently; must pass |
| `verifier/wrong_fixes/` | twenty "all but one" solutions; must fail |
| `difficulty/` | the patches the one-shot attempts produced |
| `run.sh` | builds the image and checks all of the above |

## Running it

```bash
./run.sh
```

You need Docker. Babel is BSD-licensed; the Dockerfile clones it from GitHub
and downloads the pinned Babel 2.19.0 wheel from PyPI for its CLDR data.
