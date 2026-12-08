# pyparsing: grammars that misbehave on unusual input

The repository in `/workspace/repo` is [pyparsing](https://github.com/pyparsing/pyparsing),
the parser-combinator library that pip, matplotlib, httplib2 and many other
projects use to build parsers out of Python objects (`Word`, `QuotedString`,
`Each`, `ZeroOrMore`, ...), with named results in `ParseResults` and ready-made
expressions in `pyparsing.common`.

## What a user reported

> We parse a config format whose strings use C-style escapes:
>
> ```python
> >>> q = pp.QuotedString('"', esc_char='\\')
> >>> q.parse_string(r'"\x41é"')[0]
> 'x41u00e9'
> ```
>
> We expected `'Aé'`. The backslash is dropped and the escape is left as
> text.

## What we want

Fix that, and treat it as one example of a wider problem: pyparsing handles
rare but legitimate grammars and inputs in ways that don't match its
documentation or the conventions it follows. We want the following to hold
across the library:

1. **Strings are read as documented.** `QuotedString` and the built-in quoted
   string expressions decode every escape form they document (octal, `\x`,
   `\u`, ...), keep the quote delimiters exactly as given (whitespace
   included), and take time proportional to the input even when a quote is
   never closed.
2. **Repetition honours its bounds.** Every way of writing a bounded
   repetition (`expr[n, m]`, `ZeroOrMore`/`OneOrMore` and their limits, `Each`
   with repeated or optional members) matches at most and at least what was
   asked, works for any upper bound however large, keeps results names the
   way the corresponding single-element form does, and always terminates.
   `Word(..., max=n)` behaves the same whatever its character set contains.
3. **`ParseResults` behaves like a well-behaved Python container.** What a
   parse action returns is stored as returned, and arithmetic with other
   objects follows Python's operator protocol.
4. **Helpers and `pyparsing.common` do what they say.** `match_previous_expr`
   matches what the earlier expression actually matched, however it was
   built; `as_datetime` converts every valid timestamp exactly (fractions of a
   second included) and reports invalid ones as a proper `ParseException`;
   utilities that take a list of words accept any iterable.
5. **Output is safe to display.** Debug output and generated railroad-diagram
   HTML show the grammar and the input faithfully, whatever characters they
   contain.

Behaviour that has nothing to do with these points must not change. If an
existing test in `tests/` pins down a behaviour, keep it.

## Notes

- The test suite passes as it is (`python -m pytest tests examples/tiny/tests`).
  It doesn't cover these cases.
- Your changes are graded by hidden tests that use pyparsing's public API
  (the parser element classes, `ParseResults`, `pyparsing.common`,
  `pyparsing.util`, `set_debug`, and the railroad-diagram generator), run
  under each of the parser configurations `tests/test_unit.py` uses (packrat,
  left recursion, ...). A test that hangs counts as failed.
