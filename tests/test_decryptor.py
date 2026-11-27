"""Tests for Merkle-Hellman decryption."""

import pytest

from pqc_subsetsum.crypto.decryptor import dec
from pqc_subsetsum.crypto.models import PrivateKey


@pytest.fixture
def private_key():
    return PrivateKey(
        sequence=(2, 5, 11, 23),
        multiplier=17,
        modulus=47,
    )


@pytest.mark.parametrize(
    ("ciphertext", "expected"),
    [
        (87, (1, 1, 0, 1)),
        (0, (0, 0, 0, 0)),
        (133, (1, 1, 1, 1)),
        (34, (1, 0, 0, 0)),
        (38, (0, 1, 0, 0)),
        (46, (0, 0, 1, 0)),
        (15, (0, 0, 0, 1)),
    ],
)
def test_decryption(private_key, ciphertext, expected):
    assert dec(private_key, ciphertext) == expected


@pytest.mark.parametrize("ciphertext", [17, 4])
def test_decryption_without_solution(private_key, ciphertext):
    assert dec(private_key, ciphertext) is None


@pytest.mark.parametrize(
    "ciphertext",
    [
        87 + 47,
        87 + 2 * 47,
    ],
)
def test_modular_equivalent_ciphertexts(private_key, ciphertext):
    assert dec(private_key, ciphertext) == (1, 1, 0, 1)


@pytest.mark.parametrize("ciphertext", [-1, -47])
def test_negative_ciphertext(private_key, ciphertext):
    with pytest.raises(ValueError):
        dec(private_key, ciphertext)


@pytest.mark.parametrize(
    "ciphertext",
    [
        True,
        87.0,
        "87",
        None,
    ],
)
def test_invalid_ciphertext_type(private_key, ciphertext):
    with pytest.raises(TypeError):
        dec(private_key, ciphertext)


def test_invalid_private_key_type():
    with pytest.raises(TypeError):
        dec((2, 5, 11, 23), 87)
