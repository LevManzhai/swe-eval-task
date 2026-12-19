# Notes

## Where the bugs come from

- Repo: https://github.com/facelessuser/pymdown-extensions
- Base commit: `b6792117eaf57c41150cf87debec4ac66a310b39` (18 December 2026, after 14.0)
- Starting source:
  - `pymdownx/b64.py`, `pathconverter.py` and `striphtml.py` as of tag `12.3`
    (14 October 2026);
  - `pymdownx/util.py` at the base commit, with the pieces those fixes added
    taken out (the shared `HTML_ATTR`/`RE_HTML_ATTR` attribute patterns,
    `HTML_WS` and `RE_WIN_FILE_BACKSLASH`), and `parse_url` put back to its
    12.3 version. The other helpers that later code uses stay, so the rest of
    the package keeps working (Highlight uses `unescape_attribute`).

The fixes come from 13.0, 13.1.1, 14.0 and the unreleased section of the
changelog (about 25 entries). They overlap heavily: the last one,
`b6792117`, moves all three extensions onto one shared attribute reader. So
the reference patch is the whole difference in the four files.

Other changes in the starting state:

- **Tests.** The visible tests are upstream's at the base commit, minus every
  test function that fails on the starting source (48 functions in
  `test_b64.py`, `test_pathconverter.py`, `test_striphmtl.py` and
  `test_targeted.py`, counting those whose only failures are subtests).
  1074 tests pass on both the starting source and the reference.
- **Removed files.** `SECURITY.md`, the changelog and the root dot-directories.
  Git history is dropped and re-initialized with a single commit.

## Hidden tests

`verifier/hidden/` holds upstream's `test_b64.py`, `test_pathconverter.py`,
`test_striphmtl.py` (as `hidden_test_striphtml.py`) and `test_targeted.py`,
renamed to `hidden_*`. `hidden_tests.txt` lists the 48 test functions that
fail on the starting source. None of them check internals; they go through
Markdown or the postprocessors.

Relaxed during the fairness review (output format only, not behaviour):

- B64: the converted `src` no longer has to be preceded by a space
  (`'src="data:...'` instead of `' src="data:...'`), and in `test_uppercase_tags`
  the attribute name's case is not checked.
- StripHTML, `test_attribute_separators`: `<img src="a.png">` is accepted as
  well as `<img src="a.png" >`.
- StripHTML, `test_stripped_attribute_keeps_others_apart`: any output a
  browser reads as the same separate attributes is accepted
  (`<a title="t"href="#">`, and `<a x/=z>` and similar). `<a x\n=z>`, which a
  browser reads as `x="z"`, still fails.

## Checks

- `verifier/alt_fixes/01-html-whitespace-built-differently.patch` is the
  reference with `HTML_WS` built from parts.
- `verifier/wrong_fixes/NN-*.patch` is the base-commit source of the four
  files with one upstream fix reverted (`git revert -X theirs`). The reverts
  of `37971073`, `4636d8fc`, `7b4c3f6a`, `9b8c3071`, `cceda48a`, `006f1eaf`,
  `122fe3ce`, `104a0181` and `9d879fa8` broke the visible suite, so they
  were dropped. The seven kept:

  | Patch | Commit |
  |---|---|
  | 01 shared raw HTML reading in B64/PathConverter | `b6792117` |
  | 02 directory slash | `e05be372` |
  | 03 StripHTML reads attributes like a browser | `447ef771` |
  | 04 `parse_url` with an invalid port | `408ae662` |
  | 05 scheme-only URLs | `c3605aea` |
  | 06 B64 scanning | `b6c31c81` |
  | 07 unquoted attribute skipping a tag | `30452910` |

  All seven pass the visible suite and fail the hidden tests.

## Difficulty check

Three one-shot attempts, each in a fresh copy of the starting repository with
only `PROBLEM.md`, run offline. All three wrote a shared HTML tokenizer in
`util.py` (750 to 940 added lines) and added tests. The patches are in
`difficulty/`.

**Statement fixes after the attempts.** The statement the attempts saw had
two mistakes, both corrected in `PROBLEM.md`:

- It said an unclosed comment, `script` or `style` stops all three extensions
  from changing what follows. That holds for PathConverter and B64, but
  StripHTML keeps processing what follows, as the visible tests show. Attempt
  2 changed two visible StripHTML tests to match the statement. Attempts 1
  and 3 kept the tests.
- It said `?a=1&region=us&copy=2` is "not changed", while upstream writes
  `&amp;` in converted URLs. The statement now says converted values are
  HTML-escaped. For grading the attempts, the unescaped form was accepted too.
  Each attempt was graded with both expectations, and a test counted as
  failing only when it failed under both.

First grading, on 48 functions, before the review:

| Attempt | Failing |
|---|---|
| 1 | 5: `ambiguous_ampersand` (3), `browser_attributes` (`&b=2`), `stripped_attribute_keeps_others_apart` |
| 2 | 9: `ambiguous_ampersand` (3), `browser_attributes` (B64 separators, `&b=2`), `uppercase_tags`, `attribute_separators`, `stripped_attribute_keeps_others_apart` |
| 3 | 5: the same as attempt 1 |

After the review:

| Attempt | Failing | Result |
|---|---|---|
| 1 | 0 | pass |
| 2 | 1 (`stripped_attribute_keeps_others_apart`) | fail |
| 3 | 1 (`stripped_attribute_keeps_others_apart`) | fail |

**1 of 3 pass.** Attempts 2 and 3 remove `onclick` from
`<a x onclick="y"\n=z>` and leave `<a x\n=z>`. After an attribute name, the
tokenizer skips white space and reads `=` as the start of a value, so a
browser sees `x="z"`. The statement names this case: "Removing an attribute
never joins the attributes around it into one." Attempt 1 writes `<a x/=z>`,
which keeps them apart. The margin is one test, but the failure is a real
sanitizer bug.
