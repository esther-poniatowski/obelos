"""Tests of the record schemas: the example of the record model, and one planted defect per rule."""

import re
from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from typing import Any

import pytest
import yaml
from anagraphe_read import ADDRESSING_ID, addressing_schema
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).parents[2]
SCHEMAS = ROOT / "src" / "obelos" / "data" / "schemas"
RECORD_MODEL = ROOT / "docs" / "internals" / "record-model.md"

Record = dict[str, Any]
Edit = Callable[[Record], object]

DOCUMENTS: dict[str, Record] = {
    path.name.removesuffix(".v1.schema.yml"): yaml.safe_load(path.read_text(encoding="utf-8"))
    for path in sorted(SCHEMAS.glob("*.schema.yml"))
}
REGISTRY: Registry = Registry().with_resources(
    [(ADDRESSING_ID, DRAFT202012.create_resource(addressing_schema()))]
    + [(doc["$id"], DRAFT202012.create_resource(doc)) for doc in DOCUMENTS.values()]
)


def errors(kind: str, record: Record) -> list[str]:
    """Return the messages of the defects that the schema of a record type finds."""
    validator = Draft202012Validator(
        DOCUMENTS[kind], registry=REGISTRY, format_checker=FormatChecker()
    )
    return [f"{error.json_path}: {error.message}" for error in validator.iter_errors(record)]


def documented_records() -> dict[str, Record]:
    """Return the example of the record model, completed with the heading fields of each record."""
    blocks = re.findall(r"```yaml\n(.*?)```", RECORD_MODEL.read_text(encoding="utf-8"), re.DOTALL)
    criteria_set, mandate, appraisal = (yaml.safe_load(block) for block in blocks)
    return {
        "source": {
            "_schema": "obelos:source@1",
            "id": "source.invented-work.submitted",
            "title": "An invented work",
            "version": {"label": "submitted manuscript", "date": "2026-12-19"},
        },
        "criteria-set": {
            "_schema": "obelos:criteria-set@1",
            "id": "criteria.theoretical-work",
            "title": "Criteria for theoretical works",
            **criteria_set,
        },
        "mandate": {
            "_schema": "obelos:mandate@1",
            "id": "mandate.invented-decision",
            "decision": "Whether to use the result in a project.",
            "scope": "The derivation and the simulations.",
            **mandate,
        },
        "appraisal": {
            "_schema": "obelos:appraisal@1",
            "id": "appraisal.invented-work",
            "source": {"id": "source.invented-work.submitted"},
            "mandate": {"id": "mandate.invented-decision"},
            "evaluator": "Invented evaluator",
            **appraisal,
        },
    }


RECORDS = documented_records()
PART: Record = {
    "_schema": "obelos:appraisal@1",
    "id": "appraisal.invented-work.supplement",
    "part_of": {"id": "appraisal.invented-work"},
    "findings": RECORDS["appraisal"]["findings"],
}
SCALE = [
    {"grade": "partial", "definition": "Some scripts are public."},
    {"grade": "complete", "definition": "Every script is public."},
]


@pytest.mark.parametrize("name", DOCUMENTS)
def test_schema_is_valid(name: str) -> None:
    Draft202012Validator.check_schema(DOCUMENTS[name])


@pytest.mark.parametrize("kind", RECORDS)
def test_documented_example_is_valid(kind: str) -> None:
    assert not errors(kind, RECORDS[kind])


VALID: dict[str, tuple[str, Edit]] = {
    "evaluator-label-alone": (
        "appraisal",
        lambda r: r["questions"][0].update(
            target={"passage": {"type": "paragraph", "label": "choice-of-learning-rate"}}
        ),
    ),
    "whole-work-target": (
        "appraisal",
        lambda r: r["findings"][0].update(target={"whole_work": True}),
    ),
    "dismissed-concern": (
        "appraisal",
        lambda r: r["concerns"].append(
            {
                "id": "missing-seed",
                "target": {"whole_work": True},
                "doubt": "No seed is stated.",
                "status": "dismissed",
                "reason": "The supplement states the seed.",
            }
        ),
    ),
    "answered-question": (
        "appraisal",
        lambda r: r["questions"][0].update(
            status="answered",
            answer="The bars show the variability across networks.",
            evidence=[{"reply": "First reply of the authors, under the second comment."}],
        ),
    ),
    "link-to-an-argument": (
        "appraisal",
        lambda r: r["findings"][0]["reasons"][0].update(
            argument={"id": "derivation.capacity.small-size"},
            evidence=[{"check": "A direct evaluation gives 0.5."}],
        ),
    ),
    "grade-without-status": (
        "appraisal",
        lambda r: r["results"].__setitem__(
            1, {"criterion": "code-availability", "grade": "partial", "reason": "One script."}
        ),
    ),
    "finding-of-a-part-file": (
        "appraisal",
        lambda r: r["results"][0].update(
            part_findings=[{"id": "appraisal.invented-work.supplement", "unit": "wrong-sign"}]
        ),
    ),
    "criterion-with-scale": (
        "criteria-set",
        lambda r: r["criteria"][1].update(scale=SCALE),
    ),
    "minimum-grade": ("mandate", lambda r: r["criteria"][1].update(minimum_grade="complete")),
}


@pytest.mark.parametrize("case", VALID)
def test_admitted_variant_is_valid(case: str) -> None:
    kind, edit = VALID[case]
    record = deepcopy(RECORDS[kind])
    edit(record)
    assert not errors(kind, record)


def test_part_file_is_valid() -> None:
    assert not errors("appraisal", PART)


def _finding(**fields: Any) -> Edit:
    return lambda r: r["findings"][0].update(fields)


def _passage(**fields: Any) -> Edit:
    return lambda r: r["questions"][0].update(target={"passage": fields})


FOR = {"stance": "for", "statement": "It holds.", "evidence": [{"check": "Recomputed."}]}
AGAINST = {**FOR, "stance": "against"}

# Each defect names the record type, the edit that plants it, and the field where it is reported.
# The validator reports a missing or forbidden field at the object that holds it.
DEFECTS: dict[str, tuple[str, Edit, str]] = {
    "source-without-version": ("source", lambda r: r.pop("version"), "$"),
    "source-with-invalid-date": (
        "source",
        lambda r: r["version"].update(date="December"),
        "$.version.date",
    ),
    "criterion-without-test": (
        "criteria-set",
        lambda r: r["criteria"][0].pop("test"),
        "$.criteria[0]",
    ),
    "support-types-of-a-whole-work": (
        "criteria-set",
        lambda r: r["criteria"][1]["object"].update(support_types=["numerical"]),
        "$.criteria[1].object",
    ),
    "scale-of-one-grade": (
        "criteria-set",
        lambda r: r["criteria"][1].update(scale=SCALE[:1]),
        "$.criteria[1].scale",
    ),
    "criterion-without-weight": (
        "mandate",
        lambda r: r["criteria"][0].pop("weight"),
        "$.criteria[0]",
    ),
    "criterion-without-its-set": (
        "mandate",
        lambda r: r["criteria"][0].update(criterion={"id": "criteria.theoretical-work"}),
        "$.criteria[0].criterion",
    ),
    "passage-without-label": ("appraisal", _passage(type="figure"), "$.questions[0].target"),
    "label-with-spaces": (
        "appraisal",
        _passage(type="paragraph", label="choice of the learning rate"),
        "$.questions[0].target",
    ),
    "unquoted-source-label": (
        "appraisal",
        _passage(type="equation", source_label=12),
        "$.questions[0].target",
    ),
    "confirmed-concern-without-finding": (
        "appraisal",
        lambda r: r["concerns"][0].pop("findings"),
        "$.concerns[0]",
    ),
    "dismissed-concern-without-reason": (
        "appraisal",
        lambda r: (r["concerns"][0].pop("findings"), r["concerns"][0].update(status="dismissed")),
        "$.concerns[0]",
    ),
    "open-concern-with-finding": (
        "appraisal",
        lambda r: r["concerns"][0].update(status="open"),
        "$.concerns[0]",
    ),
    "answered-question-without-answer": (
        "appraisal",
        lambda r: r["questions"][0].update(status="answered"),
        "$.questions[0]",
    ),
    "open-question-with-answer": (
        "appraisal",
        lambda r: r["questions"][0].update(answer="Across networks."),
        "$.questions[0]",
    ),
    "finding-with-status-of-a-result": (
        "appraisal",
        _finding(criterion_status="not-assessed"),
        "$.findings[0].criterion_status",
    ),
    "finding-without-reason": (
        "appraisal",
        lambda r: (r["findings"][0].pop("weighing"), r["findings"][0].update(reasons=[])),
        "$.findings[0].reasons",
    ),
    "reason-without-evidence": (
        "appraisal",
        lambda r: r["findings"][0]["reasons"][0].pop("evidence"),
        "$.findings[0].reasons[0]",
    ),
    "objection-without-consequence": (
        "appraisal",
        lambda r: r["findings"][0].pop("consequence"),
        "$.findings[0]",
    ),
    "opposite-reasons-without-weighing": (
        "appraisal",
        lambda r: r["findings"][0].pop("weighing"),
        "$.findings[0]",
    ),
    "weighing-of-one-stance": (
        "appraisal",
        _finding(reasons=[AGAINST]),
        "$.findings[0]",
    ),
    "objection-without-reason-against": (
        "appraisal",
        lambda r: (r["findings"][0].pop("weighing"), r["findings"][0].update(reasons=[FOR])),
        "$.findings[0].reasons",
    ),
    "confirmation-without-reason-for": (
        "appraisal",
        lambda r: (
            r["findings"][0].pop("weighing"),
            r["findings"][0].update(reasons=[AGAINST], criterion_status="met"),
        ),
        "$.findings[0].reasons",
    ),
    "result-without-status-or-grade": (
        "appraisal",
        lambda r: r["results"][0].pop("criterion_status"),
        "$.results[0]",
    ),
    "result-without-finding-or-reason": (
        "appraisal",
        lambda r: r["results"][1].pop("reason"),
        "$.results[1]",
    ),
    "unassessed-result-with-finding": (
        "appraisal",
        lambda r: r["results"][1].update(findings=["uncontrolled-error-at-small-size"]),
        "$.results[1]",
    ),
    "outcome-without-reason": (
        "appraisal",
        lambda r: r.update(outcome={"conclusion": "Do not use the result."}),
        "$.outcome",
    ),
    "main-file-without-mandate": ("appraisal", lambda r: r.pop("mandate"), "$"),
    "part-file-with-results": (
        "appraisal",
        lambda r: (
            [r.pop(key) for key in ("source", "mandate", "evaluator")],
            r.update(part_of={"id": "appraisal.main"}),
        ),
        "$",
    ),
    "unknown-field": ("appraisal", lambda r: r.update(verdict="pass"), "$"),
}


@pytest.mark.parametrize("case", DEFECTS)
def test_planted_defect_is_reported(case: str) -> None:
    kind, edit, location = DEFECTS[case]
    record = deepcopy(RECORDS[kind])
    edit(record)
    found = errors(kind, record)
    assert found
    assert {message.split(": ", 1)[0] for message in found} == {location}
