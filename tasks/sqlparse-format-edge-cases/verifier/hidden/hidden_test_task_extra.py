"""Extra hidden tests for the task, for fixes that upstream checked with
benchmark scripts (benchmarks/) rather than tests, and for the lexer pairing
fix. Inputs are the ones from upstream's benchmark scripts.

The time limits are several times what the reference solution needs on a
slow machine; the starting state needs ten to a hundred times longer.
"""

import time

import pytest

import sqlparse
from sqlparse import lexer, tokens as T


def _elapsed(func, arg):
    start = time.perf_counter()
    func(arg)
    return time.perf_counter() - start


def _tokenize(sql):
    return list(lexer.tokenize(sql))


def test_lexer_unclosed_dollar_quotes_linear():
    sql = ' '.join(f'$a{i}$x' for i in range(6000))
    assert _elapsed(_tokenize, sql) < 1.5


def test_lexer_unclosed_multiline_comments_linear():
    sql = ' '.join(f'/* unique{i} comment never closed' for i in range(4000))
    assert _elapsed(_tokenize, sql) < 1.5


def test_comment_only_statement_linear():
    sql = '-- c\n' * 4500
    assert _elapsed(sqlparse.parse, sql) < 1.5
    assert _elapsed(lambda s: sqlparse.format(s, strip_comments=True), sql) < 1.5


@pytest.mark.parametrize('sql', [
    'SELECT a FROM t WHERE (col1, col2) IN ('
    + ', '.join(f'({i}, {i * 2})' for i in range(1000)) + ')',
    'INSERT INTO t VALUES ' + ', '.join(f'({i})' for i in range(1950)),
], ids=['in-tuple-list', 'values-list'])
def test_reindent_long_lists_linear(sql):
    assert _elapsed(lambda s: sqlparse.format(s, reindent=True), sql) < 2.0


def _types(sql):
    return [(ttype, value) for ttype, value in lexer.tokenize(sql)
            if ttype is not T.Whitespace and ttype is not T.Newline]


def test_comment_opener_inside_string_does_not_pair():
    toks = _types("SELECT '/*' FROM t; /* c */ SELECT 1")
    assert (T.Comment.Multiline, '/* c */') in toks


def test_dollar_quote_inside_line_comment_does_not_pair():
    toks = _types('-- $$\nDO $$ BEGIN NULL; END $$;')
    assert (T.Literal, '$$ BEGIN NULL; END $$') in toks


def test_comment_closer_inside_string_does_not_pair():
    toks = _types("/* a */ SELECT '*/' FROM t /* b */")
    assert (T.Comment.Multiline, '/* a */') in toks
    assert (T.Comment.Multiline, '/* b */') in toks
