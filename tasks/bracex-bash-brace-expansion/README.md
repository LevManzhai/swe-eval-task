# bracex: brace expansion that disagrees with Bash 5.3

> **Status: accepted, with a thin margin.** One of three one-shot attempts
> passes after the fairness review. The other two fail one hidden case each,
> the same one: `{9223372036854775807..-1..4611686018427387904}`. The distance
> from start to end is 2^63, which does not fit in a signed 64-bit integer, so
> Bash keeps the group literal. Both attempts checked the signed difference
> `end - start` (here -2^63, which fits) instead of the distance. `run.sh`
> passes all of its checks. Details at the end of [`NOTES.md`](NOTES.md).

[bracex](https://github.com/facelessuser/bracex) expands Bash-style braces for
wcmatch and other tools. Between October and December 2026, upstream fixed a
run of places where it disagrees with Bash 5.3. Others could crash it or make
it slow on hostile patterns. I took bracex as of 16 December 2026 (3.4 in
development) and put `bracex/__init__.py` back to release 3.1.0. The task
keeps the current tests minus the ones that fail:

| Area | Example | What goes wrong |
|---|---|---|
| parameter expansion | `${x:-{a,b}}`, `x{${a,b},c}y` | braces inside `${...}` expanded; `${...}`'s `}` ends the outer group |
| escapes | `{a,b}\` | trailing backslash dropped |
| unary `+` | `{+1..3}`, `{1..+3..2}`, `{a..e..+2}` | left literal |
| digits | `{١..٣}` | Unicode digits make a range |
| 64-bit limits | `{-1..9223372036854775807..4611686018427387904}` | expanded although the span overflows |
| exact ranges | huge ranges near the limit | float rounding, off-by-one counts |
| invalid sequences | `{1..3{a,b}}`, `{a..x{b}},}`, `{1..a},b}` | nested groups expanded; split at a later comma |
| rebuilding text | `{a,{b}`, `{a,b}{}` | commas dropped; empty `{}` mishandled |
| scaling | thousands of adjacent or abandoned groups; zero runs | `RecursionError`, quadratic scans, regex backtracking |
| laziness | `iexpand` on huge ranges | values built before the first result |

The problem statement opens with the `${...}` example, then gives the
contract rule by rule without listing the test cases.

## Layout

| Path | What it is |
|---|---|
| `task/PROBLEM.md` | what the solver sees |
| `environment/Dockerfile` | bracex at commit `3c08a93`, plus `starting_state.patch`; git history removed |
| `solution/reference.patch` | upstream `bracex/__init__.py` at the base commit, against the starting source |
| `verifier/hidden/`, `verifier/hidden_tests.txt`, `verifier/run_hidden.sh` | upstream's test files at the base commit, plus one scaling file written for the task; the 121 listed ids are run |
| `verifier/alt_fixes/` | a correct solution written differently; must pass |
| `verifier/wrong_fixes/` | seven "all but one" solutions; must fail |
| `difficulty/` | the patches the one-shot attempts produced |
| `run.sh` | builds the image and checks all of the above |

## Running it

```bash
./run.sh
```

You need Docker. bracex is MIT-licensed; the Dockerfile clones it from GitHub.
