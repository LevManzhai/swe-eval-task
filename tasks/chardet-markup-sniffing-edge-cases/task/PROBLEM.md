# chardet: confident answers that are wrong, or unsafe to decode with

The repository in `/workspace/repo` is [chardet](https://github.com/chardet/chardet),
the character-encoding detector used by requests, pip and many other projects
(`chardet.detect`, `chardet.detect_all`, `UniversalDetector` and the
`chardetect` command). Detection runs as a pipeline of stages in
`src/chardet/pipeline/`: magic-number sniffing for binary formats, BOM and
UTF-16/32 checks, escape-based encodings (ISO-2022, HZ, UTF-7), a markup stage
that reads `<meta charset>`, `<?xml encoding?>` and PEP 263 declarations, UTF-8
validation, then statistical scoring.

## What a user reported

> We run chardet on pages and comments that users upload, then decode with the
> answer. This page has a declared windows-1252 charset, but chardet says
> Shift_JIS:
>
> ```python
> >>> page = (b'<html><head><meta name="description" content="<meta charset=shift_jis>">'
> ...         b'<meta charset="windows-1252"></head><body>'
> ...         b'<script>var q = "\x83\\"; alert(1)//";</script></body></html>')
> >>> chardet.detect(page)["encoding"]
> 'SHIFT_JIS'
> ```
>
> The description text came from a user. Under Shift_JIS, `\x83\` is one
> character, so the escaped quote closes the string and the rest of the
> user's text becomes script.

## What we want

Fix that, and treat it as one example of a wider problem: on inputs that are
rare but legitimate (or written by an attacker), chardet gives confident answers
that a browser or the relevant standard would not give. Sometimes the answer
even fails to decode the bytes it was asked about. We want the following to
hold:

1. **Markup declarations are read the way a browser's prescan reads them**
   (WHATWG "prescan a byte stream to determine its encoding").
   - Quoted attribute values, whether in a `<meta>` tag or in any other tag,
     are data. A `<`, `>` or `<meta ...>` inside one does not end the tag and
     is not a declaration.
   - When a `<meta>` tag repeats an attribute, only the first occurrence counts,
     even if it has no value or an empty value.
   - A comment never joins the pieces of a tag, an attribute name or a label
     into a declaration.
   - An XML declaration counts only at the start of the document. It may follow
     a BOM, whitespace or comments, but not a doctype, a tag or text. Anywhere
     else (in a script, an attribute or the body) it is content, and it never
     overrides the page's real `<meta>`.
   - A label is ignored when no browser would decode the page with it, or when
     the scan that found it contradicts it. UTF-7 and HZ-GB-2312 labels are
     ignored. So is an EBCDIC label read out of ASCII-compatible markup, in all
     three declaration forms. A real EBCDIC document still has its declaration
     honoured.
2. **Magic-number sniffing does not mistake text for binary.**
   - Some signatures are only 4 bytes or fewer and entirely printable ASCII
     (`MZ`, `BZh`, `ID3`, `OggS`, `fLaC`, `wOFF`, ...). A window that starts
     with one of these is binary only if one of its first 64 bytes is an ASCII
     control byte that text doesn't use (anything below 0x20 except tab, LF and
     CR, plus DEL). A window holding nothing but such a signature is text.
   - `BM` is a bitmap only when it is followed by a valid BMP header. Text that
     starts with "BM" is text. A TAR archive whose first member's name starts
     with "BM" is still a TAR.
3. **A UTF-8 or UTF-16 answer decodes what it was given.**
   - At the end of the window, the UTF-8 check tolerates only a cut-off final
     sequence that some continuation could still make valid (`C3`, `E3 81`,
     `F0 9F 92`, `ED 9F`). It does not tolerate one that no continuation can
     make valid (`F0 41`, `E3 FF`, `E0 80`, `F4 90`, the surrogate prefix
     `ED A0`..`ED BF`). That verdict must not depend on the Python
     implementation. Apart from this, the result stays exactly what
     `tests/utf8_oracle.py` gives.
   - BOM-less UTF-16 detection keeps the correct byte order when its sample, or
     the caller's input, ends between the two halves of a surrogate pair.
4. **UTF-7 is not read into ordinary ASCII text.**
   - A `+` that is part of an email sub-address (`dan+tag@example.com`) is not a
     UTF-7 shift. The local part is up to 64 bytes and the first domain label up
     to 63. The check takes bounded time per `+`, however long the window is.
   - A shifted run that decodes to a single character is UTF-7 only if that
     character is plausible in real text. Its script must be one of the
     Recommended Scripts of Unicode UAX #31 (or Common or Inherited). A Han or
     Hangul character must also be in one of GB 2312, Big5, JIS X 0208 or
     KS X 1001. Unassigned, private-use and noncharacter code points, ASCII,
     and conjoining Hangul jamo never qualify.
5. **The API and the CLI accept what they document.**
   - `no_match_encoding=None` and `empty_input_encoding=None` (in `detect`,
     `detect_all` and `UniversalDetector`) mean "no answer for this case".
     When that case is reached, the result is `encoding=None` at confidence
     0.0, with no warning. A non-string value in these options, or in
     `include_encodings` / `exclude_encodings`, raises the same `ValueError`
     ("Unknown encoding ... in <option>") as an unknown name.
   - `chardetect -` reads standard input, and `-` may appear among file
     operands. It is reported as `stdin`, under the same size limit and with the
     same error handling as a file, and stdin is not closed.

Behaviour that has nothing to do with these points must not change. If an
existing test in `tests/` pins down a behaviour, keep it.

## Notes

- The test suite passes as it is (`python -m pytest tests`). It doesn't cover
  these cases. The tests that need chardet's external test-data repository were
  removed, because there is no network access.
- Your changes are graded by hidden tests. They use the public API (`detect`,
  `detect_all`, `UniversalDetector`, the CLI's `main`), the stage functions
  (`iter_declarations` / `Declaration` in `chardet.pipeline.markup`,
  `detect_magic`, `detect_utf8`, `detect_utf1632_patterns`, `run_pipeline`,
  `detect_escape_encoding`), and the existing escape-stage helpers
  `_is_email_subaddress`, `_has_valid_utf7_sequences` and
  `_plausible_lone_unit` with their current signatures.
- Upstream data files bundled with the package (`_unicode_scripts.py` and the
  codecs in the standard library) contain everything you need. There is no
  network access.
