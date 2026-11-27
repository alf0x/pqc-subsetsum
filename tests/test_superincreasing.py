"""Tests for superincreasing sequences and greedy resolution."""

from itertools import product
from random import Random

import pytest

from pqc_subsetsum.crypto.superincreasing import (
    generate_superincreasing,
    greedy,
    is_superincreasing,
)


@pytest.mark.parametrize(
    "sequence",
    [
        (1,),
        (2, 5, 11, 23),
        (1, 2, 4, 8),
        [1, 3, 7],
    ],
)
def test_valid_superincreasing_sequence(sequence):
    assert is_superincreasing(sequence)


@pytest.mark.parametrize(
    "sequence",
    [
        (),
        (0,),
        (-1,),
        (2, 4, 5),
        (2, 5, 7),
        (1, True),
        (2, 3.0),
    ],
)
def test_invalid_superincreasing_sequence(sequence):
    assert not is_superincreasing(sequence)


@pytest.mark.parametrize("n", [1, 8, 16, 32, 64, 128])
def test_generate_superincreasing(n):
    sequence = generate_superincreasing(n, rng=Random(42))

    assert len(sequence) == n
    assert isinstance(sequence, tuple)
    assert is_superincreasing(sequence)

    running_sum = 0

    for value in sequence:
        assert 1 <= value - running_sum <= 16
        running_sum += value


def test_reproducible_generation():
    first = generate_superincreasing(16, rng=Random(42))
    second = generate_superincreasing(16, rng=Random(42))

    assert first == second


def test_minimum_gap():
    sequence = generate_superincreasing(
        4,
        gap_max=1,
        rng=Random(42),
    )

    assert sequence == (1, 2, 4, 8)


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
        generate_superincreasing(n, gap_max=gap_max)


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
        generate_superincreasing(n, gap_max=gap_max)


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        (30, (1, 1, 0, 1)),
        (0, (0, 0, 0, 0)),
        (41, (1, 1, 1, 1)),
        (2, (1, 0, 0, 0)),
        (23, (0, 0, 0, 1)),
        (1, None),
        (42, None),
        (20, None),
    ],
)
def test_greedy(target, expected):
    sequence = (2, 5, 11, 23)

    assert greedy(sequence, target) == expected


def test_greedy_exhaustive():
    sequence = generate_superincreasing(8, rng=Random(42))

    solutions = {}

    for message in product((0, 1), repeat=len(sequence)):
        target = sum(weight * bit for weight, bit in zip(sequence, message))

        solutions[target] = message

    assert len(solutions) == 2 ** len(sequence)

    for target in range(sum(sequence) + 2):
        assert greedy(sequence, target) == solutions.get(target)


def test_greedy_negative_target():
    with pytest.raises(ValueError):
        greedy((2, 5, 11, 23), -1)


def test_greedy_invalid_target_type():
    with pytest.raises(TypeError):
        greedy((2, 5, 11, 23), 15.5)


def test_greedy_invalid_sequence():
    with pytest.raises(ValueError):
        greedy((2, 4, 5), 6)
