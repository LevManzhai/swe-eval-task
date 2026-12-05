# Python-Markdown: slow, crashing or wrong output on unusual documents

> **Status: accepted.** Three of three one-shot attempts failed, with 46, 57
> and 58 failing checks among the 68 hidden tests (subtests counted
> separately). All three miss attributes without a value, the CommonMark
> rule of 3, footnote definitions inside footnotes and a long run of `#`.
> Details at the end of [`NOTES.md`](NOTES.md).

[Python-Markdown](https://github.com/Python-Markdown/markdown) renders
Markdown for MkDocs and many wikis, forums and static site generators. In
October and November 2026 upstream fixed a long run of slow, crashing and
unsafe cases in the core and the bundled extensions. I took Python-Markdown
as of 30 November 2026 and reverted 28 of them:

| Area | Trigger | What goes wrong |
|---|---|---|
| speed | `'[' * 20000` | 72 seconds |
| speed | many unclosed comments, attribute lists, `{@` legacy attributes | quadratic or cubic time |
| speed | many reference or footnote definitions, headers with the same text, duplicate footnote references, long blocks with tables or admonitions, a long run of `#` | quadratic time |
| crashes | deeply nested lists or definition lists | `RecursionError` |
| crashes | `{id}` or `{: data-toc-label }` on a heading with `toc` | `TypeError` |
| safety | `{@a"b=1}`, a fenced block attribute name with a quote | the attribute breaks out of the tag |
| safety | a codehilite language like `"><script>` | written unescaped |
| attributes | `{: hidden }`, `{ .py linenums }` | rewritten as `hidden="hidden"` or rejected |
| inline | `***a**b*`-style runs, uneven backtick runs | the CommonMark rule of 3 ignored, text dropped |
| inline | `<ssh://host>` | not an automatic link |
| extensions | a footnote definition inside a footnote, an abbreviation over two lines, an empty glossary entry, quoted `>` in a TOC label | matched where the syntax doesn't allow it |

The problem statement shows **only the first row** and a five-point
contract.

## Why this one

Same recipe as the other tasks in this repository. Many sites render
untrusted Markdown, so the rules are about time, crashes and safe HTML,
plus the syntax documentation and CommonMark. The hidden tests are
upstream's own tests for these fixes. Each test has a time limit, and
larger versions of upstream's performance tests make the slow code fail
reliably.

## Layout

| Path | What it is |
|---|---|
| `task/PROBLEM.md` | what the solver sees |
| `environment/Dockerfile` | Python-Markdown at commit `3d2c99c`, plus `starting_state.patch`; git history removed |
| `solution/reference.patch` | the upstream fixes, source only |
| `verifier/hidden/`, `verifier/hidden_tests.txt` | upstream's test files at the base commit, plus `test_syntax/hidden_test_task_extra.py` |
| `verifier/run_hidden.sh`, `verifier/run_hidden.py` | run the hidden tests with unittest, 3.5 seconds per test |
| `verifier/alt_fixes/` | a correct solution written differently; must pass |
| `verifier/wrong_fixes/` | 25 "all but one" solutions; must fail |
| `difficulty/` | the patches the one-shot attempts produced |
| `run.sh` | builds the image and checks all of the above |

## Running it

```bash
./run.sh
```

You need Docker. Python-Markdown is BSD-licensed; the Dockerfile clones it
from GitHub.
