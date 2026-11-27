"""Decryption for the Merkle-Hellman cryptosystem."""

from .models import BitVector, PrivateKey
from .number_theory import modular_inverse
from .superincreasing import greedy


def dec(sk: PrivateKey, ciphertext: int) -> BitVector | None:
    """Decrypt a ciphertext using a Merkle-Hellman private key."""
    if not isinstance(sk, PrivateKey):
        raise TypeError("sk must be a PrivateKey.")

    if type(ciphertext) is not int:
        raise TypeError("Ciphertext must be an integer.")

    if ciphertext < 0:
        raise ValueError("Ciphertext must be nonnegative.")

    inverse = modular_inverse(
        sk.multiplier,
        sk.modulus,
    )

    target = (ciphertext * inverse) % sk.modulus

    return greedy(sk.sequence, target)
