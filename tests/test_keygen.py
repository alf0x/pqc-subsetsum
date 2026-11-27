"""Tests for Merkle-Hellman key generation."""

from math import gcd as reference_gcd
from random import Random

import pytest

from pqc_subsetsum.crypto.keygen import gen
from pqc_subsetsum.crypto.models import PrivateKey, PublicKey
from pqc_subsetsum.crypto.superincreasing import is_superincreasing


@pytest.mark.parametrize("n", [1, 8, 16, 32, 64, 128])
def test_key_generation(n):
    pk, sk = gen(n, rng=Random(42))

    assert isinstance(pk, PublicKey)
    assert isinstance(sk, PrivateKey)

    assert len(pk.weights) == n
    assert len(sk.sequence) == n

    assert is_superincreasing(sk.sequence)

    sequence_sum = sum(sk.sequence)

    assert sequence_sum < sk.modulus <= 2 * sequence_sum
    assert 1 <= sk.multiplier < sk.modulus

    assert reference_gcd(sk.multiplier, sk.modulus) == 1

    expected_weights = tuple(
        (value * sk.multiplier) % sk.modulus for value in sk.sequence
    )

    assert pk.weights == expected_weights

    assert all(0 < weight < sk.modulus for weight in pk.weights)


@pytest.mark.parametrize("gap_max", [1, 4, 16, 256])
def test_key_generation_with_custom_gap(gap_max):
    _, sk = gen(
        16,
        gap_max=gap_max,
        rng=Random(42),
    )

    running_sum = 0

    for value in sk.sequence:
        assert 1 <= value - running_sum <= gap_max
        running_sum += value


def test_reproducible_key_generation():
    first = gen(32, rng=Random(42))
    second = gen(32, rng=Random(42))

    assert first == second


def test_minimum_key_size():
    pk, sk = gen(
        1,
        gap_max=1,
        rng=Random(42),
    )

    assert sk.sequence == (1,)
    assert sk.modulus == 2
    assert sk.multiplier == 1
    assert pk.weights == (1,)


def test_default_random_source():
    pk, sk = gen(8)

    assert len(pk.weights) == 8
    assert is_superincreasing(sk.sequence)
    assert reference_gcd(sk.multiplier, sk.modulus) == 1


@pytest.mark.parametrize(
    ("n", "gap_max"),
    [
        (0, 16),
        (-1, 16),
        (4, 0),
        (4, -1),
    ],
)
def test_invalid_generation_parameters(n, gap_max):
    with pytest.raises(ValueError):
        gen(n, gap_max=gap_max)


@pytest.mark.parametrize(
    ("n", "gap_max"),
    [
        (True, 16),
        (3.0, 16),
        (4, True),
        (4, 1.5),
    ],
)
def test_invalid_generation_types(n, gap_max):
    with pytest.raises(TypeError):
        gen(n, gap_max=gap_max)


def test_rejection_of_non_coprime_multiplier(monkeypatch):
    rng = Random(42)

    draws = iter([2, 3, 4, 5, 42, 14, 5])

    def scripted_randint(a, b):
        value = next(draws)
        assert a <= value <= b
        return value

    monkeypatch.setattr(rng, "randint", scripted_randint)

    pk, sk = gen(4, rng=rng)

    assert sk.sequence == (2, 5, 11, 23)
    assert sk.modulus == 42
    assert sk.multiplier == 5
    assert pk.weights == (10, 25, 13, 31)
