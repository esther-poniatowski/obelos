"""Tests of the scaffolds of a new peer review and of a new venue."""

from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from obelos import scaffold as scaffold_module
from obelos.cli import app
from obelos.scaffold import DeclarationError, ScaffoldError, kinds, latest_contract, scaffold
from obelos.schemas import admits, contracts, links

runner = CliRunner()

REVIEW = {"name": "pooling-study", "venue": "venue.invented-journal"}


def _built() -> list[scaffold_module.ScaffoldFile]:
    return scaffold("review", REVIEW) + scaffold("venue", {"name": "invented-journal"})


def test_obelos_ships_the_review_and_venue_scaffolds() -> None:
    assert kinds() == ["review", "venue"]


def test_each_record_takes_the_latest_major_of_its_type() -> None:
    for item in _built():
        record_type, major = item.record["_schema"].split("@")
        majors = [int(c.split("@")[1]) for c in contracts() if c.split("@")[0] == record_type]
        assert int(major) == max(majors)


def test_review_writes_the_layout_of_a_review_folder() -> None:
    paths = [str(item.path) for item in scaffold("review", REVIEW)]
    assert paths == [
        "pooling-study/assignment.yml",
        "pooling-study/mandate.yml",
        "pooling-study/round-01/source.yml",
        "pooling-study/round-01/synopsis.yml",
        "pooling-study/round-01/nomenclature.yml",
        "pooling-study/round-01/appraisal.yml",
        "pooling-study/round-01/round.yml",
    ]


def test_each_link_names_a_record_of_the_set_with_an_admitted_contract() -> None:
    built = _built()
    types = {item.record["id"]: item.record["_schema"] for item in built}
    found = [(item.record["id"], link) for item in built for link in links(item.record)]
    assert len(found) == 8
    for _, link in found:
        target = types[link.address["id"]]
        assert admits(link.contracts, target)


def test_a_record_omits_only_required_fields() -> None:
    missing = {item.record["id"]: item.missing for item in scaffold("review", REVIEW)}
    assert missing["mandate.pooling-study"] == ["decision", "scope", "criteria"]
    assert missing["assignment.pooling-study"] == ["competing_interests"]
    assert missing["round.pooling-study.first"] == []


def test_a_record_lists_an_unmet_choice_among_required_fields_as_one_field_to_fill() -> None:
    missing = {item.record["id"]: item.missing for item in scaffold("review", REVIEW)}
    choice = "question or contributions or main_claims or dropped"
    assert missing["synopsis.pooling-study.first"] == [choice]
    assert missing["nomenclature.pooling-study.first"] == ["terms or symbols or dropped"]


def test_a_declared_field_unknown_to_the_schema_stops_the_scaffold(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    declaration = [
        {"path": "{name}.yml", "type": "obelos:assignment", "record": {"id": "a.{name}", "venu": 1}}
    ]
    monkeypatch.setattr(scaffold_module, "_declarations", lambda: {"broken": declaration})
    with pytest.raises(DeclarationError, match="would be invalid"):
        scaffold("broken", {"name": "x"})


def test_a_declared_value_that_the_command_does_not_give_is_a_declaration_defect() -> None:
    with pytest.raises(DeclarationError, match="names no value given"):
        scaffold("review", {"name": "x"})


def test_a_venue_that_is_no_record_identifier_is_refused_before_any_record() -> None:
    with pytest.raises(ScaffoldError, match="the venue 'Venue X' is no record identifier"):
        scaffold("review", {**REVIEW, "venue": "Venue X"})


@pytest.mark.parametrize("name", ["Pooling", "pooling_study", "pooling--study", ""])
def test_a_name_that_is_no_identifier_is_refused(name: str) -> None:
    with pytest.raises(ScaffoldError, match="lowercase letters and digits"):
        scaffold("review", {**REVIEW, "name": name})


def test_latest_contract_of_an_unknown_type_is_refused() -> None:
    with pytest.raises(DeclarationError, match="no schema"):
        latest_contract("obelos:unknown")


def test_command_writes_the_files_and_lists_the_fields_to_fill(tmp_path: Path) -> None:
    arguments = ["scaffold", "review", "pooling-study", "--venue", "venue.invented-journal"]
    result = runner.invoke(app, [*arguments, "--output-dir", str(tmp_path)])
    assert result.exit_code == 0, result.output
    round_ = yaml.safe_load((tmp_path / "pooling-study/round-01/round.yml").read_text())
    assert round_["appraisal"] == {"id": "appraisal.pooling-study.first"}
    assert "  To fill: decision, scope, criteria" in result.stdout
    assert "  To fill: terms or symbols or dropped" in result.stdout


def test_command_refuses_existing_files_without_force(tmp_path: Path) -> None:
    arguments = ["scaffold", "venue", "invented-journal", "--output-dir", str(tmp_path)]
    assert runner.invoke(app, arguments).exit_code == 0
    venue = tmp_path / "invented-journal.yml"
    venue.write_text("edited by the reviewer\n")
    result = runner.invoke(app, arguments)
    assert result.exit_code == 2
    assert "No file written" in result.stdout
    assert venue.read_text() == "edited by the reviewer\n"
    assert runner.invoke(app, [*arguments, "--force"]).exit_code == 0
    assert venue.read_text().startswith("_schema: obelos:venue@")


def test_command_refuses_a_venue_that_is_no_record_identifier(tmp_path: Path) -> None:
    arguments = ["scaffold", "review", "ok", "--venue", "Venue X", "--output-dir", str(tmp_path)]
    result = runner.invoke(app, arguments)
    assert result.exit_code == 2
    assert not any(tmp_path.iterdir())


def _files(folder: Path) -> list[Path]:
    return sorted(path for path in folder.rglob("*") if path.is_file())


def test_a_folder_blocked_by_a_file_leaves_no_file_written(tmp_path: Path) -> None:
    (tmp_path / "pooling-study").mkdir()
    (tmp_path / "pooling-study/round-01").write_text("a file, not a folder\n")
    arguments = ["scaffold", "review", "pooling-study", "--venue", "venue.invented-journal"]
    result = runner.invoke(app, [*arguments, "--output-dir", str(tmp_path)])
    assert result.exit_code == 3
    assert _files(tmp_path) == [tmp_path / "pooling-study/round-01"]


def test_a_target_that_is_a_folder_stops_force_before_any_replacement(tmp_path: Path) -> None:
    arguments = ["scaffold", "venue", "invented-journal", "--output-dir", str(tmp_path)]
    (tmp_path / "invented-journal.criteria.yml").mkdir()
    (tmp_path / "invented-journal.yml").write_text("edited by the reviewer\n")
    result = runner.invoke(app, [*arguments, "--force"])
    assert result.exit_code == 3
    assert (tmp_path / "invented-journal.yml").read_text() == "edited by the reviewer\n"
    assert _files(tmp_path) == [tmp_path / "invented-journal.yml"]


def test_force_replaces_every_file_of_a_review(tmp_path: Path) -> None:
    arguments = ["scaffold", "review", "pooling-study", "--venue", "venue.invented-journal"]
    arguments += ["--output-dir", str(tmp_path / "nested" / "reviews")]
    assert runner.invoke(app, arguments).exit_code == 0
    written = _files(tmp_path)
    for path in written:
        path.write_text("edited\n")
    assert runner.invoke(app, [*arguments, "--force"]).exit_code == 0
    assert _files(tmp_path) == written
    assert all(path.read_text().startswith("_schema: obelos:") for path in written)
