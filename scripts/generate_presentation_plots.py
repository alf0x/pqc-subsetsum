"""Generate slide-ready charts from the existing benchmark CSV files."""

import argparse
import csv
from math import floor, log10
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

ROOT = Path(__file__).resolve().parents[1]

NAVY = "#102139"
BLUE = "#2563EB"
GREEN = "#16856A"
AMBER = "#D97706"
PURPLE = "#7750A8"
GRAY = "#64748B"
GRID = "#E2E8F0"
WHITE = "#FFFFFF"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 14,
        "axes.labelsize": 15,
        "axes.labelcolor": NAVY,
        "axes.edgecolor": "#CBD5E1",
        "xtick.color": NAVY,
        "ytick.color": NAVY,
        "xtick.labelsize": 13,
        "ytick.labelsize": 13,
        "legend.fontsize": 12,
        "legend.frameon": False,
        "text.color": NAVY,
        "figure.facecolor": WHITE,
        "axes.facecolor": WHITE,
        "savefig.facecolor": WHITE,
        "svg.fonttype": "path",
    }
)


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise ValueError(f"No experiments in {path}")

    return rows


def it_number(value, decimals=0):
    """Format a number using Italian separators."""
    return f"{value:,.{decimals}f}".translate(str.maketrans(",.", ".,"))


def figure(title, subtitle, caption, *, left=0.12):
    """Common landscape canvas and publication typography."""
    fig, ax = plt.subplots(figsize=(12, 6.75))
    fig.subplots_adjust(left=left, right=0.95, bottom=0.17, top=0.79)
    fig.text(
        0.065, 0.94, title,
        fontsize=22, fontweight="bold", color=NAVY, va="top",
    )
    fig.text(0.065, 0.88, subtitle, fontsize=13, color=GRAY, va="top")
    fig.text(0.065, 0.042, caption, fontsize=12, color=GRAY, va="bottom")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=GRID, linewidth=0.9)
    ax.set_axisbelow(True)
    ax.tick_params(length=4, width=0.8)
    return fig, ax


def save(fig, directory, name):
    directory.mkdir(parents=True, exist_ok=True)
    fig.savefig(directory / f"{name}.png", dpi=240)
    fig.savefig(directory / f"{name}.svg")
    plt.close(fig)


def style_log(ax, *, ticks=None):
    ax.set_yscale("log")
    ax.yaxis.set_minor_formatter(NullFormatter())
    if ticks is None:
        ax.yaxis.set_major_locator(LogLocator(base=10))
    else:
        ax.set_yticks(ticks)


def size_axis(ax, sizes):
    """Linear block-size axis with readable ticks."""
    preferred = [n for n in (8, 16, 32, 64, 128) if n in sizes]
    ax.set_xticks(preferred if len(sizes) > 6 and preferred else sizes)
    ax.set_xlabel("Dimensione del blocco n (bit)")


def line(ax, x, y, label, color, *, linestyle="-", marker="o"):
    ax.plot(
        x, y,
        label=label,
        color=color,
        linewidth=2.8,
        marker=marker,
        markersize=7,
        markeredgecolor=WHITE,
        markeredgewidth=0.8,
        linestyle=linestyle,
        zorder=3,
    )


def dp_cells(rows, out):
    sizes = [int(r["n"]) for r in rows]
    cells = [int(r["dp_required_cells_median"]) for r in rows]
    limit = int(rows[0]["max_cells"])
    growth = cells[1] / cells[0]
    exponent = floor(log10(cells[-1]))
    mantissa = cells[-1] / 10**exponent
    mantissa_label = it_number(mantissa, 2).replace(",", "{,}")
    fig, ax = figure(
        "Programmazione dinamica: dimensione della tabella",
        "gap_max = 1  |  mediana delle celle nominalmente richieste",
        f"Tra {sizes[0]} e {sizes[1]} bit, le celle richieste aumentano di "
        f"{it_number(growth, 2)} volte.",
    )
    line(ax, sizes, cells, "Celle richieste", BLUE)
    ax.axhline(
        limit, color=AMBER, linestyle="--", linewidth=2,
        label=f"Limite: {it_number(limit)} celle",
    )
    style_log(ax, ticks=[10.0**k for k in (3, 6, 12, 18, 24, 30, 36, 42)])
    ax.set_ylim(1e2, 1e45)
    size_axis(ax, sizes)
    ax.set_ylabel("Numero di celle (scala logaritmica)")
    ax.legend(loc="upper left")
    ax.annotate(
        rf"${mantissa_label}\times10^{{{exponent}}}$",
        (sizes[-1], cells[-1]),
        xytext=(-12, 17),
        textcoords="offset points",
        ha="right",
        fontsize=14,
        color=BLUE,
        fontweight="bold",
    )
    save(fig, out, "01_dp_cells")


def backtracking_nodes(rows, out):
    # The transition is visible on a linear n=8..24 axis.
    found = [r for r in rows if r["backtrack_found_nodes_median"]]
    stopped = next(
        r for r in rows if int(r["backtrack_limit_reached_count"]) > 0
    )
    limit = int(rows[0]["max_nodes"])
    x = [int(r["n"]) for r in found]
    y = [float(r["backtrack_found_nodes_median"]) for r in found]
    stop_n = int(stopped["n"])
    stop_y = float(stopped["backtrack_limit_reached_nodes_median"])

    fig, ax = figure(
        "Backtracking: crescita dei nodi visitati",
        "gap_max = 1  |  mediana dei nodi degli attacchi completati",
        f"Da {stop_n} a {max(int(r['n']) for r in rows)} bit, "
        "tutti gli attacchi osservati raggiungono il limite.",
    )
    line(ax, x, y, "Attacchi completati", GREEN)
    ax.axhline(
        limit, color=AMBER, linestyle="--", linewidth=2,
        label=f"Limite: {it_number(limit)} nodi",
    )
    ax.scatter(
        [stop_n], [stop_y],
        color=AMBER, marker="X", s=140, zorder=5,
        edgecolor=WHITE, linewidth=0.8, label="Interrotto",
    )
    style_log(ax, ticks=[10, 100, 1000, 10000, 100000])
    ax.set_ylim(10, 250000)
    ax.set_xlim(min(x) - 0.9, stop_n + 0.9)
    ax.set_xticks(x + [stop_n])
    ax.set_xlabel("Dimensione del blocco n (bit)")
    ax.set_ylabel("Nodi visitati (scala logaritmica)")
    for n, nodes in zip(x, y):
        ax.annotate(
            it_number(nodes), (n, nodes),
            xytext=(0, 11), textcoords="offset points",
            ha="center", fontsize=12, color=GREEN, fontweight="bold",
        )
    ax.annotate(
        it_number(stop_y), (stop_n, stop_y),
        xytext=(-10, -26), textcoords="offset points",
        ha="right", fontsize=12, color=AMBER, fontweight="bold",
    )
    ax.legend(loc="upper left", bbox_to_anchor=(0.005, 0.84))
    save(fig, out, "02_backtracking_nodes")


def attack_success(raw, out):
    total = len(raw)
    algorithms = ["Programmazione dinamica", "Backtracking"]
    completed = [
        sum(r[f"{a}_status"] == "found" for r in raw)
        for a in ("dp", "backtrack")
    ]
    stopped = [
        sum(r[f"{a}_status"] == "limit_reached" for r in raw)
        for a in ("dp", "backtrack")
    ]
    if any(a + b != total for a, b in zip(completed, stopped)):
        raise ValueError("Unexpected attack status in benchmark")

    fig, ax = figure(
        "Esiti degli attacchi",
        f"{total} istanze per algoritmo  |  budget computazionali distinti",
        "Le percentuali descrivono i successi entro i limiti scelti, non la sicurezza.",
        left=0.25,
    )

    y = [1, 0]
    ax.barh(y, completed, height=0.40, color=GREEN, label="Completati")
    ax.barh(y, stopped, left=completed, height=0.40, color=AMBER, label="Interrotti")
    ax.set_yticks(y, labels=algorithms)
    ax.set_xlim(0, total)
    ax.set_ylim(-0.52, 1.52)
    ax.set_xticks([0, total / 4, total / 2, 3 * total / 4, total])
    ax.set_xlabel("Numero di esperimenti")
    ax.grid(False)
    ax.grid(axis="x", color=GRID)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)

    for ypos, found, limit in zip(y, completed, stopped):
        ax.text(
            found / 2, ypos, str(found),
            ha="center", va="center", color=WHITE, fontsize=18,
            fontweight="bold",
        )
        ax.text(
            found + limit / 2, ypos, str(limit),
            ha="center", va="center", color=NAVY, fontsize=18,
            fontweight="bold",
        )
        ax.text(
            0, ypos + 0.31, f"{it_number(100*found/total, 2)}% completati",
            va="bottom", fontsize=13, color=GREEN, fontweight="bold",
        )

    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 1.13), ncol=2)
    save(fig, out, "03_attack_success")


def crypto_times(raw, out):
    sizes = sorted({int(r["n"]) for r in raw})
    fig, ax = figure(
        "Tempi delle operazioni crittografiche",
        "Mediane sui 9 esperimenti disponibili per ogni dimensione",
        "Cifratura e decifratura rimangono nell'ordine dei microsecondi.",
    )
    for field, label, color in (
        ("gen_ns", "Gen()", PURPLE),
        ("enc_ns", "Enc()", BLUE),
        ("dec_ns", "Dec()", GREEN),
    ):
        values = [
            median(int(r[field]) for r in raw if int(r["n"]) == n) / 1000
            for n in sizes
        ]
        line(ax, sizes, values, label, color)

    size_axis(ax, sizes)
    ax.set_ylabel("Tempo (µs)")
    ax.set_ylim(bottom=0)
    ax.legend(loc="upper left")
    save(fig, out, "04_crypto_times")


def dp_times(rows, out):
    solved = [
        r for r in rows
        if int(r["dp_found_count"]) == int(r["trials"])
    ]
    sizes = [int(r["n"]) for r in solved]
    fig, ax = figure(
        "Tempo di DP rispetto alla cifratura e decifratura",
        "gap_max = 1  |  solo configurazioni con tutti gli attacchi completati",
        f"A {sizes[-1]} bit, il tempo mediano della DP è "
        f"{it_number(float(solved[-1]['dp_found_ns_median']) / 1e6, 3)} ms.",
    )
    for field, label, color in (
        ("enc_ns_median", "Enc()", BLUE),
        ("dec_ns_median", "Dec()", GREEN),
        ("dp_found_ns_median", "DP", AMBER),
    ):
        ms = [float(r[field]) / 1e6 for r in solved]
        line(ax, sizes, ms, label, color)
        if field == "dp_found_ns_median":
            for n, value in zip(sizes, ms):
                ax.annotate(
                    f"{it_number(value, 3)} ms", (n, value),
                    xytext=(0, 11), textcoords="offset points",
                    ha="center", fontsize=13, fontweight="bold", color=AMBER,
                )

    style_log(ax)
    ax.set_ylim(0.001, 100)
    ax.set_xlim(min(sizes)-0.8, max(sizes)+0.8)
    ax.set_xticks(sizes)
    ax.set_xlabel("Dimensione del blocco n (bit)")
    ax.set_ylabel("Tempo (ms, scala logaritmica)")
    ax.legend(loc="upper left")
    save(fig, out, "05_dp_times")


def attack_memory(raw, out):
    fig, ax = figure(
        "Picco di memoria tracciata durante gli attacchi",
        "Massimo osservato per algoritmo e stato di terminazione",
        "tracemalloc misura le allocazioni Python, non la memoria residente.",
    )
    for status, label, color, offset in (
        ("found", "Completati", GREEN, -0.13),
        ("limit_reached", "Interrotti", AMBER, 0.13),
    ):
        values = []
        for a in ("dp", "backtrack"):
            peak = max(
                int(r[f"{a}_peak_bytes"])
                for r in raw if r[f"{a}_status"] == status
            )
            values.append(peak)

        for i, peak in enumerate(values):
            kib = peak / 1024
            caption = (
                f"{peak} B" if peak < 1024 else f"{it_number(kib, 2)} KiB"
            )
            ax.scatter(
                i + offset, kib, s=145, color=color,
                edgecolor=WHITE, linewidth=1, zorder=4,
                label=label if i == 0 else None,
            )
            ax.annotate(
                caption, (i + offset, kib),
                xytext=(-12 if status == "found" else 12, 0),
                textcoords="offset points",
                ha="right" if status == "found" else "left",
                va="center", fontsize=13, fontweight="bold", color=color,
            )
    style_log(ax)
    ax.set_ylim(0.05, 2000)
    ax.set_xlim(-0.52, 1.52)
    ax.set_xticks([0, 1], labels=["DP", "Backtracking"])
    ax.set_ylabel("Memoria tracciata (KiB, scala logaritmica)")
    ax.legend(loc="upper right")
    save(fig, out, "06_attack_memory")


def key_sizes(rows, out):
    sizes = [int(r["n"]) for r in rows]
    fig, ax = figure(
        "Dimensione binaria delle chiavi",
        "gap_max = 1  |  mediana della somma delle lunghezze dei componenti",
        "La crescita osservata è coerente con il costo di rappresentazione quadratico.",
    )
    for field, label, color in (
        ("public_key_bits_median", "Chiave pubblica", BLUE),
        ("private_key_bits_median", "Chiave privata", GREEN),
    ):
        values = [float(r[field]) for r in rows]
        line(ax, sizes, values, label, color)

    size_axis(ax, sizes)
    ax.set_ylabel("Dimensione (bit)")
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: it_number(x)))
    ax.legend(loc="upper left")
    save(fig, out, "07_key_sizes")


def ciphertext_expansion(summary, out):
    sizes = sorted({int(r["n"]) for r in summary})
    last_ratios = [
        float(r["expansion_ratio_median"])
        for r in summary if int(r["n"]) == sizes[-1]
    ]
    low = it_number(100 * (min(last_ratios) - 1), 2)
    high = it_number(100 * (max(last_ratios) - 1), 2)
    fig, ax = figure(
        "Rapporto di espansione del ciphertext",
        "Mediane per dimensione del blocco e valore di gap_max",
        f"A {sizes[-1]} bit, l'espansione mediana varia dal {low}% al {high}%.",
    )
    for gap, color, marker in (
        (1, BLUE, "o"),
        (16, GREEN, "s"),
        (256, PURPLE, "^"),
    ):
        rows = sorted(
            (r for r in summary if int(r["gap_max"]) == gap),
            key=lambda r: int(r["n"]),
        )
        line(
            ax, [int(r["n"]) for r in rows],
            [float(r["expansion_ratio_median"]) for r in rows],
            f"gap_max = {gap}", color, marker=marker,
        )
    ax.axhline(1, color=GRAY, linestyle="--", linewidth=1.5, label="Nessuna espansione")
    size_axis(ax, sizes)
    ax.set_ylabel("Bit del ciphertext / bit del messaggio")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: it_number(x, 1)))
    ax.set_ylim(0.9, 2.45)
    ax.legend(loc="upper right")
    save(fig, out, "08_ciphertext_expansion")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, default=ROOT / "results/benchmark.csv")
    parser.add_argument("--summary", type=Path, default=ROOT / "results/summary.csv")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/presentation_plots")
    args = parser.parse_args()

    raw = read_csv(args.benchmark)
    summary = read_csv(args.summary)

    if len(raw) != 72 or len(summary) != 24:
        parser.error("This slide-specific script expects the final 72-experiment dataset.")

    rows = sorted(
        (r for r in summary if int(r["gap_max"]) == 1),
        key=lambda r: int(r["n"]),
    )
    primary = args.output_dir / "main"
    backup = args.output_dir / "backup"

    dp_cells(rows, primary)
    backtracking_nodes(rows, primary)
    attack_success(raw, primary)
    crypto_times(raw, backup)
    dp_times(rows, backup)
    attack_memory(raw, backup)
    key_sizes(rows, backup)
    ciphertext_expansion(summary, backup)

    print("3 main charts and 5 backup charts generated in PNG and SVG.")
    print(f"Output directory: {args.output_dir}")


if __name__ == "__main__":
    main()
