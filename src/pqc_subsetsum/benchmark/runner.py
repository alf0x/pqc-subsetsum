"""Reproducible benchmarks for the Merkle-Hellman cryptosystem."""

import argparse
import csv
import platform
import tracemalloc

from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, fields
from math import log2
from pathlib import Path
from random import Random
from time import perf_counter_ns
from typing import TypeVar

from pqc_subsetsum.attacks.backtrack import backtracking_attack
from pqc_subsetsum.attacks.dp_attack import dp_attack
from pqc_subsetsum.attacks.models import AttackResult, AttackStatus
from pqc_subsetsum.crypto import dec, enc, gen


DEFAULT_SIZES = (8, 12, 16, 20, 24, 32, 64, 128)
DEFAULT_GAPS = (1, 16, 256)
DEFAULT_TRIALS = 3
DEFAULT_SEED = 42
DEFAULT_MAX_CELLS = 1_000_000
DEFAULT_MAX_NODES = 100_000

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class BenchmarkRecord:
    """Measurements collected from a single experiment."""

    n: int
    gap_max: int
    trial: int
    master_seed: int
    instance_seed: int

    python_version: str
    platform: str

    modulus_bits: int
    ciphertext: int
    ciphertext_bits: int
    public_key_bits: int
    private_key_bits: int
    expansion_ratio: float
    density: float | None
    message_hamming_weight: int

    gen_ns: int
    enc_ns: int
    dec_ns: int
    dp_ns: int
    backtrack_ns: int

    gen_peak_bytes: int | None
    enc_peak_bytes: int | None
    dec_peak_bytes: int | None
    dp_peak_bytes: int | None
    backtrack_peak_bytes: int | None

    max_cells: int
    max_nodes: int

    dp_status: str
    dp_required_cells: int
    dp_table_cells: int

    backtrack_status: str
    backtrack_nodes: int


def _measure(
    operation: Callable[[], T],
    *,
    measure_memory: bool,
    memory_operation: Callable[[], T] | None = None,
) -> tuple[T, int, int | None]:
    """Measure execution time and peak traced memory separately."""

    start = perf_counter_ns()
    result = operation()
    elapsed = perf_counter_ns() - start

    if not measure_memory:
        return result, elapsed, None

    if memory_operation is None:
        memory_operation = operation

    tracemalloc.start()

    try:
        memory_operation()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    return result, elapsed, peak


def _validate_attack_result(
    result: AttackResult,
    message: tuple[int, ...],
) -> None:
    """Check the consistency of an attack against a valid ciphertext."""

    if result.status == AttackStatus.FOUND:
        if result.message != message:
            raise RuntimeError("Attack recovered an incorrect message.")

    elif result.status == AttackStatus.NO_SOLUTION:
        raise RuntimeError("A valid ciphertext must have a solution.")


def _run_trial(
    *,
    n: int,
    gap_max: int,
    trial: int,
    master_seed: int,
    instance_seed: int,
    max_cells: int,
    max_nodes: int,
    measure_memory: bool,
    python_version: str,
    platform_name: str,
) -> BenchmarkRecord:
    """Generate an instance and benchmark all operations."""

    rng = Random(instance_seed)
    memory_rng = Random(instance_seed)

    # Key generation
    (pk, sk), gen_ns, gen_peak = _measure(
        lambda: gen(n, gap_max=gap_max, rng=rng),
        measure_memory=measure_memory,
        memory_operation=lambda: gen(
            n,
            gap_max=gap_max,
            rng=memory_rng,
        ),
    )

    # Generate a reproducible random binary message.
    message = tuple(rng.randrange(2) for _ in range(n))

    # Encryption
    ciphertext, enc_ns, enc_peak = _measure(
        lambda: enc(pk, message),
        measure_memory=measure_memory,
    )

    # Decryption
    recovered, dec_ns, dec_peak = _measure(
        lambda: dec(sk, ciphertext),
        measure_memory=measure_memory,
    )

    if recovered != message:
        raise RuntimeError("Cryptosystem correctness check failed.")

    # Dynamic programming attack
    dp_result, dp_ns, dp_peak = _measure(
        lambda: dp_attack(
            pk,
            ciphertext,
            max_cells=max_cells,
        ),
        measure_memory=measure_memory,
    )

    # Backtracking attack
    bt_result, bt_ns, bt_peak = _measure(
        lambda: backtracking_attack(
            pk,
            ciphertext,
            max_nodes=max_nodes,
        ),
        measure_memory=measure_memory,
    )

    _validate_attack_result(dp_result, message)
    _validate_attack_result(bt_result, message)

    # Key sizes and ciphertext expansion.
    public_key_bits = sum(weight.bit_length() for weight in pk.weights)

    private_key_bits = (
        sum(weight.bit_length() for weight in sk.sequence)
        + sk.multiplier.bit_length()
        + sk.modulus.bit_length()
    )

    ciphertext_bits = max(1, ciphertext.bit_length())
    max_weight = max(pk.weights)

    density = n / log2(max_weight) if max_weight > 1 else None

    return BenchmarkRecord(
        n=n,
        gap_max=gap_max,
        trial=trial,
        master_seed=master_seed,
        instance_seed=instance_seed,
        python_version=python_version,
        platform=platform_name,
        modulus_bits=sk.modulus.bit_length(),
        ciphertext=ciphertext,
        ciphertext_bits=ciphertext_bits,
        public_key_bits=public_key_bits,
        private_key_bits=private_key_bits,
        expansion_ratio=ciphertext_bits / n,
        density=density,
        message_hamming_weight=sum(message),
        gen_ns=gen_ns,
        enc_ns=enc_ns,
        dec_ns=dec_ns,
        dp_ns=dp_ns,
        backtrack_ns=bt_ns,
        gen_peak_bytes=gen_peak,
        enc_peak_bytes=enc_peak,
        dec_peak_bytes=dec_peak,
        dp_peak_bytes=dp_peak,
        backtrack_peak_bytes=bt_peak,
        max_cells=max_cells,
        max_nodes=max_nodes,
        dp_status=dp_result.status.value,
        dp_required_cells=(n + 1) * (ciphertext + 1),
        dp_table_cells=dp_result.table_cells,
        backtrack_status=bt_result.status.value,
        backtrack_nodes=bt_result.nodes_visited,
    )


def run_benchmark(
    *,
    sizes: Sequence[int] = DEFAULT_SIZES,
    gaps: Sequence[int] = DEFAULT_GAPS,
    trials: int = DEFAULT_TRIALS,
    seed: int = DEFAULT_SEED,
    max_cells: int = DEFAULT_MAX_CELLS,
    max_nodes: int = DEFAULT_MAX_NODES,
    measure_memory: bool = True,
) -> list[BenchmarkRecord]:
    """Run the benchmark over all parameter combinations."""

    if not sizes or any(n <= 0 for n in sizes):
        raise ValueError("Block sizes must be positive.")

    if not gaps or any(gap <= 0 for gap in gaps):
        raise ValueError("Gap values must be positive.")

    if trials <= 0:
        raise ValueError("Trials must be positive.")

    if max_cells <= 0:
        raise ValueError("Cell limit must be positive.")

    if max_nodes <= 0:
        raise ValueError("Node limit must be positive.")

    if tracemalloc.is_tracing():
        raise RuntimeError("Benchmark requires inactive memory tracing.")

    master_rng = Random(seed)
    python_version = platform.python_version()
    platform_name = platform.platform()

    records: list[BenchmarkRecord] = []

    for n in sizes:
        for gap_max in gaps:
            for trial in range(1, trials + 1):
                instance_seed = master_rng.getrandbits(64)

                record = _run_trial(
                    n=n,
                    gap_max=gap_max,
                    trial=trial,
                    master_seed=seed,
                    instance_seed=instance_seed,
                    max_cells=max_cells,
                    max_nodes=max_nodes,
                    measure_memory=measure_memory,
                    python_version=python_version,
                    platform_name=platform_name,
                )

                records.append(record)

    return records


def write_csv(
    records: Sequence[BenchmarkRecord],
    output: Path,
) -> None:
    """Write benchmark records to a CSV file."""

    output.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [field.name for field in fields(BenchmarkRecord)]

    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        for record in records:
            writer.writerow(asdict(record))


def main(
    argv: Sequence[str] | None = None,
    *,
    prog: str | None = None,
) -> None:
    """Command-line entry point for the benchmark runner."""

    parser = argparse.ArgumentParser(
        prog=prog,
        description="Benchmark the Merkle-Hellman cryptosystem.",
    )

    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=DEFAULT_SIZES,
    )

    parser.add_argument(
        "--gaps",
        nargs="+",
        type=int,
        default=DEFAULT_GAPS,
    )

    parser.add_argument(
        "--trials",
        type=int,
        default=DEFAULT_TRIALS,
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
    )

    parser.add_argument(
        "--max-cells",
        type=int,
        default=DEFAULT_MAX_CELLS,
    )

    parser.add_argument(
        "--max-nodes",
        type=int,
        default=DEFAULT_MAX_NODES,
    )

    parser.add_argument(
        "--skip-memory",
        action="store_true",
        help="Disable peak memory measurements.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/benchmark.csv"),
    )

    args = parser.parse_args(argv)

    print("Running benchmark...", flush=True)

    try:
        records = run_benchmark(
            sizes=args.sizes,
            gaps=args.gaps,
            trials=args.trials,
            seed=args.seed,
            max_cells=args.max_cells,
            max_nodes=args.max_nodes,
            measure_memory=not args.skip_memory,
        )
    except ValueError as error:
        parser.error(str(error))

    write_csv(records, args.output)

    print(f"Completed experiments: {len(records)}")
    print(f"Results saved to: {args.output}")


if __name__ == "__main__":
    main()
