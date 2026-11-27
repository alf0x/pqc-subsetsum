"""Data models for the Merkle-Hellman cryptosystem."""

from dataclasses import dataclass
from typing import TypeAlias

from .number_theory import gcd
from .superincreasing import is_superincreasing


BitVector: TypeAlias = tuple[int, ...]


def _validate_integer_tuple(values: tuple[int, ...], name: str) -> None:
    """Ensure that a key sequence is a nonempty tuple of integers."""
    if not isinstance(values, tuple):
        raise TypeError(f"{name} must be a tuple.")

    if not values:
        raise ValueError(f"{name} must not be empty.")

    if any(type(value) is not int for value in values):
        raise TypeError(f"{name} must contain only integers.")


@dataclass(frozen=True, slots=True)
class PublicKey:
    """Public key containing the modularly transformed weights."""

    weights: tuple[int, ...]

    def __post_init__(self) -> None:
        _validate_integer_tuple(self.weights, "Public key weights")

        if any(weight <= 0 for weight in self.weights):
            raise ValueError("Public key weights must be positive.")


@dataclass(frozen=True, slots=True)
class PrivateKey:
    """Private key containing the superincreasing sequence and parameters."""

    sequence: tuple[int, ...]
    multiplier: int
    modulus: int

    def __post_init__(self) -> None:
        _validate_integer_tuple(self.sequence, "Private key sequence")

        if not is_superincreasing(self.sequence):
            raise ValueError("Private key sequence must be superincreasing.")

        if type(self.multiplier) is not int or type(self.modulus) is not int:
            raise TypeError("Multiplier and modulus must be integers.")

        if self.modulus <= sum(self.sequence):
            raise ValueError("Modulus must exceed the sum of the sequence.")

        if not 1 <= self.multiplier < self.modulus:
            raise ValueError("Multiplier must satisfy 1 <= W < Q.")

        if gcd(self.multiplier, self.modulus) != 1:
            raise ValueError("Multiplier and modulus must be coprime.")
