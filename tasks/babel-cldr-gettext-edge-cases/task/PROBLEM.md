# Babel: locale formatting, parsing and translation catalogs wrong at the edges

The repository in `/workspace/repo` is [Babel](https://github.com/python-babel/babel),
the internationalisation library behind Flask-Babel, Sphinx, Odoo and many
other projects: CLDR-based number, date and unit formatting, plural rules, and
gettext message catalogs and extraction (`pybabel`).

## What a user reported

> Our dashboard shows follower counts with `format_compact_decimal`. An account
> with 999,999 followers shows as **"1000K"**:
>
> ```python
> >>> format_compact_decimal(999999, locale='en_US')
> '1000K'
> >>> format_compact_decimal(999999, locale='en_US', format_type='long')
> '1000 thousand'
> ```

## What we want

Fix that, and treat it as one example of a wider problem: Babel handles rare
but valid input in ways that don't match the standards it implements (Unicode
UTS #35 and the CLDR data, GNU gettext's PO format, the source languages it
extracts messages from) or its own documentation. We want the following to
hold across the library:

1. **Formatting follows UTS #35 and CLDR.** Number, date, time, duration and
   unit formatting do what the specification says for each pattern field and
   each value, the displayed value included: what is shown, and the
   pattern and plural form chosen for it, belong to the number as it is
   displayed. Identifiers CLDR still accepts (deprecated ones included) work.
   Time zone and locale names fall back the way CLDR describes when the
   locale lacks a name.
2. **Parsing inverts formatting.** `parse_date` and `parse_time` read what the
   matching format produces, in every locale and clock convention. Input
   they can't turn into a valid value is reported with Babel's own
   `ParseError`, keeping the underlying error as its cause.
3. **Plural rules agree everywhere.** A plural rule gives the same category
   for the same number in Python and in every language Babel compiles it to,
   for every number CLDR allows.
4. **Catalogs follow GNU gettext.** Babel reads every PO header and file that
   GNU gettext tools write or leave as templates without crashing or
   misreading it, and reading and writing a catalog keeps its content
   (comments included). `Message` and `Catalog` objects behave like ordinary
   Python values: comparisons with any other object are well behaved,
   and two catalogs are identical only if every message, in every context,
   is.
5. **Extraction reads source the way the language does.** Strings are decoded
   the way JavaScript and Python decode them (every escape form, every
   declared source encoding), line numbers are right whatever the line
   endings, only text literals become messages, and a translation call is
   found wherever an expression can appear.
6. **Errors say what went wrong.** An error raised for a key the caller asked
   for names that key.

Behaviour that has nothing to do with these points must not change. If an
existing test in `tests/` pins down a behaviour, keep it.

## Notes

- The test suite passes as it is (`python -m pytest tests`). It doesn't cover
  these cases.
- The CLDR data files (`babel/global.dat`, `babel/locale-data/`) are already
  generated; you don't need to regenerate them.
- Your changes are graded by hidden tests that use Babel's public API
  (`babel.numbers`, `babel.dates`, `babel.units`, `babel.plural`,
  `babel.messages` catalogs, PO reading and writing, and extraction), plus the
  JavaScript lexer's string decoding (`babel.messages.jslexer._unquote_string`).
  The exact wording of error messages is not graded.
