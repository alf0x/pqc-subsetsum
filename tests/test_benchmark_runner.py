"""Tests for the experimental benchmark runner."""

import csv
import tracemalloc

import pytest

from pqc_subsetsum.benchmark.runner import (
    run_benchmark,
    write_csv,
)


def test_benchmark_small_run():
    records = run_benchmark(
        sizes=(4, 8),
        gaps=(1, 16),
        trials=2,
        seed=42,
        measure_memory=False,
    )

    assert len(records) == 8

    for record in records:
        assert record.n in (4, 8)
        assert record.gap_max in (1, 16)
        assert record.trial in (1, 2)

        assert record.dp_status == "found"
        assert record.backtrack_status == "found"

        assert record.gen_ns >= 0
        assert record.enc_ns >= 0
        assert record.dec_ns >= 0
        assert record.dp_ns >= 0
        assert record.backtrack_ns >= 0

        assert record.ciphertext_bits >= 1
        assert record.public_key_bits > 0
        assert record.private_key_bits > 0

        assert record.expansion_ratio == (record.ciphertext_bits / record.n)

        assert record.dp_required_cells == ((record.n + 1) * (record.ciphertext + 1))

        assert record.gen_peak_bytes is None
        assert record.dp_peak_bytes is None


def test_seed_reproducibility():
    config = {
        "sizes": (8,),
        "gaps": (16,),
        "trials": 2,
        "seed": 42,
        "measure_memory": False,
    }

    first = run_benchmark(**config)
    second = run_benchmark(**config)

    for a, b in zip(first, second):
        assert a.instance_seed == b.instance_seed
        assert a.ciphertext == b.ciphertext
        assert a.public_key_bits == b.public_key_bits
        assert a.private_key_bits == b.private_key_bits
        assert a.dp_status == b.dp_status
        assert a.dp_table_cells == b.dp_table_cells
        assert a.backtrack_status == b.backtrack_status
        assert a.backtrack_nodes == b.backtrack_nodes


def test_resource_limits():
    records = run_benchmark(
        sizes=(8,),
        gaps=(1,),
        trials=1,
        seed=42,
        max_cells=1,
        max_nodes=1,
        measure_memory=False,
    )

    record = records[0]

    assert record.dp_status == "limit_reached"
    assert record.backtrack_status == "limit_reached"

    assert record.dp_required_cells > record.max_cells
    assert record.dp_table_cells == 0
    assert record.backtrack_nodes <= record.max_nodes


def test_memory_measurement():
    records = run_benchmark(
        sizes=(4,),
        gaps=(1,),
        trials=1,
        seed=42,
        measure_memory=True,
    )

    record = records[0]

    peaks = (
        record.gen_peak_bytes,
        record.enc_peak_bytes,
        record.dec_peak_bytes,
        record.dp_peak_bytes,
        record.backtrack_peak_bytes,
    )

    assert all(peak is not None and peak >= 0 for peak in peaks)

    assert not tracemalloc.is_tracing()


def test_write_csv(tmp_path):
    records = run_benchmark(
        sizes=(4,),
        gaps=(1,),
        trials=2,
        measure_memory=False,
    )

    output = tmp_path / "results" / "benchmark.csv"

    write_csv(records, output)

    assert output.exists()

    with output.open(
        newline="",
        encoding="utf-8",
    ) as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 2
    assert rows[0]["n"] == "4"
    assert rows[0]["gap_max"] == "1"
    assert rows[0]["trial"] == "1"
    assert rows[1]["trial"] == "2"
    assert rows[0]["dp_status"] == "found"
    assert rows[0]["backtrack_status"] == "found"
    assert rows[0]["gen_peak_bytes"] == ""


@pytest.mark.parametrize(
    "invalid_config",
    [
        {"sizes": ()},
        {"sizes": (0,)},
        {"gaps": ()},
        {"gaps": (-1,)},
        {"trials": 0},
        {"max_cells": 0},
        {"max_nodes": 0},
    ],
)
def test_invalid_configuration(invalid_config):
    with pytest.raises(ValueError):
        run_benchmark(**invalid_config)
