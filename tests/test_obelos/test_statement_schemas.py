"""Tests of the schemas of the approach and of the nomenclature, on planted defects."""

from collections.abc import Callable
from copy import deepcopy

import pytest

from obelos.record_files import read_records
from obelos.records import Record

from .schema_validation import ROOT, errors

Edit = Callable[[Record], object]

STUDIES = ROOT / "examples" / "published-studies"
POSANI = {record["id"]: record for record in read_records([STUDIES / "posani2024"]).records}
JOHNSTON = {record["id"]: record for record in read_records([STUDIES / "johnston2024"]).records}
RECORDS = {
    "approach": POSANI["approach.posani2024"],
    "nomenclature": JOHNSTON["nomenclature.johnston2024"],
}

# Each defect names the record type, the edit that plants it, and the field where it is reported.
DEFECTS: dict[str, tuple[str, Edit, str]] = {
    "approach-without-content": (
        "approach",
        lambda r: [r.pop(key) for key in set(r) - {"_schema", "id", "source"}],
        "$",
    ),
    "unit-of-the-source": (
        "approach",
        lambda r: r["source"].update(unit="decision-task"),
        "$.source",
    ),
    "component-without-description": (
        "approach",
        lambda r: r["models"][0].pop("description"),
        "$.models[0]",
    ),
    "steps-of-a-model": (
        "approach",
        lambda r: r["models"][0].update(steps=[{"operation": "Fit the model."}]),
        "$.models[0]",
    ),
    "variable-without-role": (
        "approach",
        lambda r: r["models"][0]["variables"][0].pop("role"),
        "$.models[0].variables[0]",
    ),
    "unknown-role": (
        "approach",
        lambda r: r["models"][0]["variables"][0].update(role="hidden"),
        "$.models[0].variables[0].role",
    ),
    "condition-without-name": (
        "approach",
        lambda r: r["protocols"][0]["variables"][0].pop("name"),
        "$.protocols[0].variables[0]",
    ),
    "duration-without-event": (
        "approach",
        lambda r: r["protocols"][0]["sequence"][0].pop("event"),
        "$.protocols[0].sequence[0]",
    ),
    "specification-without-value": (
        "approach",
        lambda r: r["models"][0]["specifications"][0].pop("value"),
        "$.models[0].specifications[0]",
    ),
    "assumption-without-statement": (
        "approach",
        lambda r: r["models"][0]["assumptions"][0].pop("statement"),
        "$.models[0].assumptions[0]",
    ),
    "system-without-kind": (
        "approach",
        lambda r: r["data"][0]["system"].pop("kind"),
        "$.data[0].system",
    ),
    "number-without-part-or-unit": (
        "approach",
        lambda r: r["data"][0].update(sample=[{"number": "640"}]),
        "$.data[0].sample[0]",
    ),
    "number-outside-quotes": (
        "approach",
        lambda r: r["data"][0]["system"].update(number=12),
        "$.data[0].system.number",
    ),
    "technique-without-quantity": (
        "approach",
        lambda r: r["data"][0]["measurements"][0].pop("quantity"),
        "$.data[0].measurements[0]",
    ),
    "justification-without-criterion": (
        "approach",
        lambda r: r["data"][0]["selection"][0].pop("criterion"),
        "$.data[0].selection[0]",
    ),
    "justification-without-operation": (
        "approach",
        lambda r: r["methods"][0]["steps"][0].pop("operation"),
        "$.methods[0].steps[0]",
    ),
    "empty-list-of-passages": (
        "approach",
        lambda r: r["methods"][0].update(passage=[]),
        "$.methods[0].passage",
    ),
    "malformed-passage-in-list": (
        "approach",
        lambda r: r["methods"][0].update(passage=["Activity Panel"]),
        "$.methods[0].passage",
    ),
    "repeated-passage": (
        "approach",
        lambda r: r["methods"][0].update(passage=["activity-panel", "activity-panel"]),
        "$.methods[0].passage",
    ),
    "nomenclature-without-content": (
        "nomenclature",
        lambda r: [r.pop(key) for key in ("terms", "symbols")],
        "$",
    ),
    "term-without-definition": (
        "nomenclature",
        lambda r: r["terms"][0].pop("definition"),
        "$.terms[0]",
    ),
    "term-without-form": (
        "nomenclature",
        lambda r: r["terms"][0].update(forms=[]),
        "$.terms[0].forms",
    ),
    "scope-without-symbol": (
        "nomenclature",
        lambda r: r["symbols"][0]["forms"][0].pop("symbol"),
        "$.symbols[0].forms[0]",
    ),
    "unknown-relation": (
        "nomenclature",
        lambda r: r["symbols"][0]["correspondence"].update(relation="synonym"),
        "$.symbols[0].correspondence.relation",
    ),
    "correspondence-without-expression": (
        "nomenclature",
        lambda r: r["symbols"][0]["correspondence"].pop("expression"),
        "$.symbols[0].correspondence",
    ),
}


@pytest.mark.parametrize("kind", RECORDS)
def test_record_is_valid(kind: str) -> None:
    assert not errors(kind, RECORDS[kind])


@pytest.mark.parametrize("kind", RECORDS)
def test_unknown_field_is_reported(kind: str) -> None:
    assert errors(kind, {**RECORDS[kind], "verdict": "pass"})


def test_a_list_of_passages_requires_the_third_major() -> None:
    record = deepcopy(RECORDS["approach"])
    record["methods"][0]["passage"] = ["activity-panel", "selectivity-panel"]
    assert not errors("approach", record)
    record["_schema"] = "obelos:approach@2"
    assert errors("approach", record)


@pytest.mark.parametrize("case", DEFECTS)
def test_planted_defect_is_reported(case: str) -> None:
    kind, edit, location = DEFECTS[case]
    record = deepcopy(RECORDS[kind])
    edit(record)
    found = errors(kind, record)
    assert found
    assert {message.split(": ", 1)[0] for message in found} == {location}


@pytest.mark.parametrize(
    ("passage", "message"),
    [
        ([], "$.methods[0].passage: [] should be non-empty"),
        (
            ["Activity Panel"],
            "$.methods[0].passage: $.methods[0].passage[0]: 'Activity Panel' does not match"
            " '^[a-z0-9]+(-[a-z0-9]+)*$'",
        ),
    ],
    ids=["same-field", "item-of-the-field"],
)
def test_the_message_of_an_alternative_names_each_field_once(passage: object, message: str) -> None:
    record = deepcopy(RECORDS["approach"])
    record["methods"][0]["passage"] = passage
    assert errors("approach", record) == [message]
