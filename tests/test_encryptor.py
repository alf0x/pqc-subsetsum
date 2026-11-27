"""Tests for Merkle-Hellman encryption."""

from itertools import product
from random import Random

import pytest

from pqc_subsetsum.crypto.encryptor import enc
from pqc_subsetsum.crypto.keygen import gen
from pqc_subsetsum.crypto.models import PublicKey


@pytest.fixture
def public_key():
    return PublicKey(weights=(34, 38, 46, 15))


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ((1, 1, 0, 1), 87),
        ((0, 0, 0, 0), 0),
        ((1, 1, 1, 1), 133),
        ((1, 0, 0, 0), 34),
        ((0, 1, 0, 0), 38),
        ((0, 0, 1, 0), 46),
        ((0, 0, 0, 1), 15),
    ],
)
def test_encryption(public_key, message, expected):
    assert enc(public_key, message) == expected


@pytest.mark.parametrize("n", [1, 8, 16, 32, 64, 128])
def test_encryption_with_generated_key(n):
    rng = Random(42)

    pk, _ = gen(n, rng=rng)

    message = tuple(rng.randint(0, 1) for _ in range(n))

    expected = sum(bit * weight for bit, weight in zip(message, pk.weights))

    assert enc(pk, message) == expected


def test_unique_ciphertexts(public_key):
    messages = product((0, 1), repeat=4)

    ciphertexts = {enc(public_key, message) for message in messages}

    assert len(ciphertexts) == 2**4


def test_deterministic_encryption(public_key):
    message = (1, 1, 0, 1)

    first = enc(public_key, message)
    second = enc(public_key, message)

    assert first == second


@pytest.mark.parametrize(
    "message",
    [
        (),
        (1, 0, 1),
        (1, 0, 1, 0, 1),
    ],
)
def test_invalid_message_length(public_key, message):
    with pytest.raises(ValueError):
        enc(public_key, message)


@pytest.mark.parametrize(
    "message",
    [
        (1, 2, 0, 1),
        (1, -1, 0, 1),
        (0, 0, 0, 3),
    ],
)
def test_invalid_bit_values(public_key, message):
    with pytest.raises(ValueError):
        enc(public_key, message)


@pytest.mark.parametrize(
    "message",
    [
        (True, 0, 0, 1),
        (1, 0.0, 0, 1),
        (1, "1", 0, 1),
    ],
)
def test_invalid_bit_types(public_key, message):
    with pytest.raises(TypeError):
        enc(public_key, message)


@pytest.mark.parametrize(
    "message",
    [
        [1, 1, 0, 1],
        "1101",
    ],
)
def test_invalid_message_type(public_key, message):
    with pytest.raises(TypeError):
        enc(public_key, message)


def test_invalid_public_key_type():
    with pytest.raises(TypeError):
        enc((34, 38, 46, 15), (1, 1, 0, 1))
