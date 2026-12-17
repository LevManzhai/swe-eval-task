"""Scaling checks for abandoned sequence-like groups."""
import pytest

import bracex


@pytest.mark.timeout(10)
@pytest.mark.parametrize('n', [4000, 16000])
def test_abandoned_sequence_like_groups_stay_literal(n):
    """Nested groups that look like sequences but never close stay literal, without recursion errors."""

    pattern = '{x..' * n + '}' * n
    assert bracex.expand(pattern) == [pattern]
    assert bracex.expand(pattern.encode('ascii')) == [pattern.encode('ascii')]
