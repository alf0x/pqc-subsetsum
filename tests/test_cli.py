"""Tests for the command-line interface."""

import csv

import pytest

from pqc_subsetsum.cli import main


def test_default_help(capsys):
    assert main([]) == 0

    output = capsys.readouterr().out

    for command in (
        "demo",
        "attack",
        "lwe",
        "benchmark",
        "plot",
    ):
        assert command in output


def test_demo_explicit_message(capsys):
    result = main(
        [
            "demo",
            "--message",
            "00101",
            "--seed",
            "42",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Block size: 5" in output
    assert "Original message: 00101" in output
    assert "Recovered message: 00101" in output
    assert "Correctness: PASS" in output


def test_demo_random_message(capsys):
    result = main(
        [
            "demo",
            "--size",
            "4",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Block size: 4" in output
    assert "Correctness: PASS" in output


@pytest.mark.parametrize(
    "message",
    [
        "",
        "102",
        "abc",
    ],
)
def test_invalid_message(message):
    with pytest.raises(SystemExit) as error:
        main(
            [
                "demo",
                "--message",
                message,
            ]
        )

    assert error.value.code == 2


@pytest.mark.parametrize(
    "argument",
    [
        "--size",
        "--gap-max",
    ],
)
def test_invalid_positive_argument(argument):
    with pytest.raises(SystemExit) as error:
        main(
            [
                "demo",
                argument,
                "0",
            ]
        )

    assert error.value.code == 2


def test_mutually_exclusive_arguments():
    with pytest.raises(SystemExit) as error:
        main(
            [
                "demo",
                "--size",
                "4",
                "--message",
                "1010",
            ]
        )

    assert error.value.code == 2


def test_attack_both_algorithms(capsys):
    result = main(
        [
            "attack",
            "--message",
            "1010",
            "--gap-max",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Dynamic programming" in output
    assert "Backtracking" in output
    assert output.count("Status: found") == 2
    assert output.count("Correctness: PASS") == 2


def test_attack_resource_limits(capsys):
    result = main(
        [
            "attack",
            "--message",
            "10101010",
            "--gap-max",
            "1",
            "--max-cells",
            "1",
            "--max-nodes",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert output.count("Status: limit_reached") == 2
    assert "Cells allocated: 0" in output
    assert "Nodes visited: 1" in output


@pytest.mark.parametrize(
    "algorithm",
    [
        "dp",
        "backtracking",
    ],
)
def test_single_attack_algorithm(capsys, algorithm):
    result = main(
        [
            "attack",
            "--message",
            "1010",
            "--algorithm",
            algorithm,
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert output.count("Status: found") == 1
    assert output.count("Correctness: PASS") == 1


def test_lwe_command(capsys):
    assert main(["lwe"]) == 0

    output = capsys.readouterr().out

    assert "Learning With Errors demonstration" in output
    assert "Noiseless status: unique" in output
    assert "Noisy status: inconsistent" in output


def test_benchmark_command(tmp_path, capsys):
    output_file = tmp_path / "benchmark.csv"

    result = main(
        [
            "benchmark",
            "--sizes",
            "4",
            "--gaps",
            "1",
            "--trials",
            "1",
            "--skip-memory",
            "--output",
            str(output_file),
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Completed experiments: 1" in output
    assert output_file.exists()

    with output_file.open(
        newline="",
        encoding="utf-8",
    ) as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["n"] == "4"
    assert rows[0]["gap_max"] == "1"


def test_plot_argument_forwarding(monkeypatch):
    from pqc_subsetsum.benchmark import plotter

    captured = {}

    def fake_main(argv, *, prog):
        captured["argv"] = argv
        captured["prog"] = prog

    monkeypatch.setattr(
        plotter,
        "main",
        fake_main,
    )

    result = main(
        [
            "plot",
            "--input",
            "results/benchmark.csv",
            "--output-dir",
            "results/plots",
        ]
    )

    assert result == 0

    assert captured["argv"] == [
        "--input",
        "results/benchmark.csv",
        "--output-dir",
        "results/plots",
    ]

    assert captured["prog"] == "pqc-subsetsum plot"


@pytest.mark.parametrize(
    ("command", "expected_option"),
    [
        ("benchmark", "--max-cells"),
        ("plot", "--output-dir"),
    ],
)
def test_delegated_help(
    capsys,
    command,
    expected_option,
):
    with pytest.raises(SystemExit) as error:
        main([command, "--help"])

    assert error.value.code == 0

    output = capsys.readouterr().out

    assert expected_option in output


@pytest.mark.parametrize(
    "arguments",
    [
        ["unknown"],
        ["demo", "--unknown"],
    ],
)
def test_invalid_command(arguments):
    with pytest.raises(SystemExit) as error:
        main(arguments)

    assert error.value.code == 2
