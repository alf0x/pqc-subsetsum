"""Key generation for the Merkle-Hellman cryptosystem."""

from random import Random, SystemRandom

from .models import PrivateKey, PublicKey
from .number_theory import gcd
from .superincreasing import generate_superincreasing


def gen(
    n: int,
    *,
    gap_max: int = 16,
    rng: Random | None = None,
) -> tuple[PublicKey, PrivateKey]:
    """Generate a Merkle-Hellman public and private key pair."""
    source = rng if rng is not None else SystemRandom()

    sequence = generate_superincreasing(
        n,
        gap_max=gap_max,
        rng=source,
    )

    sequence_sum = sum(sequence)

    modulus = source.randint(
        sequence_sum + 1,
        2 * sequence_sum,
    )

    multiplier = source.randint(1, modulus - 1)

    while gcd(multiplier, modulus) != 1:
        multiplier = source.randint(1, modulus - 1)

    weights = tuple((value * multiplier) % modulus for value in sequence)

    pk = PublicKey(weights=weights)

    sk = PrivateKey(
        sequence=sequence,
        multiplier=multiplier,
        modulus=modulus,
    )

    return pk, sk
