"""Statistical summaries and plots for benchmark experiments."""

import argparse
import csv
import math

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402


BASE_METRICS = (
    "gen_ns",
    "enc_ns",
    "dec_ns",
    "gen_peak_bytes",
    "enc_peak_bytes",
    "dec_peak_bytes",
    "dp_required_cells",
    "public_key_bits",
    "private_key_bits",
    "ciphertext_bits",
    "modulus_bits",
    "message_hamming_weight",
    "expansion_ratio",
    "density",
)

ATTACK_METRICS = {
    "dp": ("dp_ns", "dp_table_cells", "dp_peak_bytes"),
    "backtrack": (
        "backtrack_ns",
        "backtrack_nodes",
        "backtrack_peak_bytes",
    ),
}

STATUSES = ("found", "limit_reached")
FLOAT_METRICS = {"expansion_ratio", "density"}

RAW_METRICS = BASE_METRICS + tuple(
    metric for metrics in ATTACK_METRICS.values() for metric in metrics
)

SummaryRow = dict[str, int | float | None]


@dataclass(frozen=True, slots=True)
class Series:
    """Visual configuration of a metric."""

    metric: str
    label: str
    color: str
    linestyle: str = "-"
    marker: str = "o"


def load_results(path: Path) -> list[dict[str, str]]:
    """Read and validate benchmark CSV records."""

    required = {
        "n",
        "gap_max",
        "dp_status",
        "backtrack_status",
        "max_cells",
        "max_nodes",
        *RAW_METRICS,
    }

    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        missing = required - set(reader.fieldnames or ())

        if missing:
            raise ValueError(f"Missing columns: {sorted(missing)}")

        rows = list(reader)

    if not rows:
        raise ValueError("Benchmark CSV has no experiments.")

    limits = set()

    for row in rows:
        if None in row or any(value is None for value in row.values()):
            raise ValueError("Malformed CSV row.")

        if int(row["n"]) <= 0 or int(row["gap_max"]) <= 0:
            raise ValueError("Invalid experiment parameters.")

        budget = (
            int(row["max_cells"]),
            int(row["max_nodes"]),
        )

        if min(budget) <= 0:
            raise ValueError("Invalid resource limits.")

        limits.add(budget)

        for attack in ATTACK_METRICS:
            if row[f"{attack}_status"] not in STATUSES:
                raise ValueError("Unexpected attack status.")

        for metric in RAW_METRICS:
            if row[metric] == "" and (
                metric.endswith("_peak_bytes") or metric == "density"
            ):
                continue

            value = float(row[metric]) if metric in FLOAT_METRICS else int(row[metric])

            if value < 0 or (isinstance(value, float) and not math.isfinite(value)):
                raise ValueError(f"Invalid value for {metric}.")

    if len(limits) != 1:
        raise ValueError("CSV contains different resource limits.")

    return rows


def _store_stats(
    summary: SummaryRow,
    name: str,
    rows: Sequence[dict[str, str]],
    field: str,
) -> None:
    """Store descriptive statistics for a metric."""

    values = [
        float(row[field]) if field in FLOAT_METRICS else int(row[field])
        for row in rows
        if row[field] != ""
    ]

    summary[f"{name}_median"] = median(values) if values else None
    summary[f"{name}_min"] = min(values) if values else None
    summary[f"{name}_max"] = max(values) if values else None


def summarize(
    rows: Sequence[dict[str, str]],
) -> list[SummaryRow]:
    """Aggregate experiments by block size and gap."""

    groups: dict[
        tuple[int, int],
        list[dict[str, str]],
    ] = defaultdict(list)

    for row in rows:
        key = (int(row["n"]), int(row["gap_max"]))
        groups[key].append(row)

    summaries: list[SummaryRow] = []

    for (n, gap), group in sorted(groups.items()):
        summary: SummaryRow = {
            "n": n,
            "gap_max": gap,
            "trials": len(group),
            "max_cells": int(group[0]["max_cells"]),
            "max_nodes": int(group[0]["max_nodes"]),
        }

        for metric in BASE_METRICS:
            _store_stats(summary, metric, group, metric)

        for attack, metrics in ATTACK_METRICS.items():
            for status in STATUSES:
                subset = [row for row in group if row[f"{attack}_status"] == status]

                summary[f"{attack}_{status}_count"] = len(subset)

                for metric in metrics:
                    suffix = metric.removeprefix(f"{attack}_")
                    name = f"{attack}_{status}_{suffix}"

                    _store_stats(summary, name, subset, metric)

            summary[f"{attack}_success_pct"] = (
                100
                * sum(row[f"{attack}_status"] == "found" for row in group)
                / len(group)
            )

        summaries.append(summary)

    return summaries


def write_summary(
    summaries: Sequence[SummaryRow],
    output: Path,
) -> None:
    """Export descriptive statistics to CSV."""

    if not summaries:
        raise ValueError("No summaries to export.")

    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(summaries[0]),
        )

        writer.writeheader()
        writer.writerows(summaries)


def _plot(
    summaries: Sequence[SummaryRow],
    output: Path,
    *,
    title: str,
    ylabel: str,
    series: Sequence[Series],
    factor: float = 1.0,
    scale: str = "linear",
    ranges: bool = True,
) -> None:
    """Create one panel per gap, with shared vertical scale."""

    sizes = sorted({int(row["n"]) for row in summaries})
    gaps = sorted({int(row["gap_max"]) for row in summaries})

    indexed = {(int(row["n"]), int(row["gap_max"])): row for row in summaries}

    fig, axes = plt.subplots(
        1,
        len(gaps),
        figsize=(4.8 * len(gaps), 4.8),
        squeeze=False,
        sharey=True,
    )

    # Logarithmic axes cannot display zero.
    # Use symmetric log when zero observations exist.

    # Collect all available observations across the panels.
    values = []

    for row in summaries:
        for item in series:
            keys = (
                (
                    f"{item.metric}_min",
                    f"{item.metric}_max",
                )
                if ranges
                else (item.metric,)
            )

            for key in keys:
                value = row.get(key)

                if value is not None:
                    values.append(value * factor)

    # Logarithmic axes cannot display zero.
    if scale == "log" and any(value == 0 for value in values):
        scale = "symlog"

    # Configure the shared vertical axis before plotting.
    shared_axis = axes[0, 0]

    if scale == "symlog":
        shared_axis.set_yscale(
            "symlog",
            linthresh=factor,
            linscale=2,
        )

        shared_axis.set_ylim(
            bottom=-0.25 * factor,
            top=max(
                factor,
                1.5 * max(values, default=0.0),
            ),
        )

    elif scale == "log":
        shared_axis.set_yscale("log")

        if values:
            padding = math.sqrt(10)

            shared_axis.set_ylim(
                min(values) / padding,
                max(values) * padding,
            )

        else:
            shared_axis.set_ylim(1, 10)

    else:
        shared_axis.set_yscale("linear")

    if not ranges:
        shared_axis.set_ylim(-5, 105)

    for ax, gap in zip(axes[0], gaps):
        has_data = False

        for item in series:
            centers = []
            low_errors = []
            high_errors = []

            for n in sizes:
                row = indexed.get((n, gap), {})
                key = item.metric + ("_median" if ranges else "")
                value = row.get(key)

                if value is None:
                    centers.append(math.nan)
                    low_errors.append(math.nan)
                    high_errors.append(math.nan)
                    continue

                has_data = True
                centers.append(value * factor)

                if ranges:
                    low_errors.append((value - row[item.metric + "_min"]) * factor)

                    high_errors.append((row[item.metric + "_max"] - value) * factor)

            if all(math.isnan(value) for value in centers):
                continue

            ax.errorbar(
                sizes,
                centers,
                yerr=((low_errors, high_errors) if ranges else None),
                color=item.color,
                linestyle=item.linestyle,
                marker=item.marker,
                markersize=4,
                capsize=3,
                linewidth=1.5,
            )

        if not has_data:
            ax.text(
                0.5,
                0.5,
                "No observations",
                transform=ax.transAxes,
                ha="center",
                va="center",
            )

        ax.set_title(f"gap_max = {gap}")
        ax.set_xlabel("Block size n (bits)")
        ax.set_xticks(sizes)
        ax.tick_params(
            axis="x",
            labelrotation=45,
            labelsize=8,
        )
        ax.grid(True, which="major", alpha=0.25)

    scale_note = "" if scale == "linear" else f" ({scale} scale)"

    axes[0, 0].set_ylabel(ylabel + scale_note)
    fig.suptitle(title)

    handles = [
        Line2D(
            [0],
            [0],
            label=item.label,
            color=item.color,
            linestyle=item.linestyle,
            marker=item.marker,
        )
        for item in series
    ]

    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=min(4, len(handles)),
        frameon=False,
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.12, 1, 0.93))

    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=200)
    plt.close(fig)


def generate_plots(
    summaries: Sequence[SummaryRow],
    output_dir: Path,
) -> list[Path]:
    """Generate all experimental figures."""

    if not summaries:
        raise ValueError("No summaries to plot.")

    blue = "#2563eb"
    green = "#16856a"
    orange = "#c65d16"
    purple = "#8055b5"

    enc = Series("enc_ns", "Enc()", blue)
    dec = Series("dec_ns", "Dec()", green)

    configurations = [
        (
            "01_crypto_times.png",
            "Cryptographic operation times",
            "Time (ms)",
            [
                Series("gen_ns", "Gen()", purple),
                enc,
                dec,
            ],
            1e-6,
            "log",
            True,
        ),
        (
            "02_dp_times.png",
            "Dynamic programming versus encryption and decryption",
            "Time (ms)",
            [
                enc,
                dec,
                Series(
                    "dp_found_ns",
                    "DP: found",
                    orange,
                ),
                Series(
                    "dp_limit_reached_ns",
                    "DP: stopped",
                    orange,
                    "--",
                    "x",
                ),
            ],
            1e-6,
            "log",
            True,
        ),
        (
            "03_backtracking_times.png",
            "Backtracking execution times",
            "Time (ms)",
            [
                Series(
                    "backtrack_found_ns",
                    "Found",
                    purple,
                ),
                Series(
                    "backtrack_limit_reached_ns",
                    "Stopped",
                    purple,
                    "--",
                    "x",
                ),
            ],
            1e-6,
            "log",
            True,
        ),
        (
            "04_dp_cells.png",
            "Dynamic programming table size",
            "Number of cells",
            [
                Series(
                    "dp_required_cells",
                    "Nominal requirement",
                    blue,
                ),
                Series(
                    "dp_found_table_cells",
                    "Allocated: found",
                    green,
                ),
                Series(
                    "dp_limit_reached_table_cells",
                    "Allocated: stopped",
                    orange,
                    "--",
                    "x",
                ),
            ],
            1.0,
            "symlog",
            True,
        ),
        (
            "05_backtracking_nodes.png",
            "Backtracking search effort",
            "Nodes visited",
            [
                Series(
                    "backtrack_found_nodes",
                    "Found",
                    purple,
                ),
                Series(
                    "backtrack_limit_reached_nodes",
                    "Stopped",
                    purple,
                    "--",
                    "x",
                ),
            ],
            1.0,
            "log",
            True,
        ),
        (
            "06_key_sizes.png",
            "Binary representation of keys",
            "Size (bits)",
            [
                Series(
                    "public_key_bits",
                    "Public key",
                    blue,
                ),
                Series(
                    "private_key_bits",
                    "Private key",
                    green,
                ),
            ],
            1.0,
            "linear",
            True,
        ),
        (
            "07_ciphertext_expansion.png",
            "Ciphertext expansion",
            "Ciphertext bits / plaintext bits",
            [
                Series(
                    "expansion_ratio",
                    "Expansion ratio",
                    blue,
                ),
            ],
            1.0,
            "linear",
            True,
        ),
        (
            "08_attack_success.png",
            "Attack success rate under resource limits",
            "Successful experiments (%)",
            [
                Series(
                    "dp_success_pct",
                    "DP",
                    orange,
                ),
                Series(
                    "backtrack_success_pct",
                    "Backtracking",
                    purple,
                ),
            ],
            1.0,
            "linear",
            False,
        ),
        (
            "09_attack_memory.png",
            "Peak traced Python memory",
            "Peak memory (KiB)",
            [
                Series(
                    "dp_found_peak_bytes",
                    "DP: found",
                    orange,
                ),
                Series(
                    "dp_limit_reached_peak_bytes",
                    "DP: stopped",
                    orange,
                    "--",
                    "x",
                ),
                Series(
                    "backtrack_found_peak_bytes",
                    "Backtracking: found",
                    purple,
                ),
                Series(
                    "backtrack_limit_reached_peak_bytes",
                    "Backtracking: stopped",
                    purple,
                    "--",
                    "x",
                ),
            ],
            1 / 1024,
            "log",
            True,
        ),
    ]

    paths = []

    for (
        filename,
        title,
        ylabel,
        series,
        factor,
        scale,
        ranges,
    ) in configurations:
        path = output_dir / filename

        _plot(
            summaries,
            path,
            title=title,
            ylabel=ylabel,
            series=series,
            factor=factor,
            scale=scale,
            ranges=ranges,
        )

        paths.append(path)

    return paths


def main(
    argv: Sequence[str] | None = None,
    *,
    prog: str | None = None,
) -> None:
    """Command-line entry point for statistical analysis."""

    parser = argparse.ArgumentParser(
        prog=prog,
        description="Generate benchmark summaries and figures.",
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=Path("results/benchmark.csv"),
    )

    parser.add_argument(
        "--summary",
        type=Path,
        default=Path("results/summary.csv"),
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("results/plots"),
    )

    args = parser.parse_args(argv)

    try:
        rows = load_results(args.input)
        summaries = summarize(rows)
        write_summary(summaries, args.summary)
        paths = generate_plots(summaries, args.output_dir)

    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"Experiments loaded: {len(rows)}")
    print(f"Parameter combinations: {len(summaries)}")
    print(f"Summary saved to: {args.summary}")
    print(f"Plots generated: {len(paths)}")
    print(f"Plots directory: {args.output_dir}")


if __name__ == "__main__":
    main()
