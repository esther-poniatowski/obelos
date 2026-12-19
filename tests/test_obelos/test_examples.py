"""Tests of the published examples: valid records, and references that resolve."""

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import yaml

from .schema_validation import ROOT, Record, errors

KINDS = ("source", "criteria-set", "mandate", "appraisal")
EXAMPLES = sorted(path.parent for path in (ROOT / "examples").glob("*/appraisal.yml"))


class Text(yaml.SafeLoader):
    """Loader that keeps a date as text, as JSON Schema reads it."""


Text.yaml_implicit_resolvers = {
    first: [(tag, pattern) for tag, pattern in resolvers if not tag.endswith(":timestamp")]
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load(folder: Path) -> dict[str, Record]:
    """Return the records of an example, by type."""
    return {
        kind: yaml.load((folder / f"{kind}.yml").read_text(encoding="utf-8"), Loader=Text)
        for kind in KINDS
    }


def values(node: Any, key: str) -> Iterator[Any]:
    """Yield the value of a key at every depth of a record."""
    if isinstance(node, dict):
        for name, value in node.items():
            if name == key:
                yield value
            yield from values(value, key)
    elif isinstance(node, list):
        for item in node:
            yield from values(item, key)


@pytest.fixture(params=EXAMPLES, ids=lambda path: path.name, name="example")
def fixture_example(request: pytest.FixtureRequest) -> Path:
    """Return the folder of one example."""
    folder: Path = request.param
    return folder


def test_an_example_exists() -> None:
    assert EXAMPLES


def test_records_are_valid(example: Path) -> None:
    for kind, record in load(example).items():
        assert not errors(kind, record), kind


def test_references_resolve(example: Path) -> None:
    records = load(example)
    criteria_set, mandate, appraisal = (records[kind] for kind in KINDS[1:])
    criteria = {criterion["id"]: criterion for criterion in criteria_set["criteria"]}
    selected = {entry["criterion"]["unit"]: entry for entry in mandate["criteria"]}
    assert appraisal["source"]["id"] == records["source"]["id"]
    assert appraisal["mandate"]["id"] == mandate["id"]
    assert {entry["criterion"]["id"] for entry in selected.values()} == {criteria_set["id"]}
    assert set(selected) <= set(criteria)
    assert [result["criterion"] for result in appraisal["results"]] == list(selected)
    assert {finding["criterion"] for finding in appraisal["findings"]} <= set(selected)
    grades = {
        name: {step["grade"] for step in criterion.get("scale", [])}
        for name, criterion in criteria.items()
    }
    for name, entry in selected.items():
        assert {entry.get("minimum_grade")} - {None} <= grades[name]
    for result in appraisal["results"]:
        assert {result.get("grade")} - {None} <= grades[result["criterion"]]


def test_units_resolve_and_are_cited(example: Path) -> None:
    appraisal = load(example)["appraisal"]
    parts = ("passages", "concerns", "questions", "findings")
    units = {part: [item["id"] for item in appraisal[part]] for part in parts}
    identifiers = [name for names in units.values() for name in names]
    assert len(identifiers) == len(set(identifiers))
    passages = {*values(appraisal, "passage"), *values(appraisal, "container")}
    assert passages == set(units["passages"])
    items = appraisal["concerns"] + appraisal["questions"]
    assert {name for item in items for name in item.get("findings", [])} <= set(units["findings"])
    results = {name for result in appraisal["results"] for name in result.get("findings", [])}
    assert results == set(units["findings"])


def test_undecided_findings_name_open_questions(example: Path) -> None:
    appraisal = load(example)["appraisal"]
    status = {question["id"]: question["status"] for question in appraisal["questions"]}
    for finding in appraisal["findings"]:
        for name in finding.get("questions", []):
            assert status[name] == "open"


def test_quotations_are_exact(example: Path) -> None:
    manuscript = " ".join((example / "manuscript.md").read_text(encoding="utf-8").split())
    quotations = list(values(load(example)["appraisal"], "quotation"))
    assert quotations
    for quotation in quotations:
        assert quotation in manuscript


def test_source_labels_exist(example: Path) -> None:
    manuscript = (example / "manuscript.md").read_text(encoding="utf-8")
    forms = {
        "section": r"^## {}\. ",
        "equation": r"\\tag\{{{}\}}",
        "table": r"^\*\*Table {}\.\*\*",
        "supplement": r"^## Supplement {}\. ",
    }
    for passage in load(example)["appraisal"]["passages"]:
        if "source_label" in passage:
            pattern = forms[passage["type"]].format(re.escape(passage["source_label"]))
            assert re.search(pattern, manuscript, re.MULTILINE), passage
