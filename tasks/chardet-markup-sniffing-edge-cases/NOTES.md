# Notes

## Where the bugs come from

- Repo: https://github.com/chardet/chardet
- Base commit: `2aa912f79680e3d9d27d9020a14a7bd50b27442c` (4 December 2026, 7.4 in development)

| Commit | Date | What it fixed |
|---|---|---|
| `c99989d` | 2026-11-30 | Bound the domain label scan in `_is_email_subaddress` (#454) |
| `5e6f147` | 2026-11-30 | Ignore an EBCDIC charset declaration read from ASCII markup (#464) |
| `8b408b6` | 2026-11-25 | Step over a meta tag's quoted attribute values in the markup scan (#456) |
| `8ee6b08` | 2026-11-25 | Restore explicit stdin operands in chardetect (#457) |
| `9c35ce4` | 2026-11-18 | Only honor an XML declaration at the start of the document (#427) |
| `8073d44` | 2026-11-17 | Skip a meta tag inside another tag's attribute value (#444) |
| `e5773b9` | 2026-11-17 | Respect valueless first attributes in meta declarations (#450) |
| `5d8f753` | 2026-11-15 | Judge a lone UTF-7 character by Unicode's script lists |
| `7919a3a` | 2026-11-15 | Accept None for `no_match_encoding` and `empty_input_encoding` |
| `8524fc6` | 2026-11-15 | Preserve markup boundaries when skipping comments (#423) |
| `c2a92ea` | 2026-11-15 | Skip short magic signatures when the window is plain text (#437) |
| `b41e056` | 2026-11-15 | Stop reporting text that starts with "BM" as a BMP image (#424) |
| `084de8b` | 2026-10-30 | Ignore utf-7 and hz-gb-2312 charset declarations in markup (#420) |
| `17e8e68` | 2026-10-30 | Only tolerate a valid incomplete final sequence in `scan_utf8` (#416) |
| `a3caa63` | 2026-10-24 | Keep the UTF-16 byte order when the sample cuts a surrogate pair (#412) |
| `88b9b2f` | 2026-10-24 | Keep unknown charset names out of `codecs.lookup` in `lookup_encoding` (#410) |

These are the source parts (`src/chardet/`), reverted at the base commit
newest first. Several needed `-C1` because later commits touch the same
lines. The reference patch is +391 / −162 lines in eleven files.

Left out:
- **Statistical-model and performance changes** from the same weeks (`62e81fa`,
  `ccad7d5`, `ec20fda`, `01c8823`). They are not bug fixes a statement could
  describe.
- **Commits that don't reverse over later work** (`a0ddcf2`, `7629143`,
  `f881570`, `4658798`, `eeb2300`).
- **`fe1a2c1`**, a refactor that moves the declaration decision into the
  markup stage. The fixes above build on it, and it changes no behaviour
  that the hidden tests check.

Other changes in the starting state:

- **Tests.** Tests the fixes added are removed, and tests they changed are
  put back where that applies. Two test parameters that pin the old
  behaviour are removed (a bare `BM` header in `test_magic.py`, and an
  unclosed `<?xml ` head in `test_markup.py`). So is
  `tests/test_utf8_equivalence.py`, whose starting-state version asserts
  that garbage tails are accepted.
- **Network.** `tests/test_accuracy.py` and three other tests
  (`test_none_none_files_have_correct_mime_types`,
  `test_all_test_data_pairs_have_models`,
  `test_demote_niche_latin_stands_down_on_sparse_evidence`) clone chardet's
  test-data repository from GitHub, so they are removed. The upstream suite
  then passes on both the starting state and the reference: 2,584 passed,
  4 skipped.
- **Docs.** The documentation sentences describing the fixes
  (`docs/how-it-works.rst`, `docs/usage.rst`, `docs/supported-mime-types.rst`)
  are reverted. The Dockerfile deletes `docs/changelog.rst`, whose unreleased
  section lists every fix, and the root markdown files other than the README
  (contributor and coding-agent instruction files).

## The hidden tests

`verifier/run_hidden.sh` copies upstream's test files at the base commit into
`tests/` (as `hidden_*.py`), so that `tests/conftest.py` and
`tests/utf8_oracle.py` are available to them. It then runs the 229 test ids
in `verifier/hidden_tests.txt`. Those are the ids that fail on the starting
state and pass on the reference, minus the ones listed below. The reference
passes them in about 3 seconds.

Changes to upstream's files:
- **Private names that only the fix adds.** `test_escape.py` imports
  `_RECOMMENDED_SCRIPTS`, and its one test that uses it
  (`test_recommended_scripts_are_all_in_the_script_table`) is removed.
  `test_magic.py` imports `_TEXT_GATE_BYTES` and `_TEXT_PLAUSIBLE_PREFIXES`,
  which are replaced by their values (64, and the thirteen signatures). The
  statement gives the rule they come from.
- **`test_ascii_scans_refuse_every_ascii_incompatible_encoding`** is not used.
  It compares the registry against two new private sets in `markup.py`.

## Checking the checker

`run.sh` runs 20 checks on the starting state, the reference, one
alternative and seven wrong solutions. Each is checked against the upstream
suite and the hidden tests.

- `verifier/alt_fixes/01-prefix-padding-and-trimmed-sample.patch` is the
  reference with two parts rewritten:
  - the UTF-8 tail check pads the pending bytes with `80` and decodes them,
    instead of using a table of second-byte ranges;
  - the UTF-16 check drops a trailing high surrogate before a strict decode,
    instead of using an incremental decoder.
- `verifier/wrong_fixes/0N-*.patch` is the reference without one upstream fix:
  - `8b408b6` (quoted meta values);
  - `17e8e68` (UTF-8 tail);
  - `c2a92ea` (short signatures);
  - `7919a3a` (`None` fallbacks);
  - `5d8f753` (lone UTF-7 character);
  - `8ee6b08` (`chardetect -`);
  - `b41e056` (`BM`).

  All seven pass the upstream suite and fail the hidden tests.

## Difficulty check

Three one-shot attempts, each in a fresh copy of the starting repository with
only `PROBLEM.md`. The patches are in `difficulty/`.

First grading, on 231 ids:

| Attempt | Failing | Where |
|---|---|---|
| 1 | 18 | `dex\n` (2), BM-named TAR (3), comment-split labels (10), UTF-7/HZ labels (3) |
| 2 | 10 | comment-split labels (10) |
| 3 | 26 | `dex\n` (2), BM-named TAR (2), comment-split labels (10), EBCDIC and UTF-7/HZ labels (12) |

Fairness review, then a re-grade of all three attempts:
- **"No encoding" in two forms.** Upstream reports an ignored or unusable
  label as `Declaration(None, mime)`. In some cases it reports no
  declaration at all instead. Attempts 1 and 2 returned
  `Declaration(None, ...)` for a label split by a comment, and attempt 3
  returned `[]` for an ignored EBCDIC or UTF-7 label. Both mean "the
  markup names no encoding", and the statement doesn't say which form to
  use. So wherever upstream asserts that no encoding is declared, the copy
  accepts either form (`_names_no_encoding`). In the comment test it
  ignores declarations that name no encoding before checking the real
  `<meta>`. Every assertion about the answer of `detect()` is kept.
- **UTF-7/HZ in a PEP 263 cookie.** The statement says "in all three
  declaration forms" only for EBCDIC labels, and Python itself accepts a
  `utf-7` coding cookie. So the PEP 263 part of
  `test_utf7_and_hz_labels_are_ignored` is removed (attempt 1 honoured the
  cookie).
- **`dex\n`.** The statement describes the short signatures as "entirely
  printable ASCII", which a reader can fairly take to exclude `\n`, so the
  two `dex\n` ids are dropped.
- **Kept: the BM-named TAR.** The statement says it in so many words ("A TAR
  archive whose first member's name starts with "BM" is still a TAR").
  Attempts 1 and 3 still check for a BMP before the TAR and accept the
  member name's bytes as a BMP header.

After the review, on 229 ids:

| Attempt | Failing | Result |
|---|---|---|
| 1 | 3 (BM-named TAR) | fail |
| 2 | 0 | pass |
| 3 | 2 (BM-named TAR) | fail |

One of three passes, which meets the acceptance rule (at most one), but only
just. The statement's wording on the email local part ("up to 64 bytes")
could be read as covering the bytes before the `+` as well. All three
attempts read it as the part after the `+`, as an existing test requires,
which matches upstream. No hidden test depends on the other reading.
