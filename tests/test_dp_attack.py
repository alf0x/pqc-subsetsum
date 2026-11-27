"""Tests for the dynamic programming attack."""

from itertools import product
from random import Random

import pytest

from pqc_subsetsum.attacks.dp_attack import dp_attack
from pqc_subsetsum.attacks.models import AttackStatus
from pqc_subsetsum.crypto import enc, gen
from pqc_subsetsum.crypto.models import PublicKey


@pytest.fixture
def public_key():
    return PublicKey(weights=(34, 38, 46, 15))


def test_known_ciphertext(public_key):
    result = dp_attack(public_key, 87)

    assert result.status == AttackStatus.FOUND
    assert result.message == (1, 1, 0, 1)
    assert result.table_cells == 440


@pytest.mark.parametrize(
    "message",
    list(product((0, 1), repeat=4)),
)
def test_recover_all_messages(public_key, message):
    ciphertext = enc(public_key, message)

    result = dp_attack(public_key, ciphertext)

    assert result.status == AttackStatus.FOUND
    assert result.message == message


@pytest.mark.parametrize("ciphertext", [1, 14, 134])
def test_no_solution(public_key, ciphertext):
    result = dp_attack(public_key, ciphertext)

    assert result.status == AttackStatus.NO_SOLUTION
    assert result.message is None


def test_multiple_possible_solutions():
    pk = PublicKey(weights=(2, 2, 3))

    result = dp_attack(pk, 2)

    assert result.status == AttackStatus.FOUND
    assert enc(pk, result.message) == 2


def test_limit_reached(public_key):
    result = dp_attack(
        public_key,
        87,
        max_cells=439,
    )

    assert result.status == AttackStatus.LIMIT_REACHED
    assert result.message is None
    assert result.table_cells == 0


def test_exact_cell_limit(public_key):
    result = dp_attack(
        public_key,
        87,
        max_cells=440,
    )

    assert result.status == AttackStatus.FOUND
    assert result.table_cells == 440


def test_large_target_limit():
    pk = PublicKey(weights=(2**60, 2**61))

    result = dp_attack(pk, 2**60)

    assert result.status == AttackStatus.LIMIT_REACHED
    assert result.table_cells == 0


def test_zero_target_without_table(public_key):
    result = dp_attack(
        public_key,
        0,
        max_cells=1,
    )

    assert result.status == AttackStatus.FOUND
    assert result.message == (0, 0, 0, 0)
    assert result.table_cells == 0


def test_attack_generated_key():
    rng = Random(42)

    pk, _ = gen(8, rng=rng)

    message = (1, 0, 1, 1, 0, 1, 0, 1)
    ciphertext = enc(pk, message)

    result = dp_attack(pk, ciphertext)

    assert result.status == AttackStatus.FOUND
    assert result.message == message


def test_against_exhaustive_search():
    pk = PublicKey(weights=(3, 4, 5, 6))

    possible_targets = {enc(pk, message) for message in product((0, 1), repeat=4)}

    for target in range(sum(pk.weights) + 2):
        result = dp_attack(pk, target)

        if target in possible_targets:
            assert result.status == AttackStatus.FOUND
            assert enc(pk, result.message) == target
        else:
            assert result.status == AttackStatus.NO_SOLUTION


@pytest.mark.parametrize(
    "ciphertext",
    [
        True,
        87.0,
        "87",
        None,
    ],
)
def test_invalid_ciphertext_type(public_key, ciphertext):
    with pytest.raises(TypeError):
        dp_attack(public_key, ciphertext)


@pytest.mark.parametrize("ciphertext", [-1, -47])
def test_negative_ciphertext(public_key, ciphertext):
    with pytest.raises(ValueError):
        dp_attack(public_key, ciphertext)


@pytest.mark.parametrize("max_cells", [0, -1])
def test_invalid_cell_limit(public_key, max_cells):
    with pytest.raises(ValueError):
        dp_attack(
            public_key,
            87,
            max_cells=max_cells,
        )


@pytest.mark.parametrize(
    "max_cells",
    [
        True,
        100.0,
        "100",
    ],
)
def test_invalid_cell_limit_type(public_key, max_cells):
    with pytest.raises(TypeError):
        dp_attack(
            public_key,
            87,
            max_cells=max_cells,
        )


def test_invalid_public_key_type():
    with pytest.raises(TypeError):
        dp_attack((34, 38, 46, 15), 87)
