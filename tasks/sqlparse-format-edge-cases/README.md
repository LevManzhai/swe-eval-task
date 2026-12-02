# sqlparse: parsing and formatting break on unusual SQL

> **Status: accepted.** Three of three one-shot attempts failed (33, 31 and
> 31 of 35 hidden test cases). The verdict holds even if the two
> keyword-list checks are discounted: then one attempt passes, still at most
> one of three. `run.sh` passes all 36 of its checks. Details at the end of
> [`NOTES.md`](NOTES.md).

[sqlparse](https://github.com/andialbrecht/sqlparse) is the non-validating
SQL parser and formatter used by Django, many database tools and the
`sqlformat` command. Its last release, 0.6.1, fixed a run of security and
correctness bugs. I took sqlparse as of 30 November 2026 and reverted 15 of
them:

| Area | Trigger | What goes wrong |
|---|---|---|
| output formats | `'$x'` with `output_format='php'` | PHP interpolates `$x` (CVE-2026-112307) |
| output formats | a backslash before a quote, `python` and `php` | breaks out of the string literal |
| lexer | `SELECT '/*' FROM t; /* c */ SELECT 1` | a delimiter inside a string pairs with a real one |
| lexer | many unclosed `$tag$` or `/*` | quadratic time (ReDoS) |
| keywords | `a BETWEEN .03 AND .06` | `BETWEEN` read as a name |
| keywords | `CREATE MATERIALIZED VIEW`, `ALTER TABLE t ROW_FORMAT=...` | not keywords |
| grouping | `CREATE TABLE t as SELECT count(*) ...` | functions not grouped with lowercase `as` |
| names | `db.schema.tbl.col` | `get_real_name()` returns `schema` |
| formatter | `( as )` with `reindent=True`, malformed `CASE` | `IndexError`, `ValueError` |
| performance | comment-only statements, long `IN`/`VALUES` lists, deep nesting, unclosed quotes | quadratic time |
| CLI | `sqlformat --in-place` on input over the limits | the file is emptied |

The problem statement shows **only the first row** and a six-point
contract.

## Why this one

Same recipe as the other tasks in this repository. The rules are what the
target languages, the SQL lexical grammar and sqlparse's own documentation
require. The hidden tests are upstream's own tests for these fixes, plus
time-limited tests for three performance fixes that upstream checked only
with benchmark scripts.

## Layout

| Path | What it is |
|---|---|
| `task/PROBLEM.md` | what the solver sees |
| `environment/Dockerfile` | sqlparse at commit `7d5bbe3`, plus `starting_state.patch`; git history removed |
| `solution/reference.patch` | the upstream fixes, source only |
| `verifier/hidden/`, `verifier/hidden_tests.txt`, `verifier/run_hidden.sh` | 35 hidden test cases: upstream's test files at the base commit plus `hidden_test_task_extra.py` |
| `verifier/alt_fixes/` | a correct solution written differently; must pass |
| `verifier/wrong_fixes/` | fifteen "all but one" solutions; must fail |
| `difficulty/` | the patches the one-shot attempts produced |
| `run.sh` | builds the image and checks all of the above |

## Running it

```bash
./run.sh
```

You need Docker. sqlparse is BSD-licensed; the Dockerfile clones it from
GitHub.
