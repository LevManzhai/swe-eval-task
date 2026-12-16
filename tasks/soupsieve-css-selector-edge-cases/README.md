# Soup Sieve: selectors that disagree with the CSS and HTML specifications

> **Status: accepted.** None of three one-shot attempts passed. After the
> fairness review they fail 8, 6 and 6 of 79 hidden test cases. All three miss
> the same CSS Syntax rule, which the statement states outright: a hex escape
> consumes a single following newline, as in `[id="\70\nre"]`. All three also
> use an outdated definition of valid custom element names for `:defined`.
> `run.sh` passes all 28 of its checks. Details at the end of
> [`NOTES.md`](NOTES.md).

[Soup Sieve](https://github.com/facelessuser/soupsieve) is the CSS selector
engine behind Beautiful Soup's `select()`. Between November and December 2026
upstream fixed a long run of bugs where it gives a different answer than CSS
Syntax, Selectors Level 4 or the HTML Living Standard. Others made matching
quadratic on deep or wide documents. I took soupsieve as of 15 December 2026
and put its source back to the state before these fixes (4.0.1), keeping the
current tests minus the ones that fail:

| Area | Example | What goes wrong |
|---|---|---|
| names | `lineargradient` on an html5lib SVG | case-insensitive match on a foreign element |
| escapes | `[id="\70\nre"]`, `:lang(\4A a)`, `\61/**/` | syntax error, split value, `ValueError` |
| strings | `[attr="value\` + newline + `"]` | the line continuation becomes U+FFFD |
| comments | `span/**/[id]`, `:nth-child(odd/**/of p)` | parts joined, or a syntax error |
| at-rules | `@media`, `@\6D edia` | only `@page` raises `NotImplementedError` |
| attributes | `[a="v" ſ]`, `[*\|href]`, `[type=hidden]` on `"hidden\n"` | Unicode case flag accepted; namespaced attribute missed; trailing newline ignored |
| `An+B` | `:nth-child(99999999999999999999n)` | `OverflowError` or wrong elements |
| `:lang()` | ill-formed tags, `en-*`, `content-language` pragma | matches what it shouldn't, and the other way round |
| `:defined` | `prefix:div-custom`, `font-face`, XHTML default namespace | follows the prefix and a too-strict name grammar |
| forms | `button` in a radio group; `range`, disabled and `datalist` inputs; year 275761 | wrong `:checked`, `:indeterminate`, `:in-range`, `:out-of-range` |
| misc | `:placeholder-shown`, `:root`, `:-soup-contains-own()`, `NOCACHE` | unsanitized value, NBSP counted as white space, text split by a comment, stale caches |
| API | `compile(pattern, ignore=...)`, `ignore=[':h\61 s']`, `CustomSelectors` names | options silently dropped; `ignore` bypassed |
| scaling | 5,000-deep nesting; 6,000 sibling tags with distinct names | `:lang()`, `:read-write`, `:-soup-contains()`, `of-type` quadratic |

The problem statement shows the first row as a worked example, then gives
a contract that names each rule without spelling out the test cases.

## Why this one

Same recipe as the other tasks in this repository. The hidden tests are
upstream's own tests. Selector engines are full of small spec rules that are
easy to get almost right. A solver has to read CSS Syntax closely for
escapes, comments and newlines. It also has to know the current HTML standard
for forms, languages and custom elements, and make it all fast.

## Layout

| Path | What it is |
|---|---|
| `task/PROBLEM.md` | what the solver sees |
| `environment/Dockerfile` | soupsieve at commit `b2f5ad6`, plus `starting_state.patch`; git history removed |
| `solution/reference.patch` | upstream source at the base commit, against the starting source |
| `verifier/hidden/`, `verifier/hidden_tests.txt`, `verifier/run_hidden.sh` | upstream's test files at the base commit, plus one scaling file written for the task; the 79 listed test ids are run |
| `verifier/alt_fixes/` | a correct solution written differently; must pass |
| `verifier/wrong_fixes/` | eleven "all but one" solutions; must fail |
| `difficulty/` | the patches the one-shot attempts produced |
| `run.sh` | builds the image and checks all of the above |

## Running it

```bash
./run.sh
```

You need Docker. Soup Sieve is MIT-licensed; the Dockerfile clones it from
GitHub.
