# Soup Sieve: selectors that disagree with the CSS and HTML specifications

The repository is Soup Sieve, the CSS selector engine behind Beautiful Soup's
`select()`. We use it to scrape and filter untrusted HTML and XML. Over the past
weeks we have collected a stack of reports where it gives a different answer
than the specifications it implements (CSS Syntax Level 3, Selectors Level 4,
and the HTML Living Standard). Browsers are a good second opinion where the
specifications leave room.

The report that started this: on an SVG document parsed with `html5lib`,

```python
import soupsieve as sv
from bs4 import BeautifulSoup

soup = BeautifulSoup('<svg><linearGradient id="g"/></svg>', 'html5lib')
sv.select('lineargradient', soup)   # matches; a browser matches nothing
```

Only HTML elements in HTML documents get case-insensitive names. That holds for
element names and for attribute names: on SVG and MathML elements in an HTML
document, the name must match exactly. A document parsed without namespaces,
such as with `html.parser`, only has HTML elements.

Please fix this and the rest of the list below. The existing test suite must
keep passing.

## What should hold

**Parsing selectors (CSS Syntax).**

- Escapes are resolved as CSS Syntax says, everywhere they can appear:
  identifiers, quoted strings, the values of `:lang()` and
  `:-soup-contains()`, custom selector names, and the names given to
  `ignore`. That includes uppercase hex digits, the single white space a hex
  escape consumes (a newline counts), a comment right after a hex escape, and
  an escaped newline in a quoted string, which is a line continuation. A `\`
  before a newline outside a quoted string is a syntax error.
- Comments act like white space wherever white space may appear, and a comment
  never joins or splits parts of a compound selector. In
  `:nth-child(An+B of S)`, `of` can be separated by comments, and `S` doesn't
  need white space before it when it starts with a symbol such as `.`, `#`,
  `[`, `:` or `*`.
- All at-rules, in any case and however they are spelled, raise
  `NotImplementedError`.
- The case flag of an attribute selector is ASCII `i` or `s`, in either case.
  Anything else is a `SelectorSyntaxError`.
- `An+B` values of any size work and match the right elements. A value too
  long for Python to convert is a `SelectorSyntaxError`.

**Attribute selectors.**

- `[*|attr]` means the attribute in any namespace, including no namespace.
  When an element has several such attributes, `[*|attr=value]` matches if
  any of them has the value, and `[*|attr!=value]` only if none of them does.
- A trailing newline in an attribute value is part of the value. For example,
  `[type=hidden]` does not match `type="hidden&#10;"`.

**Pseudo-classes (HTML).**

- `:lang()` follows HTML and BCP 47 / RFC 4647 extended filtering:
  - ill-formed tags and ranges match nothing;
  - wildcards after the first subtag are ignored;
  - `:lang('')` matches every element without language information.
  - The `content-language` pragma is processed as HTML specifies. The last
    such `meta` in the `head` wins, only HTML `meta` elements count, and a
    nested `html` element's `head` is found too.
- `:defined` follows HTML's definition of valid custom element names, in HTML
  and in XHTML documents. Names reserved by HTML are not custom elements, and
  XHTML uses the element's namespace rather than its prefix.
- Only `input` elements are in a radio button group (`:checked`,
  `:indeterminate`).
- `:in-range` and `:out-of-range` follow HTML constraint validation:
  - elements barred from validation (disabled, readonly, inside a `datalist`)
    match neither;
  - `range` inputs clamp their value;
  - numbers are HTML floating-point numbers;
  - dates beyond the largest one that browsers accept are invalid.
- `:placeholder-shown` sanitizes the input's value as HTML does before
  deciding whether it is empty.
- `:root` treats only HTML white space as white space.
- `:-soup-contains-own()` searches each run of an element's own text that no
  element breaks up. Comments and other non-text nodes do not split a run.
- With `NOCACHE`, matching sees changes made to the tree during a lazy
  `iselect()`.

**API.**

- Passing `ignore` or `max_selectors` together with an already compiled
  pattern raises `ValueError`, as `flags`, `namespaces` and `custom` already
  do. `None` means "not given" for both. The default limit is the same as not
  giving one, and a compiled pattern is cached under the same key either way.
- `ignore` disallows a pseudo-class however its name is written, with escapes
  or in any case.
- `CustomSelectors` handles names the way the selector parser does:
  - it replaces null characters;
  - it validates the name before resolving escapes;
  - the leading dashes of a custom selector can be escaped where it is used;
  - a name ending in a newline is invalid.
  - Equal mappings compare and hash alike, whatever selector limit they were
    built with.

**Scaling.** Matching should stay linear in practice on deeply nested documents
and on documents with thousands of siblings of distinct tag names. This applies
to `:lang()`, `:read-write`, `:-soup-contains()` and the `of-type` selectors.

## Notes

- The public API is `soupsieve` (`compile`, `select`, `match`, `filter`,
  `closest`, `escape`, `CustomSelectors`, the flags) and the behaviour of
  selectors on Beautiful Soup trees. That is what will be checked.
- Error types matter (`SelectorSyntaxError`, `ValueError`,
  `NotImplementedError`), but message wording does not.
- `lxml`, `html5lib` and `html.parser` are installed. The test suite covers HTML,
  XHTML and XML documents.
