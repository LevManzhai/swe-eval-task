"""
Scaling checks written for this task.

Upstream checks these cases by counting internal calls with mocks. These tests
use public selectors only, and each test has a time limit: the reference needs a
fraction of a second for each of them, and the starting state needs many times
the limit, because matching takes time quadratic in the size of the document.
"""
import pytest
from bs4 import BeautifulSoup

import soupsieve as sv

DEPTH = 5000
SIBLINGS = 6000


@pytest.fixture(scope="module")
def nested():
    # `html.parser` nests each unclosed `li` inside the previous one.
    return BeautifulSoup('<ul>' + '<li>x' * DEPTH, 'html.parser')


@pytest.fixture(scope="module")
def distinct_siblings():
    return BeautifulSoup(
        '<div>' + ''.join(f'<x-{i}></x-{i}>' for i in range(SIBLINGS)) + '</div>', 'html.parser'
    )


@pytest.mark.timeout(5)
def test_lang_deeply_nested(nested):
    assert sv.select(':lang(en)', nested) == []


@pytest.mark.timeout(5)
def test_read_write_deeply_nested(nested):
    assert sv.select(':read-write', nested) == []


@pytest.mark.timeout(5)
def test_soup_contains_deeply_nested(nested):
    assert sv.select('li:-soup-contains("zzz")', nested) == []
    assert len(sv.select('li:-soup-contains("x")', nested)) == DEPTH


@pytest.mark.timeout(5)
def test_nth_of_type_many_distinct_types(distinct_siblings):
    # Every element is the first and the last of its type.
    assert len(sv.select(':nth-of-type(1)', distinct_siblings)) == SIBLINGS + 1
    assert len(sv.select(':nth-last-of-type(1)', distinct_siblings)) == SIBLINGS + 1
