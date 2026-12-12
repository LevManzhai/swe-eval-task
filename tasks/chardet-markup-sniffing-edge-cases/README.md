# chardet: confident answers that are wrong, or unsafe to decode with

> **Status: accepted, narrowly.** One of three one-shot attempts passed
> (0, 3 and 2 failing checks among 229 hidden test cases, after the fairness
> review). The two failed attempts both miss the same requirement: a TAR
> whose first member's name starts with "BM" is still a TAR.
> `run.sh` passes all 20 of its checks. Details at the end of
> [`NOTES.md`](NOTES.md).

[chardet](https://github.com/chardet/chardet) is the character-encoding
detector behind requests, pip and many other projects. Between October and
December 2026 upstream fixed a run of bugs in its detection pipeline. Many of
them make chardet give a confident answer that a browser would never use. Some
make it give an answer that can't decode the bytes it was given. I took chardet
as of 4 December 2026 and reverted 16 of these fixes:

| Area | Trigger | What goes wrong |
|---|---|---|
| markup | `<meta content="<meta charset=shift_jis>">` before the real `<meta charset>` | the quoted text picks the encoding |
| markup | `<img alt="<meta charset=shift_jis ">` | a tag inside another tag's attribute value counts |
| markup | `<meta charset charset=shift_jis>` | the duplicate attribute wins over the valueless first one |
| markup | `<meta char<!-- c -->set="cp1251">` | a comment joins two fragments into a declaration |
| markup | `<?xml encoding="koi8-r"?>` after a doctype, or in a script string | it overrides the page's `<meta>` |
| markup | `<meta charset="utf-7">`, `hz-gb-2312`, `cp037` in ASCII markup | a label no browser uses decodes inert bytes into `<script>` |
| magic | `MZ is a postcode area.`, `BMW makes cars.` | text reported as an executable or a bitmap |
| magic | a TAR whose first member is `BMW/readme.txt` | reported as a bitmap |
| UTF-8 | valid text ending in `E3 FF` or `ED A0` | `utf-8` at 0.99, though decoding raises |
| UTF-16 | a surrogate pair cut by the 4096-byte sample | the byte-swapped order, or binary |
| UTF-7 | `dan+API@...` with a long label, `-crop WxH+X+Y` | slow scan; ASCII read as UTF-7 |
| API | `detect(data, no_match_encoding=None)` | `AttributeError` on every call |
| CLI | `chardetect -` and `chardetect a.txt - b.txt` | `-` is treated as a missing file |

The problem statement shows **only the first row** and a five-point
contract.

## Why this one

Same recipe as the other tasks in this repository. The hidden tests are
upstream's own tests for these fixes. Most of them check a declaration
or a verdict on crafted bytes. Several also decode with the answer and check
that no `<script>` appears.

## Layout

| Path | What it is |
|---|---|
| `task/PROBLEM.md` | what the solver sees |
| `environment/Dockerfile` | chardet at commit `2aa912f`, plus `starting_state.patch`; git history removed |
| `solution/reference.patch` | the upstream fixes, source only |
| `verifier/hidden/`, `verifier/hidden_tests.txt`, `verifier/run_hidden.sh` | upstream's test files at the base commit; the 229 listed test ids are run |
| `verifier/alt_fixes/` | a correct solution written differently; must pass |
| `verifier/wrong_fixes/` | seven "all but one" solutions; must fail |
| `difficulty/` | the patches the one-shot attempts produced |
| `run.sh` | builds the image and checks all of the above |

## Running it

```bash
./run.sh
```

You need Docker. chardet 7 is 0BSD-licensed; the Dockerfile clones it
from GitHub.
