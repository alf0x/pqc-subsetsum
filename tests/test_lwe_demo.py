"""Tests for the educational LWE experiment."""

from random import Random

import pytest

from pqc_subsetsum.attacks.lwe_demo import (
    LinearSystemStatus,
    generate_lwe_instance,
    solve_exact_system,
)


@pytest.mark.parametrize(
    ("n", "sample_count"),
    [
        (1, 4),
        (2, 8),
        (4, 12),
        (8, 24),
    ],
)
def test_lwe_generation(n, sample_count):
    instance = generate_lwe_instance(
        n,
        sample_count,
        rng=Random(42),
    )

    assert len(instance.secret) == n
    assert len(instance.matrix) == sample_count
    assert len(instance.errors) == sample_count
    assert len(instance.observations) == sample_count

    for row, error, clean, observed in zip(
        instance.matrix,
        instance.errors,
        instance.clean_observations,
        instance.observations,
    ):
        assert len(row) == n

        expected = sum(a * s for a, s in zip(row, instance.secret)) % instance.modulus

        assert clean == expected
        assert observed == (expected + error) % instance.modulus


def test_noiseless_generation():
    instance = generate_lwe_instance(
        4,
        16,
        sigma=0,
        rng=Random(42),
    )

    assert instance.errors == (0,) * 16

    assert instance.observations == instance.clean_observations

    result = solve_exact_system(
        instance.matrix,
        instance.observations,
        instance.modulus,
    )

    assert result.status == LinearSystemStatus.UNIQUE
    assert result.solution == instance.secret


def test_reproducible_generation():
    first = generate_lwe_instance(4, 16, rng=Random(42))
    second = generate_lwe_instance(4, 16, rng=Random(42))

    assert first == second


def test_noisy_generated_instance():
    instance = generate_lwe_instance(
        4,
        16,
        sigma=2,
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

    assert any(instance.errors)
    assert clean.solution == instance.secret
    assert noisy.status == LinearSystemStatus.INCONSISTENT


@pytest.mark.parametrize(
    ("matrix", "observations", "status", "solution", "rank"),
    [
        (
            ((1, 0), (0, 1), (1, 1)),
            (3, 5, 8),
            LinearSystemStatus.UNIQUE,
            (3, 5),
            2,
        ),
        (
            ((1, 0), (0, 1), (1, 1)),
            (3, 5, 9),
            LinearSystemStatus.INCONSISTENT,
            None,
            2,
        ),
        (
            ((1, 0), (0, 1), (1, 1)),
            (4, 5, 9),
            LinearSystemStatus.UNIQUE,
            (4, 5),
            2,
        ),
        (
            ((1, 1), (2, 2)),
            (3, 6),
            LinearSystemStatus.UNDERDETERMINED,
            None,
            1,
        ),
        (
            ((0, 0),),
            (1,),
            LinearSystemStatus.INCONSISTENT,
            None,
            0,
        ),
        (
            ((0, 1), (1, 0)),
            (5, 3),
            LinearSystemStatus.UNIQUE,
            (3, 5),
            2,
        ),
        (
            ((12, -1), (0, 1)),
            (9, 5),
            LinearSystemStatus.UNIQUE,
            (3, 5),
            2,
        ),
    ],
)
def test_exact_solver(
    matrix,
    observations,
    status,
    solution,
    rank,
):
    result = solve_exact_system(
        matrix,
        observations,
        11,
    )

    assert result.status == status
    assert result.solution == solution
    assert result.rank == rank


@pytest.mark.parametrize(
    ("n", "sample_count"),
    [
        (0, 8),
        (-1, 8),
        (4, 0),
        (4, -1),
    ],
)
def test_invalid_dimensions(n, sample_count):
    with pytest.raises(ValueError):
        generate_lwe_instance(n, sample_count)


@pytest.mark.parametrize(
    ("n", "sample_count"),
    [
        (True, 8),
        (4, 2.0),
    ],
)
def test_invalid_dimension_types(n, sample_count):
    with pytest.raises(TypeError):
        generate_lwe_instance(n, sample_count)


@pytest.mark.parametrize("modulus", [1, 4, 15])
def test_invalid_modulus(modulus):
    with pytest.raises(ValueError):
        generate_lwe_instance(4, 16, modulus=modulus)


@pytest.mark.parametrize(
    "sigma",
    [
        -1,
        float("nan"),
        float("inf"),
    ],
)
def test_invalid_sigma(sigma):
    with pytest.raises(ValueError):
        generate_lwe_instance(4, 16, sigma=sigma)


@pytest.mark.parametrize("sigma", [True, "2"])
def test_invalid_sigma_type(sigma):
    with pytest.raises(TypeError):
        generate_lwe_instance(4, 16, sigma=sigma)


@pytest.mark.parametrize(
    ("matrix", "observations"),
    [
        ((), ()),
        (((),), (0,)),
        (((1, 2), (3,)), (1, 2)),
        (((1,),), ()),
    ],
)
def test_invalid_system_shape(matrix, observations):
    with pytest.raises(ValueError):
        solve_exact_system(matrix, observations, 11)


@pytest.mark.parametrize(
    ("matrix", "observations"),
    [
        ([[1]], (1,)),
        (((1.0,),), (1,)),
        (((1,),), (1.0,)),
    ],
)
def test_invalid_system_types(matrix, observations):
    with pytest.raises(TypeError):
        solve_exact_system(matrix, observations, 11)


def test_solver_invalid_modulus():
    with pytest.raises(ValueError):
        solve_exact_system(((1,),), (1,), 4)
