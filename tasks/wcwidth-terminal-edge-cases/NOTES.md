# Notes

## Where the bugs come from

- Repo: https://github.com/jquast/wcwidth
- Base commit: `9991855736721e0bf722c76ca843bc32e63c5561` (21 November 2026, 0.9.5 unreleased)

| Commit | Date | What it fixed |
|---|---|---|
| `6fd6039` | 2026-11-10 | fix control character processing after an errant OSC 8 close (#319) |
| `45c4002` | 2026-11-09 | Preserve cell styles when clipping overtyped text (#315) |
| `c290e10` | 2026-11-10 | Preserve Prepend graphemes in backward boundary scans (#320) |
| `cd6b5fb` | 2026-11-09 | Preserve terminal styles when dropping whitespace-only wrapped lines (#316) |
| `346fd33` | 2026-10-12 | Reject trailing content in hyperlink parameters (#296) |
| `f22d465` | 2026-10-23 | Bugfix flag emojis after control characters (#301) |
| `f1793ab` | 2026-10-04 | wrap() should omit an empty line as output (#292) |
| `36d0c36` | 2026-10-02 | bugfix clip() w/tabsize=0 (#288) |
| `d87b6a3` | 2026-09-20 | Measure hyphen break positions by display width (#262) |
| `b088450` | 2026-09-17 | bugfix clip() painter's algo and charset designator (#259) |
| `1e6b48d` | 2026-09-14 | restore ITU T.416 colon-format colors with colon separators (#243) |
| `79287df` | 2026-07-26 | Fix hang wrapping OSC-8 hyperlinks with wide graphemes (#232) |
| `4c91403` | 2026-06-29 | IndexError when 'n' exceeds length (#228) |

These are the Python parts of the fixes (`wcwidth/`, without version bumps).
They reverse cleanly at the base commit, newest first. The reference patch is
+220 / −96 lines in seven files.

Left out:

- Five more fixes from the same months (#299, #284, #252, #235, #225) don't
  reverse cleanly over later refactors.
- `c0dc90b` (VS15 applied twice to one character) was reverted at first and
  then put back before any attempt ran. The repository's own documentation
  ("Unlikely Sequences" in `README.rst` and `docs/intro.rst`) calls widths of
  such sequences undefined behaviour and lists this exact case. Requiring it
  would contradict the documentation the solver reads.

Other changes in the starting state:

- **The C side.** wcwidth ships an optional C extension
  (`wcwidth/_wcwidth_c.c`) that wraps `libwcwidth/`, a C11 port of the
  library. The port already contains several of these fixes, and its
  versions don't revert cleanly. So the Dockerfile removes the extension,
  `libwcwidth/`, its docs pages and the `ucs-detect` submodule. It installs
  the package with `WCWIDTH_NO_EXTENSION=1`, and the tests run with
  `WCWIDTH_PYTHON=1`, the suite's own switch for the pure-Python mode. The
  statement says the extension was removed.
- **The changelog.** 14 bullets for the reverted fixes are removed from
  `docs/history.rst`, plus the two release sections that became empty.
- **The tests.** Test changes are reverted where they apply. Eleven test
  functions that still fail on the starting state are removed, including the
  two that check libwcwidth (CMake source-list parity, libwcwidth version).
  The suite then passes on both the starting state and the reference: 1,706
  passed, 54 skipped.
- **The test environment.** `pytest-timeout` is added to the image, because
  two of the bugs make `wrap()` or `clip()` loop forever.

## The hidden tests

`verifier/hidden/` holds upstream's test files at the base commit, for the
ten test files the fixes touched. `verifier/run_hidden.sh` copies them into
the repository's `tests/` directory and runs the 23 test functions listed in
`verifier/hidden_tests.txt` (235 cases), with 60 seconds per test.

Two checks compare `clip()`'s internal paths with each other
(`test_clip_paths_agree_*`). The statement says so.

Fairness review after grading. Every attempt was re-graded after the
changes.

- `38:2::R:G:B`. An empty colour-space element means the same as `0` in ITU
  T.416. All three attempts kept it empty, while upstream writes `0`. Both
  spellings are now accepted.
- A redundant OSC 8 close that falls past the clip window: dropping it and
  keeping it are both accepted.
- Dropped: the `ESC ( LF` case of `test_width_escape_sequences`. LF is not a
  valid final byte for a charset designation (ECMA-35), so treating it as
  one is contested. Also dropped: `test_strip_sequences_osc66_no_splice` and
  `test_clip_zero_width_text_sizing_survives_following_cell`, which are
  about a bare `ESC` and a malformed OSC 66. Both fall under the documented
  "unlikely sequences" stance.
- Kept: the `wrap()` whitespace checks. The standard library gives the same
  lines; for example, `textwrap.wrap(' a-b', 2, initial_indent='>')` gives
  `['>a', '-b']`, and `textwrap.wrap('  hello', 1)` gives no empty line.

## Checking the checker

`run.sh` runs 32 checks on the starting state, the reference, one
alternative and thirteen wrong solutions. Each is checked against the
upstream suite and the hidden tests.

- `verifier/alt_fixes/01-alternative-spellings.patch` writes the `n` cap,
  the full-match hyperlink parse and the colon-colour join differently.
- `verifier/wrong_fixes/NN-without-<commit>.patch` is the reference without
  one fix. Nine are made by reversing that commit. Four are written by hand
  (`36d0c36`, `b088450`, `1e6b48d`, `79287df`), because later commits rewrote
  their lines. The `b088450` one reverts the charset rule and the tab fill;
  the `79287df` one keeps the older width-0 fallback but not the
  leading-sequence case. All thirteen pass the upstream suite and fail
  between 1 and 60 hidden cases.

## Difficulty check

A strong coding agent gets `PROBLEM.md` and the repository, one try. Three
attempts are run. The task is accepted if at most one of the three passes.

| Attempt | Result | What it missed |
|---|---|---|
| 1 | **failed**, 195 / 235 | `wrap()`: colour lost and empty first line when leading whitespace is dropped; `clip()`: `\r` after a redundant close, `tabsize=0`; one hybrid SGR colour |
| 2 | **failed**, 188 / 235 | the same, plus tab width after a redundant close, tab fill in the painter and one path-parity case |
| 3 | **failed**, 136 / 235 | `clip()` overtyping: `'abc\bX'` keeps `c`, cursor moves past the window ignored; the `wrap()` colour cases; two hyperlink word-boundary cases; one Prepend + DEL case |

**Result: accepted, 0 of 3.**

All three attempts (`difficulty/attempt-N.patch`, +409/−154, +340/−193 and
+364/−145 lines) fixed the reported freeze and did serious work on all five
points:
- each wrote a small terminal model or a differential fuzzer, and checked
  forward against backward grapheme scans over 200k random strings;
- they fixed the SOS, ASCII-digit and colon-colour parsing;
- they made `wcswidth` accept a large `n`.

Each keeps the upstream suite green (1,709 passed). They also found real
problems upstream hasn't fixed, such as non-ASCII digits in CSI parameters
and the underline colour `58`; the hidden tests don't check those.

All three miss `cd6b5fb`. When `wrap()` drops leading whitespace that
carries a colour, the colour goes with it, or an empty styled line is
emitted. Attempts 1 and 2 also give an empty first line for `'  hello'` at
width 1, where `textwrap.wrap()` gives none. All three also break the
xterm/kitty hybrid colour `38;5;196;38:5;46`, turning the final 46 into a
background colour. The starting state already handles this case correctly,
so this is a regression the attempts introduced while reworking colour
parsing.

### What I make of it

- The deciding failures are concrete and checkable against the stated
  references: `textwrap.wrap()` for the empty line, and what a terminal
  shows for the overtyping and carriage-return cases. None depends on a
  wording choice.
- Two of the three attempts said they skipped some problems because
  existing tests pin the current behaviour (GB9c, unterminated `ESC [`). The
  hidden tests agree with those tests, so that cost them nothing.
