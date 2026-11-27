"""Educational Learning With Errors experiment."""

from dataclasses import dataclass
from enum import Enum
from math import isfinite, isqrt
from random import Random, SystemRandom

from pqc_subsetsum.crypto.number_theory import modular_inverse


Vector = tuple[int, ...]
Matrix = tuple[Vector, ...]


@dataclass(frozen=True, slots=True)
class LWEInstance:
    """An educational LWE instance with experimental ground truth."""

    matrix: Matrix
    secret: Vector
    errors: Vector
    modulus: int
    clean_observations: Vector
    observations: Vector


class LinearSystemStatus(str, Enum):
    """Possible outcomes of exact modular system resolution."""

    UNIQUE = "unique"
    INCONSISTENT = "inconsistent"
    UNDERDETERMINED = "underdetermined"


@dataclass(frozen=True, slots=True)
class LinearSystemResult:
    """Result of modular Gaussian elimination."""

    status: LinearSystemStatus
    solution: Vector | None = None
    rank: int = 0


def _validate_prime_modulus(modulus: int) -> None:
    """Validate the modulus for a small finite-field experiment."""
    if type(modulus) is not int:
        raise TypeError("Modulus must be an integer.")

    if modulus < 2 or any(
        modulus % divisor == 0 for divisor in range(2, isqrt(modulus) + 1)
    ):
        raise ValueError("Modulus must be prime.")


def generate_lwe_instance(
    n: int,
    sample_count: int,
    *,
    modulus: int = 257,
    sigma: float = 2.0,
    rng: Random | None = None,
) -> LWEInstance:
    """Generate clean and noisy modular linear observations."""
    if type(n) is not int or type(sample_count) is not int:
        raise TypeError("n and sample_count must be integers.")

    if n <= 0 or sample_count <= 0:
        raise ValueError("n and sample_count must be positive.")

    _validate_prime_modulus(modulus)

    if type(sigma) not in (int, float):
        raise TypeError("sigma must be numeric.")

    if not isfinite(sigma) or sigma < 0:
        raise ValueError("sigma must be finite and nonnegative.")

    source = rng if rng is not None else SystemRandom()

    secret = tuple(source.randrange(modulus) for _ in range(n))

    matrix = tuple(
        tuple(source.randrange(modulus) for _ in range(n)) for _ in range(sample_count)
    )

    errors = tuple(round(source.gauss(0, sigma)) for _ in range(sample_count))

    clean_observations = tuple(
        sum(a * s for a, s in zip(row, secret)) % modulus for row in matrix
    )

    observations = tuple((b + e) % modulus for b, e in zip(clean_observations, errors))

    return LWEInstance(
        matrix,
        secret,
        errors,
        modulus,
        clean_observations,
        observations,
    )


def solve_exact_system(
    matrix: Matrix,
    observations: Vector,
    modulus: int,
) -> LinearSystemResult:
    """Solve an exact modular linear system by Gaussian elimination."""
    _validate_prime_modulus(modulus)

    if not isinstance(matrix, tuple) or not isinstance(observations, tuple):
        raise TypeError("Matrix and observations must be tuples.")

    if not matrix:
        raise ValueError("Matrix must not be empty.")

    if any(not isinstance(row, tuple) for row in matrix):
        raise TypeError("Matrix rows must be tuples.")

    m, n = len(matrix), len(matrix[0])

    if n == 0 or any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be nonempty and rectangular.")

    if len(observations) != m:
        raise ValueError("Observations must match the number of rows.")

    if any(type(value) is not int for row in matrix for value in row) or any(
        type(value) is not int for value in observations
    ):
        raise TypeError("System entries must be integers.")

    augmented = [
        [value % modulus for value in row] + [b % modulus]
        for row, b in zip(matrix, observations)
    ]

    rank = 0
    pivot_columns = []

    for column in range(n):
        pivot = next(
            (i for i in range(rank, m) if augmented[i][column] != 0),
            None,
        )

        if pivot is None:
            continue

        augmented[rank], augmented[pivot] = (
            augmented[pivot],
            augmented[rank],
        )

        inverse = modular_inverse(
            augmented[rank][column],
            modulus,
        )

        augmented[rank] = [(value * inverse) % modulus for value in augmented[rank]]

        for i in range(m):
            if i == rank:
                continue

            factor = augmented[i][column]

            if factor != 0:
                augmented[i] = [
                    (x - factor * y) % modulus
                    for x, y in zip(
                        augmented[i],
                        augmented[rank],
                    )
                ]

        pivot_columns.append(column)
        rank += 1

        if rank == m:
            break

    for row in augmented:
        if all(value == 0 for value in row[:-1]) and row[-1] != 0:
            return LinearSystemResult(
                LinearSystemStatus.INCONSISTENT,
                rank=rank,
            )

    if rank < n:
        return LinearSystemResult(
            LinearSystemStatus.UNDERDETERMINED,
            rank=rank,
        )

    solution = [0] * n

    for i, column in enumerate(pivot_columns):
        solution[column] = augmented[i][-1]

    return LinearSystemResult(
        LinearSystemStatus.UNIQUE,
        solution=tuple(solution),
        rank=rank,
    )


def main() -> None:
    """Compare exact recovery with and without noise."""
    instance = generate_lwe_instance(
        4,
        16,
        modulus=257,
        sigma=2.0,
        rng=Random(42),
    )

    clean = solve_exact_system(
        instance.matrix,
        instance.clean_observations,
        instance.modulus,
    )

    noisy = solve_exact_system(
        instance.matrix,
        instance.observations,
        instance.modulus,
    )

    print("Learning With Errors demonstration")
    print(f"Original secret: {instance.secret}")
    print(f"Errors: {instance.errors}")
    print(f"Noiseless status: {clean.status.value}")
    print(f"Noiseless solution: {clean.solution}")
    print(f"Noisy status: {noisy.status.value}")
    print(f"Noisy solution: {noisy.solution}")


if __name__ == "__main__":
    main()
