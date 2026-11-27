"""Utilities for superincreasing sequences."""

from collections.abc import Sequence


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
