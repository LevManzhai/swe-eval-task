# sqlparse: parsing and formatting break on unusual SQL

The repository in `/workspace/repo` is
[sqlparse](https://github.com/andialbrecht/sqlparse), the non-validating SQL
parser and formatter that Django, many database tools and the `sqlformat`
command use to split, parse, reindent and re-emit SQL.

## What a user reported

> We use `output_format='php'` to turn SQL from our query library into PHP
> snippets. One query compares a column with the literal `'$x'`, and the
> generated code is
>
> ```php
> $sql = "SELECT '$x' FROM t";
> ```
>
> PHP interpolates `$x` inside a double-quoted string, so the SQL that runs
> isn't the SQL we wrote.

## What we want

Fix that, and treat it as one example of a wider problem: sqlparse handles
rare but valid (or merely malformed) input in ways that are unsafe, slow or
inconsistent with what it documents. We want the following to hold across
the library:

1. **Generated code means the SQL it was given.** The `python` and `php`
   output formats produce source code whose string value is exactly the
   input SQL, whatever characters it contains, in the target language's
   string syntax.
2. **The lexer sees the SQL the way a database does.** Strings, comments
   and dollar-quoted literals are recognised where they actually start; a
   delimiter inside another construct doesn't open, close or pair with
   anything. Keywords are recognised as keywords wherever SQL allows them,
   including next to numbers and in less common statements, and keywords
   are case-insensitive everywhere they matter for grouping.
3. **Names are resolved fully.** Identifier helpers such as
   `get_real_name`, `get_parent_name` and `get_alias` give the right answer
   for names with any number of dotted parts.
4. **Malformed input never crashes the formatter.** `format()` with any
   option either formats the statement or raises sqlparse's own
   `SQLParseError` for input over its documented limits; it never raises
   `IndexError`, `ValueError` or similar from inside. Grouping keeps each
   group's own delimiters (brackets, `CASE`/`END`) in that group.
5. **Work grows linearly with input.** Lexing, grouping and formatting take
   time roughly proportional to the size of the SQL, whatever it contains:
   many unclosed quotes, comments or dollar-quotes, statements that are
   only comments, long lists, deep nesting.
6. **The command line never loses data.** `sqlformat` reports a statement
   it can't format like any other error and leaves the input and output
   files as they were.

Behaviour that has nothing to do with these points must not change. If an
existing test in `tests/` pins down a behaviour, keep it.

## Notes

- The test suite passes as it is (`python -m pytest tests`). It doesn't cover
  these cases.
- Your changes are graded by hidden tests that use sqlparse's public API
  (`sqlparse.parse`, `split`, `format`, `sqlparse.lexer.tokenize`, the token
  and identifier classes) and the `sqlformat` command (`sqlparse.cli.main`).
  Some hidden tests measure time, with limits several times what a linear
  implementation needs. The exact wording of error messages is not graded.
