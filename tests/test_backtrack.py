"""Tests for the backtracking attack."""

from itertools import product
from random import Random

import pytest

from pqc_subsetsum.attacks.backtrack import backtracking_attack
from pqc_subsetsum.attacks.models import AttackStatus
from pqc_subsetsum.crypto import enc, gen
from pqc_subsetsum.crypto.models import PublicKey


@pytest.fixture
def public_key():
    return PublicKey(weights=(34, 38, 46, 15))


def test_known_ciphertext(public_key):
    result = backtracking_attack(public_key, 87)

    assert result.status == AttackStatus.FOUND
    assert result.message == (1, 1, 0, 1)
    assert result.nodes_visited == 16
    assert result.table_cells == 0


@pytest.mark.parametrize(
    "message",
    list(product((0, 1), repeat=4)),
)
def test_recover_all_messages(public_key, message):
    ciphertext = enc(public_key, message)

    result = backtracking_attack(public_key, ciphertext)

    assert result.status == AttackStatus.FOUND
    assert result.message == message


@pytest.mark.parametrize("ciphertext", [1, 14, 134])
def test_no_solution(public_key, ciphertext):
    result = backtracking_attack(public_key, ciphertext)

    assert result.status == AttackStatus.NO_SOLUTION
    assert result.message is None


def test_multiple_possible_solutions():
    pk = PublicKey(weights=(2, 2, 3))

    result = backtracking_attack(pk, 2)

    assert result.status == AttackStatus.FOUND
    assert enc(pk, result.message) == 2


def test_node_limit(public_key):
    result = backtracking_attack(
        public_key,
        87,
        max_nodes=1,
    )

    assert result.status == AttackStatus.LIMIT_REACHED
    assert result.message is None
    assert result.nodes_visited == 1


def test_exact_node_limit(public_key):
    unrestricted = backtracking_attack(public_key, 87)

    result = backtracking_attack(
        public_key,
        87,
        max_nodes=unrestricted.nodes_visited,
    )

    assert result.status == AttackStatus.FOUND
    assert result.message == (1, 1, 0, 1)
    assert result.nodes_visited == unrestricted.nodes_visited


def test_no_solution_at_exact_limit(public_key):
    unrestricted = backtracking_attack(public_key, 1)

    result = backtracking_attack(
        public_key,
        1,
        max_nodes=unrestricted.nodes_visited,
    )

    assert result.status == AttackStatus.NO_SOLUTION
    assert result == unrestricted


def test_zero_target(public_key):
    result = backtracking_attack(
        public_key,
        0,
        max_nodes=1,
    )

    assert result.status == AttackStatus.FOUND
    assert result.message == (0, 0, 0, 0)
    assert result.nodes_visited == 1


def test_target_exceeds_sum(public_key):
    result = backtracking_attack(public_key, 1000)

    assert result.status == AttackStatus.NO_SOLUTION
    assert result.nodes_visited == 1


def test_large_depth_without_recursion():
    pk = PublicKey(weights=(1,) * 1100)

    result = backtracking_attack(
        pk,
        1100,
        max_nodes=1101,
    )

    assert result.status == AttackStatus.FOUND
    assert result.message == (1,) * 1100
    assert result.nodes_visited == 1101


def test_attack_generated_key():
    pk, _ = gen(8, rng=Random(42))

    message = (1, 0, 1, 1, 0, 1, 0, 1)
    ciphertext = enc(pk, message)

    result = backtracking_attack(pk, ciphertext)

    assert result.status == AttackStatus.FOUND
    assert result.message == message


def test_against_exhaustive_search():
    pk = PublicKey(weights=(3, 4, 5, 6))

    possible_targets = {enc(pk, message) for message in product((0, 1), repeat=4)}

    for target in range(sum(pk.weights) + 2):
        result = backtracking_attack(pk, target)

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
        backtracking_attack(public_key, ciphertext)


@pytest.mark.parametrize("ciphertext", [-1, -47])
def test_negative_ciphertext(public_key, ciphertext):
    with pytest.raises(ValueError):
        backtracking_attack(public_key, ciphertext)


@pytest.mark.parametrize("max_nodes", [0, -1])
def test_invalid_node_limit(public_key, max_nodes):
    with pytest.raises(ValueError):
        backtracking_attack(
            public_key,
            87,
            max_nodes=max_nodes,
        )


@pytest.mark.parametrize(
    "max_nodes",
    [
        True,
        100.0,
        "100",
    ],
)
def test_invalid_node_limit_type(public_key, max_nodes):
    with pytest.raises(TypeError):
        backtracking_attack(
            public_key,
            87,
            max_nodes=max_nodes,
        )


def test_invalid_public_key_type():
    with pytest.raises(TypeError):
        backtracking_attack((34, 38, 46, 15), 87)
