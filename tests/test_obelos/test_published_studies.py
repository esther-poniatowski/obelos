"""Tests of the published studies: valid records, and passages that a record cites."""

from pathlib import Path

import pytest

from obelos.check import check
from obelos.record_files import read_records

from .schema_validation import ROOT
from .test_examples import values

STUDIES = sorted(path.parent for path in ROOT.glob("examples/published-studies/*/source.yml"))


def test_a_study_exists() -> None:
    assert STUDIES


@pytest.mark.parametrize("study", STUDIES, ids=lambda path: path.name)
def test_records_satisfy_every_rule(study: Path) -> None:
    found = read_records([study])
    assert not found.defects
    assert not check(found.records).defects


@pytest.mark.parametrize("study", STUDIES, ids=lambda path: path.name)
def test_declared_passages_are_cited(study: Path) -> None:
    records = read_records([study]).records
    declared = {p["id"] for record in records for p in record.get("passages", [])}
    found = [value for record in records for value in values(record, "passage")]
    cited = {name for value in found for name in (value if isinstance(value, list) else [value])}
    assert cited == declared


def test_an_undeclared_passage_in_a_list_is_reported() -> None:
    records = read_records([ROOT / "examples" / "published-studies" / "johnston2024"]).records
    approach = next(record for record in records if record["id"] == "approach.johnston2024")
    method = next(m for m in approach["methods"] if m["id"] == "difference-in-learning-speed")
    method["passage"].append("undeclared-panel")
    found = [d.text for d in check(records).defects if d.rule == "passage"]
    assert found == ["the source does not declare undeclared-panel"]
