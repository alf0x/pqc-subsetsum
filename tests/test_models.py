"""Tests for the cryptographic data models."""

from dataclasses import FrozenInstanceError

import pytest

from pqc_subsetsum.crypto.models import PrivateKey, PublicKey


def test_valid_public_key():
    pk = PublicKey(weights=(34, 38, 46, 15))

    assert pk.weights == (34, 38, 46, 15)


def test_valid_private_key():
    sk = PrivateKey(
        sequence=(2, 5, 11, 23),
        multiplier=17,
        modulus=47,
    )

    assert sk.sequence == (2, 5, 11, 23)
    assert sk.multiplier == 17
    assert sk.modulus == 47


@pytest.mark.parametrize(
    "weights",
    [
        (),
        (1, 0),
        (-1, 2),
    ],
)
def test_invalid_public_key_weights(weights):
    with pytest.raises(ValueError):
        PublicKey(weights=weights)


@pytest.mark.parametrize(
    "weights",
    [
        [1, 2],
        (1, 2.0),
        (True, 2),
    ],
)
def test_invalid_public_key_types(weights):
    with pytest.raises(TypeError):
        PublicKey(weights=weights)


@pytest.mark.parametrize(
    "sequence",
    [
        (),
        (2, 5, 7, 23),
        (0, 2),
        (-1, 2),
    ],
)
def test_invalid_private_key_sequence(sequence):
    with pytest.raises(ValueError):
        PrivateKey(
            sequence=sequence,
            multiplier=17,
            modulus=47,
        )


@pytest.mark.parametrize(
    ("multiplier", "modulus"),
    [
        (17, 41),
        (0, 47),
        (47, 47),
        (14, 42),
    ],
)
def test_invalid_private_key_parameters(multiplier, modulus):
    with pytest.raises(ValueError):
        PrivateKey(
            sequence=(2, 5, 11, 23),
            multiplier=multiplier,
            modulus=modulus,
        )


def test_invalid_private_key_parameter_type():
    with pytest.raises(TypeError):
        PrivateKey(
            sequence=(2, 5, 11, 23),
            multiplier=17.0,
            modulus=47,
        )


def test_public_key_is_immutable():
    pk = PublicKey(weights=(34, 38, 46, 15))

    with pytest.raises(FrozenInstanceError):
        pk.weights = (1, 2, 3, 4)
