"""Tests of the schema of the report document and of the reference patterns, on planted defects."""

from collections.abc import Callable
from copy import deepcopy

import pytest
import yaml

from obelos import schemas
from obelos.records import Record

from .record_files import load_situation
from .schema_validation import ROOT, errors

Edit = Callable[[Record], object]

DOCUMENT: Record = yaml.safe_load(
    (ROOT / "tests" / "report-documents" / "invented-assessment.yml").read_text(encoding="utf-8")
)


def _section(name: str) -> Record:
    return next(s for s in DOCUMENT["sections"] if s["id"] == name)


def _index(name: str) -> int:
    return next(i for i, s in enumerate(DOCUMENT["sections"]) if s["id"] == name)


def _first_finding(record: Record, name: str) -> Record:
    section = next(s for s in record["sections"] if s["id"] == name)
    return section["groups"][0]["findings"][0] if "groups" in section else section["findings"][0]


MAJOR = f"$.sections[{_index('major-issues')}]"
STRENGTHS = f"$.sections[{_index('strengths')}]"

MINOR = f"$.sections[{_index('minor-issues')}]"
UNGROUPED = f"$.sections[{_index('ungrouped')}]"


def _numbered(record: Record, name: str = "minor-issues") -> Record:
    """Number the first group of a section, as a section whose numbering is groups resolves it."""
    group = next(s for s in record["sections"] if s["id"] == name)["groups"][0]
    finding = group["findings"][0]
    group.update(reference=finding.pop("reference"), severity=finding["severity"])
    return group


# Each defect names the edit that plants it and the field where it is reported.
DEFECTS: dict[str, tuple[Edit, str]] = {
    "text-section-without-text": (
        lambda r: r["sections"][_index("summary")].pop("text"),
        f"$.sections[{_index('summary')}]",
    ),
    "overview-without-entries": (
        lambda r: r["sections"][_index("overview")].pop("entries"),
        f"$.sections[{_index('overview')}]",
    ),
    "findings-without-groups": (
        lambda r: r["sections"][_index("major-issues")].pop("groups"),
        MAJOR,
    ),
    "changes-in-a-findings-section": (
        lambda r: r["sections"][_index("major-issues")].update(
            changes=_section("additions")["changes"]
        ),
        MAJOR,
    ),
    "group-with-two-bases": (
        lambda r: r["sections"][_index("minor-issues")]["groups"][0].update(theme="Notation"),
        f"$.sections[{_index('minor-issues')}].groups[0]",
    ),
    "met-finding-with-reference": (
        lambda r: _first_finding(r, "strengths").update(reference="S1"),
        f"{STRENGTHS}.findings[0]",
    ),
    "finding-without-title": (
        lambda r: _first_finding(r, "major-issues").pop("title"),
        f"{MAJOR}.groups[0].findings[0]",
    ),
    "question-without-title": (
        lambda r: r["sections"][_index("questions")]["questions"][0].pop("title"),
        f"$.sections[{_index('questions')}].questions[0]",
    ),
    "open-finding-without-reference": (
        lambda r: _first_finding(r, "major-issues").pop("reference"),
        f"{MAJOR}.groups[0].findings[0]",
    ),
    "open-finding-without-severity": (
        lambda r: _first_finding(r, "major-issues").pop("severity"),
        f"{MAJOR}.groups[0].findings[0]",
    ),
    "unknown-severity": (
        lambda r: _first_finding(r, "major-issues").update(severity="serious"),
        f"{MAJOR}.groups[0].findings[0].severity",
    ),
    "unknown-reader": (lambda r: r.update(readers=["students"]), "$.readers[0]"),
    "premise-without-element": (
        lambda r: _first_finding(r, "major-issues")["target"].update(
            premise={"address": {"id": "argument.pooling", "unit": "equal-correlations"}}
        )
        or _first_finding(r, "major-issues")["target"].pop("element"),
        f"{MAJOR}.groups[0].findings[0].target",
    ),
    "unit-without-address": (
        lambda r: r["sections"][_index("major-issues")]["groups"][0].update(
            claim={"element": {"statement": "A claim."}}
        ),
        f"{MAJOR}.groups[0].claim",
    ),
    "critical-finding-without-reason": (
        lambda r: _first_finding(r, "major-issues").update(severity="critical"),
        f"{MAJOR}.groups[0].findings[0]",
    ),
    "numbered-group-finding-with-reference": (
        lambda r: _numbered(r)["findings"][0].update(reference="m1"),
        f"{MINOR}.groups[0].findings[0]",
    ),
    "group-reference-without-severity": (
        lambda r: _numbered(r).pop("severity"),
        f"{MINOR}.groups[0]",
    ),
    "numbered-group-without-basis": (
        lambda r: _numbered(r, "ungrouped"),
        f"{UNGROUPED}.groups[0]",
    ),
    "major-finding-with-reason-against-change": (
        lambda r: _first_finding(r, "major-issues").update(no_change_reason="No change helps."),
        f"{MAJOR}.groups[0].findings[0]",
    ),
}


def test_document_is_valid() -> None:
    assert not errors("report-document", DOCUMENT)


def test_numbered_group_is_valid() -> None:
    record = deepcopy(DOCUMENT)
    _numbered(record)
    record["sections"][_index("overview")]["entries"][0]["title"] = "Main claim"
    assert not errors("report-document", record)


def test_unknown_field_is_reported() -> None:
    assert errors("report-document", {**DOCUMENT, "verdict": "pass"})


@pytest.mark.parametrize("case", DEFECTS)
def test_planted_defect_is_reported(case: str) -> None:
    edit, location = DEFECTS[case]
    record = deepcopy(DOCUMENT)
    edit(record)
    found = errors("report-document", record)
    assert found
    assert {message.split(": ", 1)[0] for message in found} == {location}


def _round_with_patterns(patterns: object) -> Record:
    record = deepcopy(load_situation("journal")["round.pooling.second"])
    record["_schema"] = "obelos:round@2"
    record["documents"][0]["reference_patterns"] = patterns
    return record


def _round_errors(record: Record) -> list[str]:
    return [text for _, text in schemas.errors("obelos:round@2", record)]


def test_reference_patterns_are_valid() -> None:
    assert not _round_errors(_round_with_patterns({"major": "M{n}", "minor": "m{n}"}))


@pytest.mark.parametrize(
    "patterns, location",
    [
        ({"major": "M"}, "$.documents[0].reference_patterns.major"),
        ({"serious": "S{n}"}, "$.documents[0].reference_patterns"),
        ({}, "$.documents[0].reference_patterns"),
    ],
)
def test_planted_pattern_defect_is_reported(patterns: object, location: str) -> None:
    found = _round_errors(_round_with_patterns(patterns))
    assert {message.split(": ", 1)[0] for message in found} == {location}


def _round_with_section(version: str, **fields: object) -> list[str]:
    record = deepcopy(load_situation("journal")["round.pooling.second"])
    record["_schema"] = f"obelos:round@{version}"
    record["documents"][0]["sections"][1].update(fields)
    return [text for _, text in schemas.errors(f"obelos:round@{version}", record)]


@pytest.mark.parametrize("version", ["1", "2"])
def test_section_numbered_by_groups_is_valid(version: str) -> None:
    assert not _round_with_section(version, numbering="groups")
    assert not _round_with_section(version, numbering="findings")


@pytest.mark.parametrize("version", ["1", "2"])
def test_numbering_by_groups_requires_a_grouping(version: str) -> None:
    record = deepcopy(load_situation("journal")["round.pooling.second"])
    record["_schema"] = f"obelos:round@{version}"
    section = record["documents"][0]["sections"][1]
    section.update(numbering="groups")
    del section["grouping"], section["themes"]
    found = [text for _, text in schemas.errors(f"obelos:round@{version}", record)]
    assert {message.split(": ", 1)[0] for message in found} == {"$.documents[0].sections[1]"}


@pytest.mark.parametrize("version", ["1", "2"])
def test_numbering_outside_a_section_of_findings_is_reported(version: str) -> None:
    record = deepcopy(load_situation("journal")["round.pooling.second"])
    record["_schema"] = f"obelos:round@{version}"
    record["documents"][0]["sections"][0]["numbering"] = "groups"
    found = [text for _, text in schemas.errors(f"obelos:round@{version}", record)]
    assert {message.split(": ", 1)[0] for message in found} == {"$.documents[0].sections[0]"}


def test_shipped_patterns_cover_every_severity() -> None:
    shipped = yaml.safe_load(
        (ROOT / "src" / "obelos" / "data" / "report-document" / "reference-patterns.yml").read_text(
            encoding="utf-8"
        )
    )
    assert not _round_errors(_round_with_patterns(shipped))
    assert set(shipped) == {"critical", "major", "minor", "none"}
