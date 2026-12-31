"""Tests of the record schemas: the example of the record model, and one planted defect per rule."""

import re
from collections.abc import Callable
from copy import deepcopy
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator

from obelos.records import Record

from .schema_validation import DOCUMENTS, ROOT, errors

RECORD_MODEL = ROOT / "docs" / "internals" / "record-model.md"

Edit = Callable[[Record], object]


def documented_records() -> dict[str, Record]:
    """Return the example of the record model, completed with the heading fields of each record."""
    blocks = re.findall(r"```yaml\n(.*?)```", RECORD_MODEL.read_text(encoding="utf-8"), re.DOTALL)
    source, criteria_set, mandate, appraisal = (yaml.safe_load(block) for block in blocks)
    return {
        "source": {
            "_schema": "obelos:source@2",
            "id": "source.invented-work.submitted",
            "title": "An invented work",
            "version": {"label": "submitted manuscript", "date": "2026-12-19"},
            **source,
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
            "_schema": "obelos:appraisal@3",
            "id": "appraisal.invented-work",
            "source": {"id": "source.invented-work.submitted"},
            "mandate": {"id": "mandate.invented-decision"},
            "evaluator": "Invented evaluator",
            **appraisal,
        },
    }


RECORDS = documented_records()
PART: Record = {
    "_schema": "obelos:appraisal@3",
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


def _finding(**fields: Any) -> Edit:
    return lambda r: r["findings"][0].update(fields)


def _element(**target: str) -> Edit:
    return lambda r: r["findings"][0]["target"].update(element=target)


def _consequence(**fields: Any) -> Edit:
    return lambda r: r["findings"][0]["consequence"].update(fields)


def _follow_up(**entry: Any) -> Edit:
    """Add one follow-up entry, with a reason unless the entry cites a finding."""
    reason = {} if "findings" in entry else {"reason": "The text changed."}
    return lambda r: r.update(previous={"id": "appraisal.earlier"}, follow_up=[{**reason, **entry}])


EARLIER = {"id": "appraisal.earlier", "unit": "wrong-sign"}
COMMENT = {"document": "Earlier report", "source_label": "2", "quotation": "The sign is wrong."}

VALID: dict[str, tuple[str, Edit]] = {
    "passage-without-source-label": (
        "source",
        lambda r: r["passages"].append({"id": "choice-of-learning-rate", "type": "paragraph"}),
    ),
    "undecided-finding-with-question": (
        "appraisal",
        lambda r: r["findings"][0].update(
            criterion_status="undecided", questions=["meaning-of-error-bars"]
        ),
    ),
    "location-in-another-work": (
        "appraisal",
        lambda r: r["findings"][0]["reasons"][0].update(
            evidence=[{"work": {"citation": "invented2020", "location": "Theorem 2"}}]
        ),
    ),
    "whole-work-target": (
        "appraisal",
        lambda r: r["findings"][0].update(target={"whole_work": True}),
    ),
    "claim-target": (
        "appraisal",
        _element(id="argument.capacity", unit="Capacity_at-every-size"),
    ),
    "claim-target-without-passage": (
        "appraisal",
        _finding(target={"element": {"id": "argument.capacity", "unit": "capacity"}}),
    ),
    "step-target": (
        "appraisal",
        _element(id="derivation.capacity", unit="neglect-of-term"),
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
        lambda r: r["criterion_results"].__setitem__(
            1, {"criterion": "code-availability", "grade": "partial", "reason": "One script."}
        ),
    ),
    "finding-of-another-file": (
        "appraisal",
        lambda r: r["criterion_results"][0].update(
            linked_findings=[{"id": "appraisal.invented-work.supplement", "unit": "wrong-sign"}]
        ),
    ),
    "criterion-with-scale": (
        "criteria-set",
        lambda r: r["criteria"][1].update(scale=SCALE),
    ),
    "grade-with-a-label-alone": (
        "criteria-set",
        lambda r: r["criteria"][1].update(
            scale=[SCALE[0], {"grade": "half", "source_label": "2.5"}]
        ),
    ),
    "consequence-without-affected-claim": ("appraisal", _consequence(affected=[])),
    "consequence-without-statement": (
        "appraisal",
        lambda r: r["findings"][0]["consequence"].pop("statement"),
    ),
    "coverage-of-one-part": (
        "appraisal",
        lambda r: r.update(
            coverage=[{"target": {"whole_work": True}, "extent": "partly-examined", "note": "No."}]
        ),
    ),
    "follow-up-of-a-point": ("appraisal", _follow_up(point=EARLIER, status="addressed")),
    "follow-up-of-a-foreign-comment": (
        "appraisal",
        _follow_up(comment=COMMENT, status="withdrawn"),
    ),
    "minimum-grade": ("mandate", lambda r: r["criteria"][1].update(threshold="complete")),
}


@pytest.mark.parametrize("case", VALID)
def test_admitted_variant_is_valid(case: str) -> None:
    kind, edit = VALID[case]
    record = deepcopy(RECORDS[kind])
    edit(record)
    assert not errors(kind, record)


def test_part_file_is_valid() -> None:
    assert not errors("appraisal", PART)


def _passage(**fields: Any) -> Edit:
    return lambda r: r["passages"][0].update(fields)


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
    "prior-work-requirement-as-text": (
        "criteria-set",
        lambda r: r["criteria"][1].update(cites_prior_work="yes"),
        "$.criteria[1].cites_prior_work",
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
    "passage-without-identifier": (
        "source",
        lambda r: r["passages"][0].pop("id"),
        "$.passages[0]",
    ),
    "identifier-with-spaces": (
        "source",
        _passage(id="choice of the learning rate"),
        "$.passages[0].id",
    ),
    "unquoted-source-label": (
        "source",
        _passage(source_label=12),
        "$.passages[0].source_label",
    ),
    "passage-described-in-a-target": (
        "appraisal",
        lambda r: r["questions"][0].update(
            target={"passage": {"type": "figure", "source_label": "4"}}
        ),
        "$.questions[0].target",
    ),
    "empty-target": ("appraisal", _finding(target={}), "$.findings[0].target"),
    "argument-without-its-unit": (
        "appraisal",
        _element(id="argument.capacity"),
        "$.findings[0].target",
    ),
    "claim-without-its-record": (
        "appraisal",
        lambda r: r["findings"][0]["target"].update(claim="capacity-at-every-size"),
        "$.findings[0].target",
    ),
    "settled-finding-with-question": (
        "appraisal",
        _finding(questions=["meaning-of-error-bars"]),
        "$.findings[0]",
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
    "consequence-without-affected-list": (
        "appraisal",
        lambda r: r["findings"][0]["consequence"].pop("affected"),
        "$.findings[0].consequence",
    ),
    "grade-without-definition-or-label": (
        "criteria-set",
        lambda r: r["criteria"][1].update(scale=[SCALE[0], {"grade": "half"}]),
        "$.criteria[1].scale[1]",
    ),
    "extent-without-target": (
        "appraisal",
        lambda r: r.update(coverage=[{"extent": "examined"}]),
        "$.coverage[0]",
    ),
    "follow-up-without-point": ("appraisal", _follow_up(status="addressed"), "$.follow_up[0]"),
    "follow-up-of-a-point-and-a-comment": (
        "appraisal",
        _follow_up(point=EARLIER, comment=COMMENT, status="addressed"),
        "$.follow_up[0]",
    ),
    "partly-addressed-without-finding": (
        "appraisal",
        _follow_up(point=EARLIER, status="partly-addressed"),
        "$.follow_up[0]",
    ),
    "foreign-comment-left-open-without-finding": (
        "appraisal",
        _follow_up(comment=COMMENT, status="not-addressed"),
        "$.follow_up[0]",
    ),
    "part-file-with-previous": (
        "appraisal",
        lambda r: (
            [r.pop(key) for key in ("source", "mandate", "evaluator", "criterion_results")],
            r.update(part_of={"id": "appraisal.main"}, previous={"id": "appraisal.earlier"}),
        ),
        "$",
    ),
    "opposite-reasons-without-weighing": (
        "appraisal",
        lambda r: r["findings"][0].pop("weighing"),
        "$.findings[0]",
    ),
    "confirmation-with-consequence": (
        "appraisal",
        lambda r: (
            r["findings"][0].pop("weighing"),
            r["findings"][0].update(reasons=[FOR], criterion_status="met"),
        ),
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
            [r["findings"][0].pop(key) for key in ("weighing", "consequence")],
            r["findings"][0].update(reasons=[AGAINST], criterion_status="met"),
        ),
        "$.findings[0].reasons",
    ),
    "finding-without-title": (
        "appraisal",
        lambda r: r["findings"][0].pop("title"),
        "$.findings[0]",
    ),
    "question-without-title": (
        "appraisal",
        lambda r: r["questions"][0].pop("title"),
        "$.questions[0]",
    ),
    "result-without-status-or-grade": (
        "appraisal",
        lambda r: r["criterion_results"][0].pop("criterion_status"),
        "$.criterion_results[0]",
    ),
    "result-without-finding-or-reason": (
        "appraisal",
        lambda r: r["criterion_results"][1].pop("reason"),
        "$.criterion_results[1]",
    ),
    "unassessed-result-with-finding": (
        "appraisal",
        lambda r: r["criterion_results"][1].update(findings=["uncontrolled-error-at-small-size"]),
        "$.criterion_results[1]",
    ),
    "outcome-without-reason": (
        "appraisal",
        lambda r: r.update(outcome={"conclusion": "Do not use the result."}),
        "$.outcome",
    ),
    "main-file-without-mandate": ("appraisal", lambda r: r.pop("mandate"), "$"),
    "part-file-with-criterion-results": (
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
