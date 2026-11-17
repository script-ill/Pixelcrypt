# tests/unit/test_split.py
"""Shamir secret sharing round-trips."""
import os
import pytest
from pixelcrypt.operations.split import make_shares, combine_shares


@pytest.mark.parametrize("n,k", [(3, 2), (5, 3), (7, 7), (5, 1)])
def test_shamir_reconstruction(n, k):
    secret = os.urandom(64)
    shares = make_shares(secret, n, k)
    # any k-subset reconstructs
    subset = shares[:k]
    assert combine_shares(subset) == secret
    # fewer than k → garbage (should NOT equal secret)
    if k > 1:
        assert combine_shares(shares[:k - 1]) != secret


def test_share_indices():
    shares = make_shares(b"x", 5, 3)
    assert [s.index for s in shares] == [1, 2, 3, 4, 5]