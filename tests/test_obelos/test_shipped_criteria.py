"""Tests of the criteria sets that Obelos ships, and of their reading beside the records given."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from obelos.check import check
from obelos.cli import app
from obelos.record_files import read_records, shipped_folder, with_shipped

from .record_files import JOURNAL_EXAMPLE

runner = CliRunner()
CLAIM_CHECKS = "criteria.obelos.claim-checks"


def _example_citing(tmp_path: Path, unit: str, repository: str = "") -> Path:
    """Copy the published example, whose mandate also selects one shipped criterion."""
    for file in JOURNAL_EXAMPLE.glob("*.yml"):
        text = file.read_text(encoding="utf-8")
        if file.name == "mandate.yml":
            text += (
                f"  - criterion: {{{repository}id: {CLAIM_CHECKS}, unit: {unit}}}\n"
                "    weight: contributory\n"
            )
        (tmp_path / file.name).write_text(text, encoding="utf-8")
    return tmp_path


def test_shipped_sets_satisfy_every_rule() -> None:
    found = read_records([shipped_folder()])
    assert {record["id"] for record in found.records} == {
        CLAIM_CHECKS,
        "criteria.obelos.assessment-scales",
    }
    assert not found.defects
    assert not check(found.records).defects


@pytest.mark.parametrize("repository", ["", "repository: obelos, "])
def test_mandate_cites_a_shipped_criterion(tmp_path: Path, repository: str) -> None:
    folder = _example_citing(tmp_path, "stated-assumptions", repository)
    result = runner.invoke(app, ["check", str(folder)])
    assert result.exit_code == 0, result.output


def test_unknown_criterion_of_a_shipped_set_is_reported(tmp_path: Path) -> None:
    result = runner.invoke(app, ["check", str(_example_citing(tmp_path, "unknown-check"))])
    assert result.exit_code == 1
    assert "[reference]" in result.output and "unknown-check" in result.output


def test_equal_copy_of_a_shipped_set_is_read_once(tmp_path: Path) -> None:
    copy = tmp_path / "claim-checks.yml"
    copy.write_text((shipped_folder() / "claim-checks.yml").read_text(encoding="utf-8"))
    found = with_shipped(read_records([copy]))
    assert [record["id"] for record in found.records].count(CLAIM_CHECKS) == 1
    assert found.places[CLAIM_CHECKS] == [copy]
    assert not check(found.records).defects


def test_different_copy_of_a_shipped_set_is_reported(tmp_path: Path) -> None:
    copy = tmp_path / "claim-checks.yml"
    text = (shipped_folder() / "claim-checks.yml").read_text(encoding="utf-8")
    copy.write_text(text.replace("title: Checks of a claim", "title: Edited checks of a claim"))
    found = with_shipped(read_records([copy]))
    defects = check(found.records).defects
    assert any(d.rule == "unique" and d.record == CLAIM_CHECKS for d in defects), defects
