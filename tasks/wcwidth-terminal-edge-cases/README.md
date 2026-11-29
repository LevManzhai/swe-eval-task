# wcwidth: text measured, clipped or wrapped wrongly for terminals

> **Status: accepted.** Three of three one-shot attempts failed (195, 188 and
> 136 of 235 hidden test cases). All three miss `wrap()` keeping colours when
> it drops leading whitespace, and two `clip()` cases. `run.sh` passes all
> 31 of its checks. Details at the end of [`NOTES.md`](NOTES.md).

[wcwidth](https://github.com/jquast/wcwidth) tells prompt_toolkit, rich,
pip and many terminal applications how many cells a string takes on a
terminal, and clips, pads and wraps text that contains escape sequences.
Between June and November 2026 upstream fixed a long run of edge cases. I
took wcwidth as of 21 November 2026 and reverted 13 of them:

| Area | Trigger | What goes wrong |
|---|---|---|
| `wrap()` | width 1, a hyperlink around a wide emoji | loops forever |
| `wrap()` | `'  hello'` at width 1 | an empty first line, unlike `textwrap.wrap()` |
| `wrap()` | `'\x1b[31m   aaaa'` at width 3 | the colour is lost with the dropped spaces |
| `wrap()` | a hyphenated CJK word | break positions counted in characters, not cells |
| graphemes | Prepend + ASCII, scanned backwards | a boundary the forward scan doesn't have |
| graphemes | `'\n🇺🇸'` | the flag split in two |
| escape sequences | `ESC ( B` charset designations, OSC 8 with trailing text | mis-parsed |
| SGR | `38:2::255:0:0` | re-emitted with semicolons, a different colour plus a reset |
| `clip()` | `'abc\bX'`, styles, cursor moves past the window | the cell styles or the overtyped text are wrong |
| `clip()` | a hyperlink close without an open, then `\r` | the carriage return is ignored |
| `clip()` | `tabsize=0` | tabs outside the window kept |
| `clip()` | tabs in the painter path | filled with `fillchar` instead of spaces |
| POSIX API | `wcswidth('abc', 10)` | `IndexError` |

The problem statement shows **only the first row** and a five-point
contract.

## Why this one

Same recipe as the other tasks in this repository. The rules come from
Unicode (UAX #29), ECMA-48 and xterm conventions, and the standard
library's `textwrap`. The hidden tests are upstream's own tests for these
fixes.

## Layout

| Path | What it is |
|---|---|
| `task/PROBLEM.md` | what the solver sees |
| `environment/Dockerfile` | wcwidth at commit `9991855`, plus `starting_state.patch`; C extension and libwcwidth removed; git history removed |
| `solution/reference.patch` | the upstream fixes, Python source only |
| `verifier/hidden/`, `verifier/hidden_tests.txt`, `verifier/run_hidden.sh` | 235 hidden test cases: upstream's test files at the base commit, run by id inside `tests/`, 60 s per test |
| `verifier/alt_fixes/` | a correct solution written differently; must pass |
| `verifier/wrong_fixes/` | thirteen "all but one" solutions; must fail |
| `difficulty/` | the patches the one-shot attempts produced |
| `run.sh` | builds the image and checks all of the above |

## Running it

```bash
./run.sh
```

You need Docker. wcwidth is MIT-licensed; the Dockerfile clones it from
GitHub.
