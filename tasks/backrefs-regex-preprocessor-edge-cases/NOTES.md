# Notes

## Where the bugs come from

- Repo: https://github.com/facelessuser/backrefs
- Base commit: `d365131d62de0cec650d9bf340a8011cbfe7b662` (16 December 2026, after 8.3.2)
- Starting source: `backrefs/` and `tools/unipropgen.py` as of tag `8.2`
  (2 November 2026). `__meta__.py` keeps the base commit's version. The docs
  are put back to 8.2 too.

The fixes from 8.2.1 to the unreleased section of the changelog rewrite the
same character-set code in `_bre_parse.py` several times. So the starting
source is the whole package as of 8.2, and the reference patch is the whole
difference to the base commit (seven files, including the table generator).

The Unicode property tables are generated, not committed. The Dockerfile
generates them once, and `run_hidden.sh` and the upstream-suite command in
`run.sh` regenerate them from the solver's `tools/unipropgen.py` before
running tests. The statement tells the solver this, with the command.

Other changes in the starting state:

- **Tests.** The visible tests are upstream's at the base commit, minus every
  test function that fails on the starting source (31 functions in five
  files). 601 tests pass on both the starting source and the reference.
- **Removed files.** `SECURITY.md`, the changelog and the root dot-directories,
  which describe the reverted fixes. Git history is dropped and re-initialized
  with a single commit.

## Hidden tests

`verifier/hidden/` holds upstream's `test_bre.py`, `test_bregex.py`,
`test_binary.py`, `test_block.py` and `test_generalcategory.py` at the base
commit, renamed to `hidden_*`. `hidden_tests.txt` lists the 42 ids that fail
on the starting source, minus three left out because they check internals:

- `test_negated_property_set_ignorecase_scope` compares the generated
  pattern text;
- `test_posix_not_normalized` compares the pattern text passed to Regex;
- `test_char_set_end` calls the private `_SearchParser.char_groups` and
  compares it with `regex._regex_core`. It was dropped during the fairness
  review (below). `test_char_set_end_symptoms` checks the same behaviour
  through the public API and stays.

Three assertions in `hidden_test_bre.py` were relaxed during the fairness
review:

- `test_binary_property_false_value`: the first assertion
  (`[\p{Lowercase=No}x]` with `IGNORECASE` matching `a`) is removed. It
  depends on treating `=No` as a positive set rather than a negation, which
  the statement does not say. The rest of the test, `\P{Alpha=No}` and
  friends, stays.
- `test_negated_property_set_quantifiers`: the checks on the error position
  and message for `[\7-\0]` and `[\0\400]` are removed. The test still
  requires `re.error`.
- `test_byte_string_named_char_ranges`: the message match for reversed ranges
  is now case-insensitive (`(?i)bad character range`).

## Checks

- `verifier/alt_fixes/01-no-block-tail-written-differently.patch` is the
  reference with the `No_Block` tail condition written the other way round.
- `verifier/wrong_fixes/NN-*.patch` is the base-commit source with one
  upstream fix reverted (`git revert -X theirs`). `af03730` and `391a963`
  broke the visible suite, and `c3c5024` and `7f8a211` failed no hidden test,
  so they were dropped. The eleven kept:

  | Patch | Commit |
  |---|---|
  | 01 non-ASCII group names | `d365131` |
  | 02 `L&` | `0146a46` |
  | 03 named sequences in `\N{...}` | `e333363` |
  | 04 inverse POSIX compatibility | `1b89fa2` |
  | 05 negated set quantifiers | `fe5aea2` |
  | 06 null escape at the end of a template | `9a02917` |
  | 07 negated properties with `IGNORECASE` | `a76dc31` |
  | 08 `No_Block` inverse (generator) | `aa31777` |
  | 09 `bregex` set end | `d078419` |
  | 10 `bregex` foreign compiled template | `313c812` |
  | 11 `bre` foreign compiled template | `9b430cb` |

  All eleven pass the visible suite and fail the hidden tests.

## Difficulty check

Three one-shot attempts, each in a fresh copy of the starting repository with
only `PROBLEM.md`, run offline. Each rewrote the `bre` character-set parser
and the `bregex` set scanner (680 to 780 added lines) and added its own tests.
The patches are in `difficulty/`.

First grading, on 43 ids:

| Attempt | Failing | Which |
|---|---|---|
| 1 | 3 | `test_binary_property_false_value`, `test_inverse_posix_compatibility_property`, `test_negated_property_set_quantifiers` |
| 2 | 1 | `test_char_set_end` |
| 3 | 3 | `test_binary_property_false_value`, `test_byte_string_named_char_ranges`, `test_non_ascii_group_names` (`bregex`) |

**Fairness review.** The changes are listed above. Each failure, and why it
was dropped or kept:

- **Attempts 1 and 3, `test_binary_property_false_value`.** Both read
  `\p{Lowercase=No}` as a negation. The statement doesn't settle it, so the
  assertion was removed.
- **Attempt 1, `test_negated_property_set_quantifiers`.** It failed only on
  the error position after rewriting octal escapes to three digits. Wording
  and position checks were removed.
- **Attempt 2, `test_char_set_end`.** It failed through the private
  `char_groups` method, so the test was dropped. The same attempt passes the
  public-API test of the same behaviour.
- **Kept, attempt 1, `test_inverse_posix_compatibility_property`.** It broke
  `[[:punct=yes:]]` and `[[:digit=no:]]`. The positive form works on the
  starting source, so its inverse must be its complement, as the statement
  says.
- **Kept, attempt 3, `test_byte_string_named_char_ranges`.** It does not
  raise for the reversed range `[\N{CJK UNIFIED IDEOGRAPH-4E00}-a]` in bytes.
  The statement says a reversed range that starts beyond `\xff` is an error.
- **Kept, attempt 3, `test_non_ascii_group_names` (`bregex`).** It rejects
  non-ASCII group names in `bregex` byte strings. The statement limits that
  restriction to `bre`.

After the review, on 42 ids:

| Attempt | Failing | Result |
|---|---|---|
| 1 | 1 | fail |
| 2 | 0 | pass |
| 3 | 2 | fail |

**1 of 3 pass.**
