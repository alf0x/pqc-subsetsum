"""Utilities for superincreasing sequences."""

from collections.abc import Sequence
from random import Random, SystemRandom


def is_superincreasing(sequence: Sequence[int]) -> bool:
    """Return whether sequence is nonempty, positive and superincreasing."""
    if not sequence:
        return False

    running_sum = 0

    for value in sequence:
        if type(value) is not int or value <= running_sum:
            return False

        running_sum += value

    return True


def generate_superincreasing(
    n: int,
    *,
    gap_max: int = 16,
    rng: Random | None = None,
) -> tuple[int, ...]:
    """Generate a superincreasing sequence of n positive integers."""
    if type(n) is not int or type(gap_max) is not int:
        raise TypeError("n and gap_max must be integers.")

    if n <= 0 or gap_max <= 0:
        raise ValueError("n and gap_max must be positive.")

    source = rng if rng is not None else SystemRandom()

    sequence: list[int] = []
    running_sum = 0

    for _ in range(n):
        gap = source.randint(1, gap_max)
        value = running_sum + gap

        sequence.append(value)
        running_sum += value

    return tuple(sequence)


def greedy(
    sequence: Sequence[int],
    target: int,
) -> tuple[int, ...] | None:
    """Solve Subset Sum for a superincreasing sequence, if possible."""
    if type(target) is not int:
        raise TypeError("Target must be an integer.")

    if target < 0:
        raise ValueError("Target must be nonnegative.")

    if not is_superincreasing(sequence):
        raise ValueError("Sequence must be superincreasing.")

    bits = [0] * len(sequence)
    remainder = target

    for index in range(len(sequence) - 1, -1, -1):
        value = sequence[index]

        if value <= remainder:
            bits[index] = 1
            remainder -= value

    if remainder != 0:
        return None

    return tuple(bits)
