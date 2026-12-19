# PyMdown Extensions: raw HTML read differently than a browser reads it

The repository is PyMdown Extensions, a set of Python-Markdown extensions.
Three of them rewrite the raw HTML in Markdown output with regular
expressions:

- **PathConverter** (`pymdownx.pathconverter`) makes relative `src` and `href`
  paths relative to a base path, or absolute.
- **B64** (`pymdownx.b64`) inlines local images in `<img src>` as base64
  `data:` URLs.
- **StripHTML** (`pymdownx.striphtml`) removes comments, `on*` JavaScript
  attributes and configured attributes.

All three share URL and HTML helpers in `pymdownx/util.py`. We use them on
content from many authors, and StripHTML is part of how we sanitize it. Every
case where these extensions read a tag differently from a browser is a bug,
and for StripHTML it can be a security bug. The report that started this:

```python
import markdown
md = markdown.Markdown(extensions=['pymdownx.striphtml'])
md.convert('<div><img src="a.png"/onerror="alert(1)"></div>')
# '<div><img src="a.png"/onerror="alert(1)"></div>'   a browser runs the onerror handler
```

Please fix this and the rest of the list below. The existing test suite must
keep passing, and the extensions' options and output style must stay as they
are.

## What should hold

**Reading tags (all three extensions).** Tags and their attributes are read
the way the HTML standard's tokenizer reads them:

- Tag and attribute names are matched without regard to ASCII case
  (`<IMG SRC=...>`, `ONCLICK`). Only ASCII letters fold: a tag name that only
  matches `script` or `style` through Unicode case folding is not that tag,
  and must not crash anything.
- Attributes can be separated by white space or `/`, and need no separator
  after a quoted value (`<img/src="a.png"/alt="x">`, `<img alt="x"src="a.png">`).
- Attribute names and unquoted values may contain any character that does not
  end them (`@click`, `x.y`, `[z]`, `` ` ``), and unquoted values work
  everywhere (`<img src=a.png alt=x>`).
- Text inside another attribute's value is never taken for an attribute
  (`alt=' src="x.png"'`). A value with an opening quote that is never closed
  is not a value, and a tag that is never closed is not a tag.
- An end tag is read with its attributes, as browsers read it, so a quote in
  an end tag does not change how what follows is read.
- The content of `script` and `style` elements, and of comments, is not
  markup. For PathConverter and B64, an unclosed `script`, `style` or comment
  runs to the end of the content, as in a browser, so nothing after it is
  converted. StripHTML errs on the side of safety instead: it leaves the
  unclosed comment or element itself alone (stripping the element's own
  attributes) and keeps processing what follows.
- Scanning is linear: long runs of white space in a tag, and unclosed
  comments, `script` or `style` elements, do not make processing slow.

**StripHTML.**

- Whatever the separators, `on*` attributes and configured attributes are
  removed, including attributes with no value. Removing an attribute never
  joins the attributes around it into one.
- With every option disabled, nothing is stripped and nothing crashes.

**PathConverter and B64.**

- Unquoted `src` (both) and `href` (PathConverter) values are converted.
  Converted values are written in double quotes and HTML-escaped (`&` is
  written as `&amp;`, and quotes are escaped so they cannot end the
  attribute).
- PathConverter converts the `src` and `href` of `script` and `style` tags,
  but not the content of those elements.
- Character references in attribute values are resolved as a browser
  resolves them in an attribute: a name without a semicolon is left alone
  when it is followed by `=` or an alphanumeric character. So
  `?a=1&region=us&copy=2` keeps its `region` and `copy` parameters (written
  `?a=1&amp;region=us&amp;copy=2` in the output), and references that stand
  for literal text in a query or fragment stay literal in the output.
- Links with a scheme but no network location (`magnet:?xt=...`, `sms:+123`,
  `xmpp:me@example.org`) are left alone, and so are links that start with
  `//`, even when a slash is written as a character reference (`&#47;/`).
- An empty query or fragment is kept (`page.html?`, `page.html#`), and so is
  the trailing slash of a directory link (`guide/?lang=en#intro`).

**`util.parse_url`.** It resolves character references the same way: as in
an attribute value, so `parse_url('a&region.png')` keeps the path
`a&region.png`, `a&copy.png` becomes `a©.png`, and `a?b&copy=2` has the query
`b&copy=2`. Existing calls keep working and it returns the same tuple.
