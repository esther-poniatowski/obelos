"""Tests of the schemas of the synopsis and of the peer-review records, on planted defects."""

from collections.abc import Callable
from copy import deepcopy
from typing import Any

import pytest

from obelos.records import Record

from .record_files import load_situation
from .schema_validation import errors

Edit = Callable[[Record], object]

JOURNAL = load_situation("journal")
RECORDS = {
    "synopsis": JOURNAL["synopsis.pooling-of-correlated-noise.submitted"],
    "venue": JOURNAL["venue.invented-journal"],
    "assignment": JOURNAL["assignment.pooling"],
    "round": JOURNAL["round.pooling.first"],
}


def _change(name: str, **fields: Any) -> Edit:
    return lambda r: next(c for c in r["changes"] if c["id"] == name).update(fields)


# Each defect names the record type, the edit that plants it, and the field where it is reported.
DEFECTS: dict[str, tuple[str, Edit, str]] = {
    "synopsis-without-content": (
        "synopsis",
        lambda r: [r.pop(key) for key in set(r) - {"_schema", "id", "source"}],
        "$",
    ),
    "main-claim-without-place": (
        "synopsis",
        lambda r: r["main_claims"][0].pop("passage"),
        "$.main_claims[0]",
    ),
    "venue-without-a-required-act": ("venue", lambda r: r["practices"].pop(0), "$.practices"),
    "condition-without-text": (
        "venue",
        lambda r: r["practices"][0].update(permission="conditional"),
        "$.practices[0]",
    ),
    "condition-of-a-forbidden-act": (
        "venue",
        lambda r: r["practices"][0].update(conditions="After the decision."),
        "$.practices[0]",
    ),
    "field-with-options-and-grade": (
        "venue",
        lambda r: r["report_form"][2].update(criterion="correct-claims"),
        "$.report_form[2]",
    ),
    "unknown-reader": (
        "venue",
        lambda r: r["report_form"][0]["readers"][0].update(reader="everyone"),
        "$.report_form[0].readers[0].reader",
    ),
    "unknown-identity-transparency": (
        "venue",
        lambda r: r.update(identity_transparency="open"),
        "$.identity_transparency",
    ),
    "misconduct-without-actions": (
        "venue",
        lambda r: r["misconduct"].pop("actions"),
        "$.misconduct",
    ),
    "interests-not-stated": ("assignment", lambda r: r.pop("competing_interests"), "$"),
    "interest-without-relation": (
        "assignment",
        lambda r: r["competing_interests"].append({"party": "Invented institute"}),
        "$.competing_interests[0]",
    ),
    "round-without-appraisal": ("round", lambda r: r.pop("appraisal"), "$"),
    "change-without-role": ("round", lambda r: r["changes"][0].pop("role"), "$.changes[0]"),
    "unknown-role": ("round", _change("restrict-claim", role="required"), "$.changes[0].role"),
    "addition-with-role": (
        "round",
        _change("show-larger-populations", role="non-blocking"),
        "$.changes[4]",
    ),
    "omission-without-reason": (
        "round",
        lambda r: r.update(omitted=[{"point": {"id": "appraisal.one", "unit": "a-question"}}]),
        "$.omitted[0]",
    ),
    "omission-without-point": (
        "round",
        lambda r: r.update(omitted=[{"reason": "Outside the scope."}]),
        "$.omitted[0]",
    ),
    "option-with-text": ("round", lambda r: r["answers"][-1].update(text="Yes."), "$.answers[2]"),
    "answer-without-content": (
        "round",
        lambda r: r["answers"][-1].pop("option"),
        "$.answers[2]",
    ),
    "invalid-date-of-submission": (
        "round",
        lambda r: r["completion"].update(date="January"),
        "$.completion.date",
    ),
    "change-with-text-and-repeat": (
        "round",
        _change("restrict-claim", repeats={"id": "round.pooling.zero", "unit": "restrict-claim"}),
        "$.changes[0]",
    ),
    "change-without-text-or-repeat": (
        "round",
        lambda r: r["changes"][0].pop("change"),
        "$.changes[0]",
    ),
    "comment-without-text-on-two-changes": (
        "round",
        lambda r: r["answers"][0]["comments"][2].pop("text"),
        "$.answers[0].comments[2]",
    ),
    "comment-without-text-on-a-finding": (
        "round",
        lambda r: r["answers"][0]["comments"][4].pop("text"),
        "$.answers[0].comments[4]",
    ),
}


@pytest.mark.parametrize("kind", RECORDS)
def test_record_is_valid(kind: str) -> None:
    assert not errors(kind, RECORDS[kind])


@pytest.mark.parametrize("kind", RECORDS)
def test_unknown_field_is_reported(kind: str) -> None:
    assert errors(kind, {**RECORDS[kind], "verdict": "pass"})


@pytest.mark.parametrize("case", DEFECTS)
def test_planted_defect_is_reported(case: str) -> None:
    kind, edit, location = DEFECTS[case]
    record = deepcopy(RECORDS[kind])
    edit(record)
    found = errors(kind, record)
    assert found
    assert {message.split(": ", 1)[0] for message in found} == {location}


def test_repeated_change_and_comment_without_text_are_valid() -> None:
    record = deepcopy(RECORDS["round"])
    change = record["changes"][1]
    del change["change"]
    change["repeats"] = {"id": "round.pooling.zero", "unit": "compare-with-earlier-work"}
    del record["answers"][0]["comments"][1]["text"]
    assert not errors("round", record)


def test_follow_up_locates_the_point_and_the_reply() -> None:
    record = deepcopy(JOURNAL["appraisal.pooling.revised"])
    entry = record["follow_up"][0]
    entry["passage"] = "restricted-claim"
    entry["evidence"] = [
        {
            "reply": "The claim now holds below 101 neurons.",
            "document": "Invented reply",
            "location": "Answer to comment 1",
        }
    ]
    assert not errors("appraisal", record)


def test_each_major_names_its_own_list_of_affected_elements() -> None:
    record = deepcopy(JOURNAL["appraisal.pooling.revised"])
    consequence = next(f for f in record["findings"] if "consequence" in f)["consequence"]
    consequence["weakened"] = consequence.pop("affected")
    assert errors("appraisal", record)
    record["_schema"] = "obelos:appraisal@2"
    record["follow_up"] = [
        {k: v for k, v in e.items() if k not in ("passage", "evidence")}
        for e in record["follow_up"]
    ]
    assert not errors("appraisal", record)
