# PyMdown Extensions: raw HTML read differently than a browser reads it

> **Status: accepted.** One of three one-shot attempts passes after the
> fairness review. Attempts 2 and 3 fail one hidden test each, on the same
> bug. When StripHTML removes the `onclick` from `<a x onclick="y"\n=z>`, both
> write `<a x\n=z>`. A browser reads that as `x="z"`, so removing an attribute
> joined its neighbours, which the statement rules out. `run.sh` passes all
> of its checks. Details at the end of [`NOTES.md`](NOTES.md).

[PyMdown Extensions](https://github.com/facelessuser/pymdown-extensions) is a
set of Python-Markdown extensions. Three of them rewrite raw HTML with regular
expressions: PathConverter (`src`/`href` paths), B64 (inlines images) and
StripHTML (removes comments, `on*` and configured attributes, as part of
sanitizing). Between October and December 2026 upstream fixed a long run of
places where they read a tag differently from a browser. Some were safety
bugs in StripHTML. I took the repository as of 18 December 2026 and put the
three extensions, and the URL and HTML helpers in `pymdownx/util.py`, back to
release 12.3. The task keeps the current tests minus the ones that fail.

| Area | Example | What goes wrong |
|---|---|---|
| separators | `<img src="a.png"/onerror="x()">` | StripHTML misses the handler |
| names and values | `@click`, `x.y`, `<IMG SRC=a.png>` | tags skipped, case-sensitive matching |
| quoted text | `alt=' src="x.png"'` | text inside a value converted |
| `script`/`style`/comments | unclosed, upper case, `ſcript` | content converted, crashes |
| unquoted values | `<a href=page.html>` | not converted |
| character references | `?a=1&region=us&copy=2`, `&#47;/host` | resolved as text; `//` not detected |
| URL shape | `page.html#`, `guide/?x`, `magnet:?xt=` | empty parts dropped, slash lost, treated as a path |
| removal | `<a x onclick="y"\n=z>` | neighbours joined into one attribute |
| options | everything disabled | `AttributeError` |
| speed | long white space runs, unclosed comments | slow scanning |

## Layout

| Path | What it is |
|---|---|
| `task/PROBLEM.md` | what the solver sees |
| `environment/Dockerfile` | pymdown-extensions at commit `b679211`, plus `starting_state.patch`; git history removed |
| `solution/reference.patch` | upstream `b64.py`, `pathconverter.py`, `striphtml.py` and `util.py` at the base commit, against the starting source |
| `verifier/hidden/`, `verifier/hidden_tests.txt`, `verifier/run_hidden.sh` | upstream's test files for the three extensions and `parse_url` at the base commit (a few output-format checks relaxed, see NOTES); 48 test functions are run |
| `verifier/alt_fixes/` | a correct solution written differently; must pass |
| `verifier/wrong_fixes/` | seven "all but one" solutions; must fail |
| `difficulty/` | the patches the one-shot attempts produced |
| `run.sh` | builds the image and checks all of the above |

## Running it

```bash
./run.sh
```

You need Docker. PyMdown Extensions is MIT-licensed; the Dockerfile clones it
from GitHub.
