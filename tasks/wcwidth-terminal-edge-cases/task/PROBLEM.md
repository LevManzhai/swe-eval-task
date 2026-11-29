# wcwidth: text measured, clipped or wrapped wrongly for terminals

The repository in `/workspace/repo` is
[wcwidth](https://github.com/jquast/wcwidth), the library that prompt_toolkit,
rich, pip and many terminal applications use to work out how many cells a
string takes on a terminal, and to clip, pad and wrap text containing
escape sequences.

## What a user reported

> Our TUI wraps chat messages to the column width of a pane. When someone
> shrank the pane to one column, the app froze. It's stuck in
> `wcwidth.wrap()` on a message with a hyperlink around an emoji:
>
> ```python
> wcwidth.wrap('\x1b]8;;https://example.com\x07\U0001F600\x1b]8;;\x07', 1)
> ```

## What we want

Fix that, and treat it as one example of a wider problem: wcwidth gets rare
but valid input wrong in ways that don't match the standards it implements,
what a terminal actually shows, or the standard-library functions it is
modelled on. We want the following to hold across the library:

1. **Graphemes follow Unicode.** Grapheme clusters follow UAX #29 (every rule,
   whatever comes before the cluster), and finding them backwards gives the
   same boundaries as finding them forwards.
2. **Escape sequences are read as terminals read them.** ECMA-48 control
   sequences and the xterm, OSC 8 hyperlink and SGR conventions are
   recognised exactly: what a terminal would treat as one sequence is one
   sequence, malformed input is rejected or passed through rather than
   half-parsed, and the state wcwidth tracks (styles, colours in every form a
   terminal accepts, hyperlinks) is reproduced faithfully when wcwidth
   re-emits it.
3. **`clip()` shows what the terminal would show.** The result of clipping
   text to a window of columns, styles of each cell included, is what a
   terminal would display in those columns after printing the whole text,
   for every argument value. Text without cursor movement gives the same
   result whichever way wcwidth processes it.
4. **`wrap()` behaves like `textwrap.wrap()`, measured in cells.** It gives
   the same lines as the standard library for plain text, measures
   everything (break positions included) in terminal cells, keeps each
   line's styles and hyperlinks intact, and always finishes, for any width.
5. **The POSIX-style functions behave like POSIX.** `wcwidth()`, `wcswidth()`
   and `wcstwidth()` accept every argument their POSIX counterparts accept.

Behaviour that has nothing to do with these points must not change. If an
existing test in `tests/` pins down a behaviour, keep it.

## Notes

- The test suite passes as it is (`python -m pytest tests`). It doesn't cover
  these cases.
- wcwidth normally ships an optional C extension. It isn't part of this
  task and has been removed; the package runs on its pure-Python
  implementation.
- Your changes are graded by hidden tests that use wcwidth's public API
  (`width`, `wcswidth`, `wcstwidth`, `iter_graphemes`,
  `iter_graphemes_reverse`, `grapheme_boundary_before`, `clip`,
  `strip_sequences`, `propagate_sgr`, `wrap`, `HyperlinkParams`), and compare
  `clip()`'s internal code paths with each other.
