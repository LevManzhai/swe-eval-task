# pyparsing: grammars that misbehave on unusual input

> **Status: accepted, narrowly.** Three of three one-shot attempts failed
> (1, 13 and 7 failing checks among 101 hidden test cases). All three miss
> `match_previous_expr` on nested tags; for attempt 1 that is the only miss.
> `run.sh` passes all 38 of its checks. Details at the end of
> [`NOTES.md`](NOTES.md).

[pyparsing](https://github.com/pyparsing/pyparsing) is the parser-combinator
library behind pip's older requirement parsing, matplotlib's mathtext,
httplib2 and many DSLs. Between June and December 2026 upstream fixed a
run of bugs in it. I took pyparsing as of 1 December 2026 and reverted 17
of them:

| Area | Trigger | What goes wrong |
|---|---|---|
| strings | `QuotedString('"', esc_char='\\')` on `"\x41é"` | `'x41u00e9'` instead of `'Aé'` |
| strings | an unclosed quote with escaped quotes | exponential time in the regex engine |
| strings | `QuotedString("\n;", multiline=True)` | the newline in the delimiter is stripped |
| repetition | `expr[0, 1000]` | `RecursionError` |
| repetition | `Each` with a bounded repeated member | accepts too many, or loops forever |
| repetition | `expr[0, 1]("name")` | the name holds a list, unlike `Opt` |
| repetition | `Word(nums + " ", max=3)` | raises instead of matching three characters |
| ParseResults | a parse action returning a tuple | only the first element is named |
| ParseResults | `results += 5` | `AttributeError` |
| helpers | `match_previous_expr` in nested tags | matches the wrong tag |
| common | `as_datetime` on `...30.45` and `...59.9999995` | 450 µs read as 450 ns, overflow on round-up |
| common | `as_datetime` on an invalid date | a secondary `TypeError` in the message |
| util | `make_compressed_re(generator)` | the generator is consumed twice |
| output | `set_debug()` on a line with `\r`, a diagram element named `<script>` | corrupted terminal output, unescaped HTML |

The problem statement shows **only the first row** and a five-point
contract.

## Why this one

Same recipe as the other tasks in this repository. The hidden tests are
upstream's own tests for these fixes, run under each of the parser
configurations `test_unit.py` uses (plain, packrat, bounded packrat, left
recursion, ...). Two of the bugs hang the interpreter, so a hang counts as
a failure.

## Layout

| Path | What it is |
|---|---|
| `task/PROBLEM.md` | what the solver sees |
| `environment/Dockerfile` | pyparsing at commit `2b41a32`, plus `starting_state.patch`; git history removed |
| `solution/reference.patch` | the upstream fixes, source only |
| `verifier/hidden/`, `verifier/hidden_tests.txt`, `verifier/run_hidden.sh` | upstream's `test_unit.py`, `test_diagram.py` and `test_util.py` at the base commit; the 18 listed test functions are run by name |
| `verifier/alt_fixes/` | a correct solution written differently; must pass |
| `verifier/wrong_fixes/` | sixteen "all but one" solutions; must fail |
| `difficulty/` | the patches the one-shot attempts produced |
| `run.sh` | builds the image and checks all of the above |

## Running it

```bash
./run.sh
```

You need Docker. pyparsing is MIT-licensed; the Dockerfile clones it from
GitHub.
