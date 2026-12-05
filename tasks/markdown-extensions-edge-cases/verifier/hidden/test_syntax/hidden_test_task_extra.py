"""
Extra hidden tests for the task: upstream's performance tests for these fixes
with larger inputs, plus a time limit. At upstream's sizes the slow code
finishes in under a second, so only the output was checked; at these sizes
the reference needs well under a second and the quadratic code ten seconds or
more. The limits are several times what the reference needs on a slow machine.
"""

import time

import markdown
from markdown.extensions.codehilite import CodeHilite
from markdown.test_tools import TestCase


class TestScaling(TestCase):

    def assertRendersWithin(self, source, expected, seconds, **kwargs):
        start = time.perf_counter()
        output = markdown.markdown(source, **kwargs)
        elapsed = time.perf_counter() - start
        self.assertEqual(output, expected)
        self.assertLess(elapsed, seconds, f'rendering took {elapsed:.2f}s')

    def test_tables_many_lines_in_one_block(self):
        count = 20000
        self.assertRendersWithin(
            '# Header\n' * count,
            '<h1>Header</h1>\n' * (count - 1) + '<h1>Header</h1>',
            4.0,
            extensions=['tables'],
        )

    def test_admonition_many_lines_in_one_block(self):
        count = 12000
        self.assertRendersWithin(
            '# Header\n' * count,
            '<h1>Header</h1>\n' * (count - 1) + '<h1>Header</h1>',
            4.0,
            extensions=['admonition'],
        )

    def test_many_setext_headers_in_one_block(self):
        count = 8000
        self.assertRendersWithin(
            'Header\n------\n' * count,
            '<h2>Header</h2>\n' * (count - 1) + '<h2>Header</h2>',
            4.0,
        )

    def test_attr_list_unclosed_curly_with_long_run_of_spaces(self):
        text = 'foo\n{a' + (' ' * 200000)
        self.assertRendersWithin(text, f'<p>{text}</p>', 4.0, extensions=['attr_list'])

    def test_many_duplicate_footnote_references(self):
        count = 8000
        start = time.perf_counter()
        output = markdown.markdown('[^a]' * count + '\n\n[^a]: A footnote.',
                                   extensions=['footnotes'])
        elapsed = time.perf_counter() - start
        # every reference gets its own id
        self.assertEqual(output.count('id="fnref'), count)
        self.assertEqual(len(set(output.split('id="fnref')[1:])), count)
        self.assertLess(elapsed, 4.0, f'rendering took {elapsed:.2f}s')

    def test_long_run_of_hashes_not_at_end(self):
        hashes = '#' * 40000
        self.assertRendersWithin(
            '# ' + hashes + 'x',
            '<h1>' + hashes + 'x</h1>',
            4.0,
        )


class TestCodeHiliteWithoutPygments(TestCase):
    """Upstream's check, from a test class that is skipped unless one exact
    Pygments version is installed; this one does not need Pygments."""

    def test_codehilite_lang_escaped(self):
        expected = (
            '<pre class="codehilite"><code class="language-&quot;&gt;&lt;script&gt;">text\n'
            '</code></pre>'
        )
        self.assertEqual(CodeHilite('text', lang='"><script>', use_pygments=False).hilite().strip(), expected)
