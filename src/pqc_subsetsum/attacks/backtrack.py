"""Backtracking attack against the Merkle-Hellman cryptosystem."""

from pqc_subsetsum.crypto.models import PublicKey

from .models import AttackResult, AttackStatus


def backtracking_attack(
    pk: PublicKey,
    ciphertext: int,
    *,
    max_nodes: int = 1_000_000,
) -> AttackResult:
    """Recover a message using depth-first search with pruning."""
    if not isinstance(pk, PublicKey):
        raise TypeError("pk must be a PublicKey.")

    if type(ciphertext) is not int:
        raise TypeError("Ciphertext must be an integer.")

    if ciphertext < 0:
        raise ValueError("Ciphertext must be nonnegative.")

    if type(max_nodes) is not int:
        raise TypeError("max_nodes must be an integer.")

    if max_nodes <= 0:
        raise ValueError("max_nodes must be positive.")

    n = len(pk.weights)

    if ciphertext == 0:
        return AttackResult(
            AttackStatus.FOUND,
            message=(0,) * n,
            nodes_visited=1,
        )

    if ciphertext > sum(pk.weights):
        return AttackResult(
            AttackStatus.NO_SOLUTION,
            nodes_visited=1,
        )

    # Sort weights while preserving their original indices.
    ordered = sorted(
        enumerate(pk.weights),
        key=lambda item: item[1],
        reverse=True,
    )

    # Precompute the sum of all remaining weights.
    suffix_sums = [0] * (n + 1)

    for i in range(n - 1, -1, -1):
        suffix_sums[i] = suffix_sums[i + 1] + ordered[i][1]

    decisions = [0] * n

    # Each state contains depth, remaining target and last decision.
    stack = [(0, ciphertext, 0)]

    nodes_visited = 0

    while stack:
        if nodes_visited >= max_nodes:
            return AttackResult(
                AttackStatus.LIMIT_REACHED,
                nodes_visited=nodes_visited,
            )

        depth, remainder, decision = stack.pop()

        nodes_visited += 1

        if depth > 0:
            decisions[depth - 1] = decision

        # A valid solution has been found.
        if remainder == 0:
            message = [0] * n

            for i in range(depth):
                original_index = ordered[i][0]
                message[original_index] = decisions[i]

            return AttackResult(
                AttackStatus.FOUND,
                message=tuple(message),
                nodes_visited=nodes_visited,
            )

        # Prune infeasible branches.
        if remainder < 0 or depth == n or remainder > suffix_sums[depth]:
            continue

        weight = ordered[depth][1]

        # Exclusion branch.
        stack.append((depth + 1, remainder, 0))

        # Inclusion branch.
        stack.append((depth + 1, remainder - weight, 1))

    return AttackResult(
        AttackStatus.NO_SOLUTION,
        nodes_visited=nodes_visited,
    )
