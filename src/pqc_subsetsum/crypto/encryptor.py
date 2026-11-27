"""Encryption for the Merkle-Hellman cryptosystem."""

from .models import BitVector, PublicKey


def enc(pk: PublicKey, message: BitVector) -> int:
    """Encrypt a binary message using a Merkle-Hellman public key."""
    if not isinstance(pk, PublicKey):
        raise TypeError("pk must be a PublicKey.")

    if not isinstance(message, tuple):
        raise TypeError("Message must be a tuple.")

    if len(message) != len(pk.weights):
        raise ValueError("Message length must match the public key length.")

    ciphertext = 0

    for bit, weight in zip(message, pk.weights):
        if type(bit) is not int:
            raise TypeError("Message bits must be integers.")

        if bit not in (0, 1):
            raise ValueError("Message bits must be either 0 or 1.")

        if bit == 1:
            ciphertext += weight

    return ciphertext
