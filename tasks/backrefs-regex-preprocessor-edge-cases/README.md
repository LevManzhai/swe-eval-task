# backrefs: Unicode properties, character sets and templates that go wrong

> **Status: accepted.** One of three one-shot attempts passes after the
> fairness review. Attempt 1 fails one hidden test: it broke POSIX classes
> with a value (`[[:punct=yes:]]`, which works on the starting source), so
> their inverses fail too. Attempt 3 fails two: a reversed byte-string range
> that starts beyond `\xff` (`[\N{CJK UNIFIED IDEOGRAPH-4E00}-a]`) is not an
> error, and `bregex` rejects non-ASCII group names in byte strings, which the
> statement only restricts for `bre`. `run.sh` passes all of its checks.
> Details at the end of [`NOTES.md`](NOTES.md).

[backrefs](https://github.com/facelessuser/backrefs) wraps `re` (`bre`) and
`regex` (`bregex`) and adds `\p{...}`, `\N{...}`, POSIX classes and
case-changing replace templates by rewriting the pattern. Between November
and December 2026 upstream fixed a run of places where the rewritten pattern
means something other than what was written. I took backrefs as of
16 December 2026 and put `backrefs/` and the Unicode table generator back to
release 8.2, keeping the current tests minus the ones that fail:

| Area | Example | What goes wrong |
|---|---|---|
| negated properties | `\P{Lu}` with `IGNORECASE` | matches both cases of the property |
| quantifiers | `[^A\P{Lu}]+` | quantifier applies only to the last class |
| inverse POSIX | `[[:^digit:]]` on `٣` | not the complement of `[[:digit:]]` |
| property names | `\p{Any}`, `\p{IsLu}`, `\p{L&}`, `\P{Alpha=No}` | unknown property errors |
| `No_Block` | `\P{No_Block}` on U+F0000 | the inverse stops short of U+10FFFF |
| `bre` sets | `[[:blank:]-z]`, `[\-\p{N}]`, `[^^]`, `[\10\p{Nd}]`, `[\p{Han}^a]` | bad ranges, unterminated sets, wrong negation |
| byte ranges | `[a-\N{CJK UNIFIED IDEOGRAPH-4E00}]` in bytes | does not follow Regex |
| `bregex` sets | `[[:script=latin:]]`, `(?V1)[\w--]]` | set ends in the wrong place |
| `\N{...}` | `\N{KEYCAP NUMBER SIGN}` | `TypeError` instead of a pattern error |
| templates | `\g<café>`, `a\0` at the end | rejected; read as a group reference |
| compiled templates | a template from another pattern | accepted by `subn`/`subf`/`subfn` with `auto_compile` |

The problem statement opens with the `\P{Lu}` example, then gives a contract
that names each rule without listing the test cases.

## Layout

| Path | What it is |
|---|---|
| `task/PROBLEM.md` | what the solver sees |
| `environment/Dockerfile` | backrefs at commit `d365131`, plus `starting_state.patch`; git history removed; Unicode tables generated |
| `solution/reference.patch` | upstream `backrefs/` and `tools/unipropgen.py` at the base commit, against the starting source |
| `verifier/hidden/`, `verifier/hidden_tests.txt`, `verifier/run_hidden.sh` | upstream's test files at the base commit (three assertions relaxed, see NOTES); the 42 listed ids are run after regenerating the tables |
| `verifier/alt_fixes/` | a correct solution written differently; must pass |
| `verifier/wrong_fixes/` | eleven "all but one" solutions; must fail |
| `difficulty/` | the patches the one-shot attempts produced |
| `run.sh` | builds the image and checks all of the above |

## Running it

```bash
./run.sh
```

You need Docker. backrefs is MIT-licensed; the Dockerfile clones it from
GitHub. The Unicode data it needs is bundled in the repository.
