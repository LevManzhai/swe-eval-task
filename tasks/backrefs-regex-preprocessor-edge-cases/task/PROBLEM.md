# backrefs: Unicode properties, character sets and templates that go wrong

The repository is backrefs. It wraps Python's `re` (module `bre`) and the
third-party `regex` (module `bregex`), adding escapes such as `\p{...}`,
`\N{...}`, POSIX classes and case-changing replace templates. It works by
rewriting the pattern into one that `re` or `regex` understands. We use it to
compile patterns written by users, and have collected a list of reports where
the rewritten pattern means something other than what was written.

The report that started this:

```python
import re
from backrefs import bre

p = bre.compile(r'\P{Lu}', re.IGNORECASE)
[c for c in 'Aa1' if p.fullmatch(c)]
# ['A', 'a', '1']   expected: ['1']
```

Under `IGNORECASE`, `\p{Lu}` matches both `A` and `a`, so its negation should
match neither.

Please fix this and the rest of the list below. The existing test suite must
keep passing. The Unicode property tables in `backrefs/uniprops/unidata/` are
generated from `tools/unipropgen.py` and the bundled Unicode data:

```bash
python -c "import hatch_build; hatch_build.generate_unicode_table()"
```

Tables are regenerated this way before your work is checked, so changes to the
generator count.

## What should hold

**Negated properties and classes (`bre`).**

- A negated property or POSIX class (`\P{Lu}`, `\p{^Lu}`, `\PL`, `[[:^upper:]]`,
  or a positive one inside a negated set, such as `[^\p{Lu}]`) matches exactly
  the characters that its positive form does not match, under the same flags.
  That holds alone and inside character sets with other members, negated or
  not, with and without `IGNORECASE`, for `str` and `bytes`.
- A quantifier after such a set applies to the whole set:
  `bre.match(r'[^A\P{Lu}]+', 'BAAA')` matches `B`, and
  `bre.fullmatch(r'[^A\P{Lu}]+', 'BAAA')` is `None`.
- Inverse POSIX classes are the exact complement of the positive ones.
  `[[:digit:]]`, `[[:xdigit:]]`, `[[:alnum:]]` and `[[:punct:]]` follow the
  POSIX compatibility definitions, so their inverses must too. For example,
  `[[:digit:]]` does not match `٣`, so `[[:^digit:]]` must.

**Property names (`bre`).**

- The UTS #18 properties `Any`, `Assigned` and `ASCII` exist as binary
  properties (`\p{Any}`, `\P{Assigned}`, `\p{ASCII=No}`, `[[:^ascii:]]`).
  `Any` is every code point, even in ASCII mode. `Assigned` is everything that
  is not General Category `Cn`. `ASCII` keeps working as the alias of the
  `Basic_Latin` block, with the same characters.
- As UAX #44 allows, an initial `Is` may come before General Category values
  and property names (`\p{IsLu}`, `\p{gc=IsLu}`, `\p{IsGC=Lu}`,
  `\p{IsAlpha=Yes}`, `[[:IsLu:]]`).
- `L&`, the short form of `Cased_Letter` listed beside `LC`, works (`\p{L&}`).
- Negating a binary property that has a value works (`\P{Alpha=No}` is the
  same as `\p{Alpha}`).
- `\P{No_Block}` is the exact complement of `\p{No_Block}`, up to U+10FFFF.

**Character sets (`bre`).** A character set means what the same set means in
`re`, with the extra escapes expanded:

- A `-` right after a POSIX class or a property is a literal, not a range
  operator (`[[:blank:]-z]`). So is an escaped `\-`, wherever it is
  (`[\-\p{N}]`).
- `^` is only a negation when it is the first thing in the set. That still
  holds when what comes before it matches nothing, such as `\p{Han}` in a byte
  string (`[\p{Han}^a]`). A literal `^` right after the negating `^` works
  (`[^^]`).
- A short octal escape never merges with digits that follow it, including
  digits that come right after a property that matches nothing, or a property
  whose name starts with digits (`[\10\p{Nd}]` matches `\x08` and digits).
- In byte strings, ranges with a named character beyond the byte range follow
  Regex. A range that ends beyond `\xff` covers everything up to `\xff`. A range
  that starts beyond it matches nothing, or is an error if it is reversed. A
  `-` after such a range is a literal (`[-\N{SNOWMAN}-\N{SNOWFLAKE}-Z]`).

**Character sets (`bregex`).** `bregex` must find the end of a character set
exactly where Regex does, so what follows the set (`\R`, groups, verbose
comments, the rest of the pattern) is handled correctly. That includes POSIX
classes in byte strings and with qualified names or values
(`[[:script=latin:]]`), `]` right after a set operator in V1 (`[\w--]]`), and
`[^^]`.

**`\N{...}`.** The name of a named character sequence, such as
`\N{KEYCAP NUMBER SIGN}`, is not the name of a character. As in `re`, it is a
pattern error (the module's `PatternError`), never a `TypeError`: in `bre`
search patterns, and in replace templates of both modules.

**Replace templates.**

- Group names that are valid non-ASCII identifiers work in replace templates
  (`\g<café>`, and `{café}` with `FORMAT`). As `re` does since Python 3.12,
  `bre` still requires ASCII group names in byte strings.
- A null escape (`\0` or `\00`) at the very end of a template is a NUL
  character, not the start of a group reference.
- The methods of a compiled search object (`sub`, `subn`, `subf`, `subfn`)
  reject a compiled replace template made from a different search pattern with
  the same `ValueError` that the module-level functions raise, whatever the
  object's `auto_compile` setting.
