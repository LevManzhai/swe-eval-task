# Notes

## Where the bugs come from

- Repo: https://github.com/facelessuser/soupsieve
- Base commit: `b2f5ad61d208fe13ac961146e26645777042595f` (15 December 2026, 4.1.6 in development)
- Starting source: `soupsieve/` as of `5185d19` (4 November 2026, release 4.0.1).
  The exception is `__meta__.py`, which keeps the base commit's version.

The source fixes between 4.0.1 and the base commit overlap heavily. Later fixes
rewrite the same regular expressions and matcher methods, and the thread-safety
rework (`21970f4`) sits under almost everything. Reverting commit by commit
left only 14 of about 40 fixes cleanly reversible. So the starting source is
the whole `soupsieve/` package as of 4.0.1, and the reference patch is the
whole difference to the base commit: +1106 / −446 lines in five files. Besides
the fixes, it contains upstream's caching, memory and thread-safety work from
the same weeks. The hidden tests don't check that work (see below).

Upstream changelog entries 4.1 to 4.1.6, by area:

| Area | Commits |
|---|---|
| CSS escapes, strings, newlines | `b77122b`, `996b650`, `fa4953f`, `16c52eb`, `7146233` |
| comments | `7ab084f`, `8338547`, `d6b9f5f`, `d37a1e0` |
| at-rules, attribute case flag | `16c52eb` |
| `An+B` | `201706a` |
| `[*\|attr]`, foreign names | `9f82996`, `b1843e3`, `d33a949` |
| `:lang()` | `b756ee0`, `50448aa`, `e3b840f`, `135916c`, `eb0749e` (and 4.1 language fixes) |
| `:defined` | `234980a`, `3739b7a` |
| forms | `0a64cbd`, `29af965`, `e7af79d`, `af2f49b` |
| `:root`, `:-soup-contains-own()` | `40f4b98`, `2e5f6a3` |
| API | `6d1ad96`, `fef8ba7`, `446e898`, `a485bf1`, `c5c2179`, `7483c59` |
| scaling | `0ad270b`, `5045ea2`, `cb33de6`, `f779580`, `7b0f637`, `0ce8e58` |

Other changes in the starting state:

- **Tests.** The visible tests are upstream's at the base commit, minus every
  test function that fails on the starting source (102 functions in 28
  files, counting four whose only failures are subtests). `tests/test_threads.py`
  is removed: on the starting source it fails intermittently, because the
  parser isn't thread safe there. The upstream suite then passes on both the
  starting state and the reference (686 passed, 1 skipped).
- **Docs.** `docs/` is put back to its 4.0.1 state, to match the source. The
  Dockerfile deletes the changelog, `SECURITY.md` and the security page, which
  describe the fixes and advisories.

## The hidden tests

`verifier/run_hidden.sh` copies upstream's test files at the base commit into
`tests/` (as `hidden_*.py`, next to their originals). It then runs the 79 ids
in `verifier/hidden_tests.txt`. 75 are upstream's tests that fail on the
starting state and pass on the reference, minus the ones listed below. 4 come
from `test_extra/hidden_test_scaling.py`. The reference passes all 79 in
about 2 seconds.

Upstream tests that fail on the start but are not used:

- **Internals.** These check caches, call counts, sharing of matchers, private
  helpers, or the private `_hash` attribute:
  - in `test_api.py`: `test_document_strings_not_retained`,
    `test_filter_list_*`, `test_keyword_limit`,
    `test_lowercase_names_not_copied`,
    `test_select_skips_tag_names_without_caching_them`, `test_uses_scope`,
    `test_util_lower_not_cached`, `test_pickle_mapping_hash`;
  - in `test_soup_contains.py`: `test_contains_cache_drops_ends` and
    `test_contains_short_circuit`;
  - in `test_level3/test_attribute.py`: `test_attribute_patterns_scan_for_value`;
  - `test_threads.py`.
- **Mock-based scaling tests**, which count calls to `CSSMatch` methods:
  - `test_contains_deeply_nested`, `test_contains_many_values`;
  - `test_read_write_deeply_nested`, `test_deeply_nested_language`;
  - `test_long_inherited_language`, `test_language_list_stops_at_match`;
  - `test_option_deeply_nested`, `test_radio_deeply_nested`;
  - `test_many_types`, `test_many_distinct_types`;
  - `test_nested_nth_of_s_evaluates_siblings_once`,
    `test_has_sibling_nth_of_s_evaluates_siblings_once`.

  `hidden_test_scaling.py` checks the measurable cases through public
  selectors with a 5-second limit per test. The starting state takes 12–28 s
  on them, the reference under 0.5 s.
- **New features.** `ignore` and `flags` for `CustomSelectors` and for custom
  selectors given as a dict (`18ad1c4`): `test_custom_flags`,
  `test_custom_ignore`, `test_custom_ignore_iterator`,
  `test_precompiled_custom_ignore`.

Changes made to upstream's files after the difficulty check (fairness review):

- **`hidden_test_in_range.py::test_in_range_range`**: input `id="22"` is left
  out. It is a `readonly` range input, which upstream bars from validation. In
  HTML the `readonly` attribute does not apply to `range`, so a solver can
  reasonably keep it in range. All three attempts did.
- **`hidden_test_placeholder_shown.py::test_placeholder_shown_sanitized_value`**:
  inputs `id="12"` and `id="13"` (`1e9999` and `-1e9999`) are left out.
  Browsers sanitize them away, but they are valid floating-point numbers by
  the HTML grammar, which is what the statement points to.

Kept after review:

- **`:defined` names** (`test_defined_html`, `test_defined_html_names`,
  `test_defined_html_reserved_names`). The tests follow the HTML Living
  Standard's current, relaxed definition of a valid custom element name.
  It needs a lowercase ASCII letter first and a hyphen, and allows `:`,
  `!`, `_` and the rest, as Chrome and Firefox do. All three attempts used
  the older PCENChar grammar. The statement says "HTML's definition"; the
  standard is unambiguous today. This doesn't decide acceptance: every
  attempt also fails the hex-escape tests.
- **Range inputs with `max` below `min`** are `:out-of-range`, as the HTML
  value sanitization gives. Attempt 1 chose a browser recollection
  instead.

## Checking the checker

`run.sh` runs 28 checks on the starting state, the reference, one
alternative and eleven wrong solutions. Each is checked against the upstream
suite and the hidden tests.

- `verifier/alt_fixes/01-whitespace-strip-and-input-first.patch` is the
  reference with two parts written differently:
  - `:root` tests the sibling text with `strip(' \t\n\r\f')` instead of
    `RE_NOT_EMPTY`;
  - the radio group checks for `input` before the type.
- `verifier/wrong_fixes/NN-*.patch` is the base-commit source with one
  upstream fix reverted. The reverts use `git revert -X theirs`; three
  candidates (`9f82996`, `7146233`, `d37a1e0`) gave incoherent code that
  breaks the visible suite, so they were dropped. The eleven kept are:
  - `2e5f6a3` (`:-soup-contains-own()` text runs);
  - `0a64cbd` (`button` in a radio group);
  - `50448aa` (last `content-language` wins);
  - `40f4b98` (`:root` white space);
  - `201706a` (huge `An+B`);
  - `e7af79d` (range-input inconsistencies);
  - `234980a` (custom element names);
  - `d33a949` (foreign element name case);
  - `b77122b` (escaped newline in a string);
  - `446e898` (`ignore` with escapes);
  - `6d1ad96` (`ignore` with a compiled pattern).

  All eleven pass the upstream suite and fail the hidden tests.

## Difficulty check

Three one-shot attempts, each in a fresh copy of the starting repository with
only `PROBLEM.md`. The patches are in `difficulty/`.

First grading, on 79 ids:

| Attempt | Failing | Where |
|---|---|---|
| 1 | 8 | hex escape + newline (3), `:defined` names (3), range `max < min` (2) |
| 2 | 8 | hex escape + newline (3), `:defined` names (3), readonly range (1), `1e9999` placeholder (1) |
| 3 | 8 | the same as attempt 2 |

After the fairness review (two inputs removed, above):

| Attempt | Failing | Result |
|---|---|---|
| 1 | 8 | fail |
| 2 | 6 | fail |
| 3 | 6 | fail |

**0 of 3 pass.** The common miss is CSS Syntax's rule that a hex escape
consumes one following white space, a newline included, inside quoted strings
(`[id="\70\nre"]`, `:lang("\4A\na")`, `:-soup-contains("\4A\nab")`). The
statement names this case: "the single white space a hex escape consumes (a
newline counts)". All three attempts handled it outside strings, and none
inside them.
