# Python-Markdown: slow, crashing or wrong output on unusual documents

The repository in `/workspace/repo` is
[Python-Markdown](https://github.com/Python-Markdown/markdown), the Markdown
implementation behind MkDocs and many wikis, forums and static site
generators, together with its bundled extensions (`toc`, `footnotes`,
`tables`, `attr_list`, `fenced_code`, `codehilite`, `abbr`, `def_list`,
`admonition`, `legacy_attrs`, ...).

## What a user reported

> Our forum renders user posts with Python-Markdown. Someone posted a comment
> that was just a long run of `[` characters, about 20,000 of them, and the
> worker rendering it was busy for more than a minute:
>
> ```python
> markdown.markdown('[' * 20000)
> ```

## What we want

Fix that, and treat it as one example of a wider problem: Python-Markdown and
its extensions handle rare but valid (or merely malformed) input in ways
that are slow, crash, lose text or produce unsafe or wrong HTML. Many sites
render untrusted Markdown, so we want the following to hold across the
library and the bundled extensions:

1. **Rendering time grows linearly with the document.** No input makes
   the core or an extension take quadratic or worse time: many unclosed
   brackets, comments or attribute lists, long runs of a repeated
   character, many definitions, references or headers, long blocks.
2. **No input crashes the renderer.** Malformed or deeply nested input,
   and every attribute form the extensions themselves produce (including
   attributes without a value), render without an exception.
3. **Output is safe and well formed.** Everything taken from the document
   and written into HTML (attribute names and values, class names,
   language names, labels) is escaped or sanitised so it can't break out
   of its place in the markup. Attributes are written as the author gave
   them.
4. **Inline syntax follows the documented rules.** Emphasis, code spans,
   links and automatic links behave as the syntax documentation and
   CommonMark (where Python-Markdown follows it) describe; no text is ever
   dropped.
5. **Extensions only recognise their own syntax.** Each extension's syntax
   (definitions, footnotes, abbreviations, attribute lists, fenced blocks,
   tables) is matched exactly as its documentation describes, and nowhere
   else.

Behaviour that has nothing to do with these points must not change. If an
existing test in `tests/` pins down a behaviour, keep it.

## Notes

- The test suite passes as it is (`python -m unittest discover tests`). It
  doesn't cover these cases.
- Your changes are graded by hidden tests that render Markdown through the
  public API (`markdown.markdown`, `Markdown`, the extension classes) and
  compare the HTML. Some hidden tests measure time, with limits several times
  what a linear implementation needs.
