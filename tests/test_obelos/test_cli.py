"""Tests of the command-line interface against the conventions of the workspace."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from obelos import __version__
from obelos.cli import app

from .record_files import JOURNAL_EXAMPLE, RECORDS

runner = CliRunner()


@pytest.mark.parametrize("flag", ["-v", "--version"])
def test_version_prints_and_exits_zero(flag: str) -> None:
    result = runner.invoke(app, [flag])
    assert result.exit_code == 0
    assert result.stdout.strip() == __version__


def test_info_exits_zero() -> None:
    result = runner.invoke(app, ["info"])
    assert result.exit_code == 0


@pytest.mark.parametrize("arguments", [["--bogus"], ["info", "--bogus"], ["unknown"]])
def test_usage_error_exits_two(arguments: list[str]) -> None:
    assert runner.invoke(app, arguments).exit_code == 2


def test_check_displays_outcome_option_and_severities() -> None:
    result = runner.invoke(app, ["check", str(JOURNAL_EXAMPLE), str(RECORDS / "journal.yml")])
    assert result.exit_code == 0, result.output
    index = result.stdout.index("appraisal.pooling.revised\n")
    first, second = result.stdout[:index], result.stdout[index:]
    assert "Outcome: The evaluator advises publication after the correction" in second
    assert "Recommendation: Minor revision" in second
    assert ["minor", "earlier-results-on-pooling"] in [line.split() for line in second.splitlines()]
    lines = [line.split() for line in first.splitlines()]
    assert lines.index(["major", "lower-bound-on-variance"]) < lines.index(
        ["minor", "earlier-results-on-pooling"]
    )
    assert result.stdout.endswith("No defects found.\n")


def test_check_displays_open_findings_without_round() -> None:
    result = runner.invoke(app, ["check", str(JOURNAL_EXAMPLE)])
    assert result.exit_code == 0
    assert ["undecided", "undefined-sampling-error"] in [
        line.split() for line in result.stdout.splitlines()
    ]
    assert "Severity" not in result.stdout


def test_check_names_the_file_and_the_rule_of_a_defect(tmp_path: Path) -> None:
    for file in JOURNAL_EXAMPLE.glob("*.yml"):
        if file.name != "mandate.yml":
            (tmp_path / file.name).write_text(file.read_text(encoding="utf-8"), encoding="utf-8")
    result = runner.invoke(app, ["check", str(tmp_path)])
    assert result.exit_code == 1
    assert f"{tmp_path / 'appraisal.yml'}: appraisal.pooling-of-correlated-noise: [reference]" in (
        result.stdout
    )
    assert "Not checked because of these defects: the history of the records" in result.stdout


def test_check_reports_an_unreadable_file(tmp_path: Path) -> None:
    (tmp_path / "record.yml").write_text("_schema: [obelos")
    result = runner.invoke(app, ["check", str(tmp_path)])
    assert result.exit_code == 1
    assert "[file]" in result.stdout


def test_check_refuses_a_path_without_record(tmp_path: Path) -> None:
    for path in (tmp_path, tmp_path / "missing"):
        assert runner.invoke(app, ["check", str(path)]).exit_code == 2


@pytest.mark.parametrize(
    ("arguments", "sentence"),
    [
        (["check"], "are read beside the records, so a mandate can cite them. Exit with status 1"),
        (
            ["report-documents"],
            "with their severity and their printed reference, under the contract",
        ),
        (
            ["scaffold", "review"],
            "and the folder round-01 holds the source, the appraisal and the round",
        ),
    ],
)
def test_help_keeps_each_sentence_of_a_docstring_on_one_line(
    arguments: list[str], sentence: str
) -> None:
    result = runner.invoke(app, [*arguments, "--help"], env={"COLUMNS": "240"})
    assert result.exit_code == 0
    assert sentence in result.stdout
