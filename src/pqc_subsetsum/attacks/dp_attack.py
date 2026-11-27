"""Dynamic programming attack against Merkle-Hellman."""

from pqc_subsetsum.crypto.models import PublicKey

from .models import AttackResult, AttackStatus


def dp_attack(
    pk: PublicKey,
    ciphertext: int,
    *,
    max_cells: int = 5_000_000,
) -> AttackResult:
    """Recover a message by solving Subset Sum using dynamic programming."""
    if not isinstance(pk, PublicKey):
        raise TypeError("pk must be a PublicKey.")

    if type(ciphertext) is not int:
        raise TypeError("Ciphertext must be an integer.")

    if ciphertext < 0:
        raise ValueError("Ciphertext must be nonnegative.")

    if type(max_cells) is not int:
        raise TypeError("max_cells must be an integer.")

    if max_cells <= 0:
        raise ValueError("max_cells must be positive.")

    weights = pk.weights
    n = len(weights)

    if ciphertext == 0:
        return AttackResult(
            AttackStatus.FOUND,
            message=(0,) * n,
        )

    if ciphertext > sum(weights):
        return AttackResult(AttackStatus.NO_SOLUTION)

    required_cells = (n + 1) * (ciphertext + 1)

    if required_cells > max_cells:
        return AttackResult(AttackStatus.LIMIT_REACHED)

    table = [bytearray(ciphertext + 1) for _ in range(n + 1)]

    table[0][0] = 1

    for i, weight in enumerate(weights, start=1):
        previous = table[i - 1]
        current = table[i]

        for total in range(ciphertext + 1):
            without_item = previous[total]

            with_item = total >= weight and previous[total - weight]

            current[total] = int(without_item or with_item)

    if not table[n][ciphertext]:
        return AttackResult(
            AttackStatus.NO_SOLUTION,
            table_cells=required_cells,
        )

    bits = [0] * n
    remainder = ciphertext

    for i in range(n, 0, -1):
        if not table[i - 1][remainder]:
            bits[i - 1] = 1
            remainder -= weights[i - 1]

    return AttackResult(
        AttackStatus.FOUND,
        message=tuple(bits),
        table_cells=required_cells,
    )
