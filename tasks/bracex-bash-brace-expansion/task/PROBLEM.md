# bracex: brace expansion that disagrees with Bash 5.3

The repository is bracex, a small library that expands Bash-style braces
(`{a,b}`, `{1..10..2}`, `{a..z}`) for tools such as wcmatch. Its whole promise
is "the same result as Bash", and Bash 5.3 is the reference. We feed it
patterns from config files and user input, so it must also stay fast and
never crash on hostile patterns.

The report that started this:

```python
import bracex
bracex.expand('${x:-{a,b}}')
# ['${x:-a}', '${x:-b}']   Bash 5.3 prints: ${x:-{a,b}}
```

Please fix this and the rest of the list below. The existing test suite must
keep passing. `bracex.expand` and `bracex.iexpand` must keep their signatures,
and `str` and `bytes` patterns must behave the same.

## What should hold

**Parameter expansion.** `${` turns off brace expansion until its matching
`}`, as in Bash. Braces inside `${...}` are text, and a `}` that closes a
`${...}` never closes a surrounding brace group. So `x{${a,b},c}y` expands to
`x${a,b}y` and `xcy`.

**Escapes.** A trailing backslash with nothing left to escape is kept as text,
as Bash 5.3 does (`{a,b}\` gives `a\` and `b\`).

**Sequences.**

- A numeric or character sequence operand, and the step, may carry a unary
  `+` (`{+1..3}`, `{1..+3..2}`, `{a..e..+2}`), and expand like Bash,
  including Bash's zero-padding rule for signed operands.
- Only ASCII digits make a numeric sequence. Other Unicode digits keep the
  group literal.
- When the start, end, step, or the distance between start and end does not
  fit in a signed 64-bit integer, the group is kept literal, as in Bash.
  Integer ranges must be exact: no rounding through floats, no off-by-one in
  counting how many values a range produces.
- Large ranges are compared with the expansion limit using their exact size.

**Groups that are not valid expansions.**

A group whose first top-level `..` comes before any top-level comma, and that
is not a valid sequence, is handled the way Bash 5.3 does it:

- If it *starts like a sequence*, the whole group up to its closing `}` is
  kept as text and nested groups in it are not expanded. It starts like a
  sequence when the text before the first `..` begins with an optionally
  signed ASCII digit, or is a single ASCII letter; the text right after the
  `..` begins with an optionally signed ASCII digit, or is a single ASCII
  letter followed by `.` or the closing `}`; and both sides are of the same
  kind (number or letter). Only how the two sides *begin* matters:
  `{1..3{a,b}}` and `{1{a,b}..3}` both stay as text.
- Otherwise, only the opening `{` is treated as text and parsing restarts
  right after it (`{a..x{b}},}` gives `{a..xb}}` and `{a..x`).

Also:

- Rebuilding an unclosed or invalid group as text keeps every character:
  no commas dropped or added (`{a,{b}` stays `{a,{b}`).
- An empty `{}` right after a valid expansion is text.

**Limits and robustness.**

- No `RecursionError` and no quadratic or exponential running time, however
  many groups, alternatives, nested or abandoned sequence-like groups a
  pattern has. Patterns tens of thousands of characters long must finish in
  well under a second.
- When the number of results exceeds `limit`, the limit error is raised as
  soon as that is known, before the rest of the pattern is parsed.
- `iexpand` is lazy: it yields the first result without building every value
  of a group (a huge range must not be materialized first), even when the
  range has text or other groups around it.

The changelog in `docs/` describes the current behaviour; update it if you
like, but it is not checked.
