"""Tests for number-theoretic algorithms."""

from math import gcd as reference_gcd

import pytest

from pqc_subsetsum.crypto.number_theory import (
    extended_gcd,
    gcd,
    modular_inverse,
)


INTEGER_PAIRS = [
    (48, 18),
    (17, 47),
    (0, 5),
    (5, 0),
    (0, 0),
    (-48, 18),
    (48, -18),
    (-48, -18),
]


@pytest.mark.parametrize(("a", "b"), INTEGER_PAIRS)
def test_gcd(a, b):
    assert gcd(a, b) == reference_gcd(a, b)


@pytest.mark.parametrize(("a", "b"), INTEGER_PAIRS)
def test_extended_gcd(a, b):
    divisor, u, v = extended_gcd(a, b)

    assert divisor == reference_gcd(a, b)
    assert a * u + b * v == divisor


@pytest.mark.parametrize(
    ("value", "modulus", "expected"),
    [
        (17, 47, 36),
        (3, 11, 4),
        (10, 17, 12),
        (-3, 11, 7),
        (20, 7, 6),
        (1, 2, 1),
    ],
)
def test_modular_inverse(value, modulus, expected):
    inverse = modular_inverse(value, modulus)

    assert inverse == expected
    assert (value * inverse) % modulus == 1
    assert 0 <= inverse < modulus


@pytest.mark.parametrize(
    ("value", "modulus"),
    [
        (6, 9),
        (0, 7),
        (12, 8),
    ],
)
def test_nonexistent_modular_inverse(value, modulus):
    with pytest.raises(ValueError):
        modular_inverse(value, modulus)


@pytest.mark.parametrize("modulus", [1, 0, -5])
def test_invalid_modulus(modulus):
    with pytest.raises(ValueError):
        modular_inverse(3, modulus)


@pytest.mark.parametrize(
    "algorithm",
    [
        gcd,
        extended_gcd,
        modular_inverse,
    ],
)
@pytest.mark.parametrize(
    ("a", "b"),
    [
        (3.0, 7),
        (3, True),
    ],
)
def test_invalid_argument_types(algorithm, a, b):
    with pytest.raises(TypeError):
        algorithm(a, b)
