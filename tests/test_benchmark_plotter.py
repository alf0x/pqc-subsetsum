"""Tests for benchmark statistical analysis and plotting."""

import csv

import pytest

from pqc_subsetsum.benchmark.plotter import (
    RAW_METRICS,
    generate_plots,
    load_results,
    summarize,
    write_summary,
)


@pytest.fixture
def sample_rows():
    base = {metric: "10" for metric in RAW_METRICS}

    base.update(
        n="8",
        gap_max="1",
        max_cells="1000000",
        max_nodes="100000",
        expansion_ratio="1.25",
        density="0.8",
        dp_status="found",
        backtrack_status="found",
    )

    return [
        {**base, "dp_ns": "100"},
        {**base, "dp_ns": "300"},
        {
            **base,
            "dp_ns": "1",
            "dp_status": "limit_reached",
            "dp_table_cells": "0",
        },
    ]


def _write_csv(path, rows):
    with path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0]),
        )
        writer.writeheader()
        writer.writerows(rows)


def test_descriptive_statistics(sample_rows):
    summary = summarize(sample_rows)[0]

    assert summary["trials"] == 3

    assert summary["dp_found_count"] == 2
    assert summary["dp_limit_reached_count"] == 1

    assert summary["dp_found_ns_median"] == 200
    assert summary["dp_found_ns_min"] == 100
    assert summary["dp_found_ns_max"] == 300

    assert summary["dp_limit_reached_ns_median"] == 1

    assert summary["dp_success_pct"] == pytest.approx(200 / 3)

    assert summary["backtrack_success_pct"] == 100

    assert summary["backtrack_limit_reached_ns_median"] is None


def test_grouping(sample_rows):
    sample_rows.append(
        {
            **sample_rows[0],
            "n": "16",
            "gap_max": "256",
        }
    )

    summaries = summarize(sample_rows)

    assert len(summaries) == 2

    assert summaries[0]["n"] == 8
    assert summaries[0]["gap_max"] == 1
    assert summaries[0]["trials"] == 3

    assert summaries[1]["n"] == 16
    assert summaries[1]["gap_max"] == 256
    assert summaries[1]["trials"] == 1


def test_csv_roundtrip(tmp_path, sample_rows):
    source = tmp_path / "benchmark.csv"
    output = tmp_path / "summary.csv"

    _write_csv(source, sample_rows)

    loaded = load_results(source)

    assert loaded == sample_rows

    write_summary(summarize(loaded), output)

    with output.open(
        newline="",
        encoding="utf-8",
    ) as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["n"] == "8"
    assert rows[0]["dp_found_count"] == "2"

    assert float(rows[0]["dp_found_ns_median"]) == 200


def test_missing_memory_measurements(sample_rows):
    for row in sample_rows:
        for metric in RAW_METRICS:
            if metric.endswith("_peak_bytes"):
                row[metric] = ""

    summary = summarize(sample_rows)[0]

    assert summary["gen_peak_bytes_median"] is None
    assert summary["dp_found_peak_bytes_median"] is None
    assert summary["backtrack_found_peak_bytes_median"] is None


@pytest.mark.filterwarnings("error::UserWarning")
def test_generate_plots(tmp_path, sample_rows):
    summaries = summarize(sample_rows)

    paths = generate_plots(
        summaries,
        tmp_path / "plots",
    )

    assert len(paths) == 9

    for path in paths:
        assert path.exists()
        assert path.suffix == ".png"
        assert path.stat().st_size > 0

        assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("dp_status", "unknown"),
        ("max_cells", "0"),
        ("gen_ns", "-1"),
        ("expansion_ratio", "nan"),
    ],
)
def test_invalid_csv_values(
    tmp_path,
    sample_rows,
    field,
    value,
):
    sample_rows[0][field] = value

    source = tmp_path / "benchmark.csv"

    _write_csv(source, sample_rows)

    with pytest.raises(ValueError):
        load_results(source)


def test_mixed_resource_limits(tmp_path, sample_rows):
    sample_rows[0]["max_nodes"] = "10"

    source = tmp_path / "benchmark.csv"

    _write_csv(source, sample_rows)

    with pytest.raises(ValueError):
        load_results(source)


def test_missing_columns(tmp_path):
    source = tmp_path / "benchmark.csv"

    source.write_text(
        "n,gap_max\n8,1\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_results(source)


def test_empty_csv(tmp_path, sample_rows):
    source = tmp_path / "benchmark.csv"

    with source.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(sample_rows[0]),
        )

        writer.writeheader()

    with pytest.raises(ValueError):
        load_results(source)
