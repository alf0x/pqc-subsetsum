"""Integration tests for the Merkle-Hellman cryptosystem."""

from itertools import product
from random import Random

import pytest

from pqc_subsetsum.crypto import dec, enc, gen


@pytest.mark.parametrize("n", [1, 8, 16, 32, 64, 128])
def test_encryption_decryption_round_trip(n):
    rng = Random(42)

    pk, sk = gen(n, rng=rng)

    messages = [
        (0,) * n,
        (1,) * n,
    ]

    for _ in range(32):
        message = tuple(rng.randint(0, 1) for _ in range(n))

        messages.append(message)

    for message in messages:
        ciphertext = enc(pk, message)
        recovered_message = dec(sk, ciphertext)

        assert recovered_message == message


@pytest.mark.parametrize("n", [1, 4, 8])
def test_exhaustive_correctness(n):
    pk, sk = gen(n, rng=Random(42))

    ciphertexts = set()

    for message in product((0, 1), repeat=n):
        ciphertext = enc(pk, message)

        assert dec(sk, ciphertext) == message

        assert ciphertext not in ciphertexts

        ciphertexts.add(ciphertext)

    assert len(ciphertexts) == 2**n
