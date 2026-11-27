"""Command-line interface for the experimental project."""

import argparse

from collections.abc import Sequence
from random import Random

from pqc_subsetsum.attacks.backtrack import backtracking_attack
from pqc_subsetsum.attacks.dp_attack import dp_attack
from pqc_subsetsum.attacks.models import AttackResult, AttackStatus
from pqc_subsetsum.benchmark import runner
from pqc_subsetsum.crypto import dec, enc, gen
from pqc_subsetsum.crypto.models import PrivateKey, PublicKey


def _positive_int(value: str) -> int:
    """Parse a strictly positive integer."""

    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("Expected a positive integer.") from None

    if number <= 0:
        raise argparse.ArgumentTypeError("Expected a positive integer.")

    return number


def _binary_message(value: str) -> tuple[int, ...]:
    """Parse a non-empty binary message."""

    if not value or any(bit not in "01" for bit in value):
        raise argparse.ArgumentTypeError("Expected a non-empty binary string.")

    return tuple(int(bit) for bit in value)


def _format_bits(message: tuple[int, ...] | None) -> str:
    """Represent a bit vector as a binary string."""

    if message is None:
        return "N/A"

    return "".join(str(bit) for bit in message)


def _add_instance_arguments(
    parser: argparse.ArgumentParser,
) -> None:
    """Register arguments shared by demo and attack commands."""

    group = parser.add_mutually_exclusive_group()

    group.add_argument(
        "--size",
        type=_positive_int,
        default=8,
        help="Generate a random message of this size (default: 8).",
    )

    group.add_argument(
        "--message",
        type=_binary_message,
        help="Use an explicit binary message.",
    )

    parser.add_argument(
        "--gap-max",
        type=_positive_int,
        default=16,
        help="Maximum increment in the superincreasing sequence.",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Reproducible educational random seed.",
    )


def _generate_instance(
    args: argparse.Namespace,
) -> tuple[PublicKey, PrivateKey, tuple[int, ...], int]:
    """Generate keys, a binary message, and its ciphertext."""

    rng = Random(args.seed)

    n = len(args.message) if args.message is not None else args.size

    pk, sk = gen(
        n,
        gap_max=args.gap_max,
        rng=rng,
    )

    message = (
        args.message
        if args.message is not None
        else tuple(rng.randrange(2) for _ in range(n))
    )

    ciphertext = enc(pk, message)

    return pk, sk, message, ciphertext


def _demo(args: argparse.Namespace) -> int:
    """Demonstrate key generation, encryption, and decryption."""

    pk, sk, message, ciphertext = _generate_instance(args)

    recovered = dec(sk, ciphertext)
    correct = recovered == message

    print("Merkle-Hellman: educational demonstration (insecure)")
    print(f"Block size: {len(message)}")
    print(f"Seed: {args.seed}")
    print(f"Public key: {pk.weights}")
    print(f"Private sequence: {sk.sequence}")
    print(f"Multiplier W: {sk.multiplier}")
    print(f"Modulus Q: {sk.modulus}")
    print(f"Original message: {_format_bits(message)}")
    print(f"Ciphertext: {ciphertext}")
    print(f"Recovered message: {_format_bits(recovered)}")
    print(f"Correctness: {'PASS' if correct else 'FAIL'}")

    return 0 if correct else 1


def _report_attack(
    name: str,
    result: AttackResult,
    original_message: tuple[int, ...],
    effort: str,
) -> bool:
    """Display an attack result and validate successful recovery."""

    print()
    print(name)
    print(f"Status: {result.status.value}")
    print(effort)

    if result.status == AttackStatus.FOUND:
        correct = result.message == original_message

        print(f"Recovered message: {_format_bits(result.message)}")
        print(f"Correctness: {'PASS' if correct else 'FAIL'}")

        return correct

    if result.status == AttackStatus.LIMIT_REACHED:
        print("Stopped at the configured resource limit.")
        return True

    print("Unexpected result: valid ciphertext has a solution.")

    return False


def _attack(args: argparse.Namespace) -> int:
    """Run public-key-only attacks against a generated instance."""

    pk, _, message, ciphertext = _generate_instance(args)

    print("SubsetSum attack demonstration")
    print(f"Block size: {len(message)}")
    print(f"Seed: {args.seed}")
    print(f"Public key: {pk.weights}")
    print(f"Ciphertext: {ciphertext}")
    print(f"Original message (for verification): {_format_bits(message)}")

    checks = []

    if args.algorithm in ("dp", "both"):
        result = dp_attack(
            pk,
            ciphertext,
            max_cells=args.max_cells,
        )

        checks.append(
            _report_attack(
                "Dynamic programming",
                result,
                message,
                f"Cells allocated: {result.table_cells}",
            )
        )

    if args.algorithm in ("backtracking", "both"):
        result = backtracking_attack(
            pk,
            ciphertext,
            max_nodes=args.max_nodes,
        )

        checks.append(
            _report_attack(
                "Backtracking",
                result,
                message,
                f"Nodes visited: {result.nodes_visited}",
            )
        )

    return 0 if all(checks) else 1


def _build_parser() -> argparse.ArgumentParser:
    """Create the top-level argument parser."""

    parser = argparse.ArgumentParser(
        prog="pqc-subsetsum",
        description=(
            "Educational experiments with Merkle-Hellman, "
            "SubsetSum attacks, and Learning With Errors."
        ),
        allow_abbrev=False,
    )

    subparsers = parser.add_subparsers(dest="command")

    demo = subparsers.add_parser(
        "demo",
        help="Demonstrate the cryptosystem.",
        allow_abbrev=False,
    )

    _add_instance_arguments(demo)

    attack = subparsers.add_parser(
        "attack",
        help="Run SubsetSum attacks.",
        allow_abbrev=False,
    )

    _add_instance_arguments(attack)

    attack.add_argument(
        "--algorithm",
        choices=("dp", "backtracking", "both"),
        default="both",
        help="Select an attack algorithm.",
    )

    attack.add_argument(
        "--max-cells",
        type=_positive_int,
        default=runner.DEFAULT_MAX_CELLS,
    )

    attack.add_argument(
        "--max-nodes",
        type=_positive_int,
        default=runner.DEFAULT_MAX_NODES,
    )

    subparsers.add_parser(
        "lwe",
        help="Run the Learning With Errors demonstration.",
        allow_abbrev=False,
    )

    # These commands delegate argument parsing to their modules.
    subparsers.add_parser(
        "benchmark",
        help="Run the reproducible benchmark.",
        add_help=False,
        allow_abbrev=False,
    )

    subparsers.add_parser(
        "plot",
        help="Generate benchmark summaries and figures.",
        add_help=False,
        allow_abbrev=False,
    )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Dispatch a command to the corresponding project module."""

    parser = _build_parser()
    args, remaining = parser.parse_known_args(argv)

    if args.command == "benchmark":
        runner.main(
            remaining,
            prog=f"{parser.prog} benchmark",
        )

        return 0

    if args.command == "plot":
        try:
            from pqc_subsetsum.benchmark import plotter

        except ModuleNotFoundError as error:
            if error.name != "matplotlib":
                raise

            parser.error("Plotting requires Matplotlib. Install requirements-dev.txt.")

        plotter.main(
            remaining,
            prog=f"{parser.prog} plot",
        )

        return 0

    if remaining:
        parser.error(f"Unrecognized arguments: {' '.join(remaining)}")

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "demo":
        return _demo(args)

    if args.command == "attack":
        return _attack(args)

    if args.command == "lwe":
        from pqc_subsetsum.attacks.lwe_demo import main as lwe_main

        lwe_main()

        return 0

    parser.error("Unsupported command.")
